"""
REST API Endpoints for ApplyForge SaaS
"""
import io
import json
import zipfile
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models import User, Dossier, LicenseKey, SystemSettings, ImmigrationUpdate
from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    get_current_admin
)
from app.services.license_service import create_license_keys, redeem_license
from app.services.orchestrator import process_dossier_pipeline
from app.services.agents.sentinel_agent import run_sentinel_scan, seed_default_regulations_if_empty
from app.services.ai_service import AIService
from app.config import (
    DOSSIERS_DIR,
    DEFAULT_AI_BASE_URL,
    DEFAULT_AI_API_KEY,
    DEFAULT_AI_MODEL
)

router = APIRouter(prefix="/api", tags=["api"])

# --- مدل‌های درخواست (Pydantic Schemas) ---
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: str  # می‌تواند ایمیل معتبر یا نام کاربری مانند root باشد
    password: str


class RedeemLicenseRequest(BaseModel):
    key_code: str

class CreateDossierRequest(BaseModel):
    title: str
    target_country: str
    target_city: str
    target_region: str = ""
    target_field: str
    degree_sought: str = "Master of Science (M.Sc.)"
    full_name: str
    email: str
    phone: str = ""
    citizenship: str = "Iranian"
    residency: str = "Iran"
    current_university: str = ""
    current_major: str = ""
    gpa: float = 15.0
    scale_max: float = 20.0
    scale_min_pass: float = 10.0
    language_skills: str = "English B2/C1"
    work_experience: str = ""
    linkedin_text: str = ""
    github_username: str = ""
    key_projects: str = ""
    technical_skills: str = ""
    financial_status: str = "حساب مسدود یا ساپورت خانواده"
    family_in_target: str = "خیر"
    # فیلدهای جدید برای شرایط خاص، جزییات غیرمعمول و خواسته‌های متقاضی
    secondary_citizenship: str = ""
    family_details: str = ""
    special_circumstances: str = ""
    applicant_wishes: str = ""
    # تنظیمات اختیاری BYOK کاربر
    custom_ai_base_url: str = ""
    custom_ai_api_key: str = ""
    custom_ai_model: str = ""

class GenerateLicensesRequest(BaseModel):
    count: int = 5
    credits_per_key: int = 1

class UpdateSettingsRequest(BaseModel):
    ai_base_url: str
    ai_api_key: str
    ai_model: str
    site_title: str = "ApplyForge SaaS"

class SentinelManualUpdateRequest(BaseModel):
    country: str
    country_code: str = ""
    category: str
    title: str
    summary: str
    key_changes: str = ""
    impact_level: str = "مهم (High)"
    source_name: str
    source_url: str = ""
    effective_date: str = "جاری"


# --- مسیرهای احراز هویت ---
@router.post("/auth/register")
def register(req: RegisterRequest, response: Response, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == req.email.lower().strip()).first()
    if existing:
        raise HTTPException(status_code=400, detail="این ایمیل قبلاً ثبت‌نام شده است.")

    new_user = User(
        email=req.email.lower().strip(),
        hashed_password=hash_password(req.password),
        role="user",
        credits=0  # شروع بدون اعتبار رایگان؛ اعمال ۵۰٪ تخفیف برای اولین پرونده
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token({"sub": str(new_user.id)})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=60 * 60 * 24 * 14,
        samesite="lax"
    )

    return {
        "success": True,
        "message": "ثبت‌نام با موفقیت انجام شد و ۱ اعتبار پرونده به شما تعلق گرفت.",
        "token": token,
        "user": {"id": new_user.id, "email": new_user.email, "credits": new_user.credits}
    }

@router.post("/auth/login")
def login(req: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.lower().strip()).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="ایمیل یا کلمه عبور نادرست است.")

    token = create_access_token({"sub": str(user.id)})
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=60 * 60 * 24 * 14,
        samesite="lax"
    )

    return {
        "success": True,
        "token": token,
        "user": {"id": user.id, "email": user.email, "role": user.role, "credits": user.credits}
    }

@router.post("/auth/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"success": True, "message": "خروج با موفقیت انجام شد."}

@router.get("/user/me")
def get_me(user: User = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "credits": user.credits
    }


# --- لایسنسینگ ---
@router.post("/license/redeem")
def redeem_key(req: RedeemLicenseRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    res = redeem_license(db=db, user=user, key_code=req.key_code)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message"))
    return res


# --- پرونده‌ها (Dossiers) ---
@router.post("/dossier/create")
def create_dossier(
    req: CreateDossierRequest,
    bg_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if user.credits < 1:
        raise HTTPException(
            status_code=402,
            detail="اعتبار پرونده شما به اتمام رسیده است. لطفاً کد لایسنس جدید خریداری و فعال نمایید."
        )

    # کسر یک اعتبار
    user.credits -= 1

    dossier = Dossier(
        user_id=user.id,
        title=req.title,
        target_country=req.target_country,
        target_city=req.target_city,
        target_field=req.target_field,
        degree_sought=req.degree_sought,
        status="pending",
        step_progress="پرونده در صف پردازش قرار گرفت...",
        raw_input_json=json.dumps(req.dict(), ensure_ascii=False),
        storage_dir=""  # در مرحله بعد ست می‌شود
    )
    db.add(dossier)
    db.commit()
    db.refresh(dossier)

    # ایجاد پوشه اختصاصی پرونده
    dossier_folder = DOSSIERS_DIR / f"dossier_{dossier.id}"
    dossier_folder.mkdir(parents=True, exist_ok=True)
    dossier.storage_dir = str(dossier_folder)
    db.commit()

    # ارسال به پردازش پس‌زمینه
    bg_tasks.add_task(process_dossier_pipeline, dossier.id, SessionLocal)

    return {
        "success": True,
        "dossier_id": dossier.id,
        "remaining_credits": user.credits,
        "message": "پرونده ثبت شد و خط لوله هوش مصنوعی در پس‌زمینه آغاز به کار کرد."
    }

@router.get("/dossier/{dossier_id}/status")
def get_dossier_status(dossier_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dossier = db.query(Dossier).filter(Dossier.id == dossier_id).first()
    if not dossier:
        raise HTTPException(status_code=404, detail="پرونده یافت نشد.")
    if dossier.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="عدم دسترسی به این پرونده.")

    return {
        "id": dossier.id,
        "status": dossier.status,
        "step_progress": dossier.step_progress,
        "error_message": dossier.error_message,
        "updated_at": dossier.updated_at.isoformat() if dossier.updated_at else None
    }

@router.get("/dossier/{dossier_id}/download-zip")
def download_dossier_zip(dossier_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dossier = db.query(Dossier).filter(Dossier.id == dossier_id).first()
    if not dossier:
        raise HTTPException(status_code=404, detail="پرونده یافت نشد.")
    if dossier.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="عدم دسترسی به این پرونده.")

    dossier_folder = Path(dossier.storage_dir)
    if not dossier_folder.exists():
        raise HTTPException(status_code=404, detail="پوشه اسناد پرونده وجود ندارد.")

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file_path in dossier_folder.iterdir():
            if file_path.is_file():
                zip_file.write(file_path, arcname=file_path.name)

    zip_buffer.seek(0)
    filename = f"ApplyForge_Dossier_{dossier.id}_{dossier.target_city}.zip"
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# --- پنل مدیریت (Admin Endpoints) ---
@router.post("/admin/licenses/generate")
def admin_generate_licenses(
    req: GenerateLicensesRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    keys = create_license_keys(db=db, count=req.count, credits_per_key=req.credits_per_key)
    return {
        "success": True,
        "generated_count": len(keys),
        "keys": [k.key_code for k in keys]
    }

@router.get("/admin/licenses")
def admin_list_licenses(admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    licenses = db.query(LicenseKey).order_by(LicenseKey.id.desc()).limit(100).all()
    return [
        {
            "id": l.id,
            "key_code": l.key_code,
            "credits_granted": l.credits_granted,
            "is_redeemed": l.is_redeemed,
            "redeemed_by": l.redeemed_by.email if l.redeemed_by else None,
            "created_at": l.created_at.isoformat() if l.created_at else None,
            "redeemed_at": l.redeemed_at.isoformat() if l.redeemed_at else None
        }
        for l in licenses
    ]

@router.post("/admin/settings")
def admin_update_settings(
    req: UpdateSettingsRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    settings = db.query(SystemSettings).first()
    if not settings:
        settings = SystemSettings()
        db.add(settings)

    settings.ai_base_url = req.ai_base_url.strip()
    settings.ai_api_key = req.ai_api_key.strip()
    settings.ai_model = req.ai_model.strip()
    settings.site_title = req.site_title.strip()
    db.commit()

    return {"success": True, "message": "تنظیمات هوش مصنوعی با موفقیت به‌روزرسانی شد."}

@router.get("/admin/stats")
def admin_get_stats(admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_dossiers = db.query(Dossier).count()
    total_licenses = db.query(LicenseKey).count()
    redeemed_licenses = db.query(LicenseKey).filter(LicenseKey.is_redeemed == True).count()
    total_updates = db.query(ImmigrationUpdate).count()
    settings = db.query(SystemSettings).first()

    return {
        "total_users": total_users,
        "total_dossiers": total_dossiers,
        "total_licenses": total_licenses,
        "redeemed_licenses": redeemed_licenses,
        "total_updates": total_updates,
        "ai_base_url": settings.ai_base_url if settings else "تنظیم نشده",
        "ai_model": settings.ai_model if settings else "تنظیم نشده",
        "has_api_key": bool(settings.ai_api_key) if settings else False,
        "sentinel_status": settings.sentinel_status if settings else "فعال",
        "last_sentinel_run": settings.last_sentinel_run.strftime("%Y-%m-%d %H:%M UTC") if (settings and settings.last_sentinel_run) else "هنوز اجرا نشده"
    }


# --- مسیرهای رادار هوشمند قوانین مهاجرتی (Legal Sentinel Endpoints) ---
@router.get("/sentinel/updates")
def get_sentinel_updates(country: str = None, category: str = None, db: Session = Depends(get_db)):
    """دریافت لیست بخشنامه‌ها و تغییرات معتبر ثبت‌شده توسط رادار قوانین"""
    seed_default_regulations_if_empty(db)
    query = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.is_active == True)
    if country and country.lower() != "all":
        query = query.filter(ImmigrationUpdate.country.ilike(f"%{country}%"))
    if category and category.lower() != "all":
        query = query.filter(ImmigrationUpdate.category.ilike(f"%{category}%"))

    records = query.order_by(ImmigrationUpdate.id.desc()).limit(50).all()
    return [
        {
            "id": r.id,
            "country": r.country,
            "country_code": r.country_code,
            "category": r.category,
            "title": r.title,
            "summary": r.summary,
            "key_changes": r.key_changes,
            "impact_level": r.impact_level,
            "source_name": r.source_name,
            "source_url": r.source_url,
            "effective_date": r.effective_date,
            "created_at": r.created_at.strftime("%Y-%m-%d") if r.created_at else ""
        }
        for r in records
    ]


@router.post("/admin/sentinel/scan")
async def admin_trigger_sentinel_scan(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """اجرای دستی اسکن زنده رادار هوشمند قوانین توسط مدیر سیستم"""
    settings = db.query(SystemSettings).first()
    base_url = settings.ai_base_url if settings and settings.ai_base_url else DEFAULT_AI_BASE_URL
    api_key = settings.ai_api_key if settings and settings.ai_api_key else DEFAULT_AI_API_KEY
    model = settings.ai_model if settings and settings.ai_model else DEFAULT_AI_MODEL

    ai_service = AIService(base_url=base_url, api_key=api_key, model=model)
    result = await run_sentinel_scan(ai_service=ai_service, db=db)
    return result


@router.post("/admin/sentinel/update")
def admin_create_or_edit_update(
    req: SentinelManualUpdateRequest,
    update_id: int = None,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """ثبت یا ویرایش دستی بخشنامه مهاجرتی توسط مدیر سیستم"""
    if update_id:
        record = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.id == update_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="رکورد مورد نظر یافت نشد.")
    else:
        record = ImmigrationUpdate()
        db.add(record)

    record.country = req.country.strip()
    record.country_code = req.country_code.strip()
    record.category = req.category.strip()
    record.title = req.title.strip()
    record.summary = req.summary.strip()
    record.key_changes = req.key_changes.strip()
    record.impact_level = req.impact_level.strip()
    record.source_name = req.source_name.strip()
    record.source_url = req.source_url.strip()
    record.effective_date = req.effective_date.strip()
    record.is_active = True
    db.commit()

    return {"success": True, "id": record.id, "message": "بخشنامه با موفقیت ذخیره شد."}


@router.delete("/admin/sentinel/update/{update_id}")
def admin_delete_update(
    update_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """حذف یا غیرفعال‌سازی بخشنامه توسط مدیر سیستم"""
    record = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.id == update_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="رکورد مورد نظر یافت نشد.")
    db.delete(record)
    db.commit()
    return {"success": True, "message": "بخشنامه با موفقیت حذف شد."}

