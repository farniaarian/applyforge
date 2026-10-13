"""
Web Page Routes (Jinja2 HTML Views)
"""
import json
from pathlib import Path
from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Dossier, LicenseKey, SystemSettings, ImmigrationUpdate
from app.services.agents.sentinel_agent import seed_default_regulations_if_empty
from app.auth import get_optional_user, get_current_user, get_current_admin

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

router = APIRouter(include_in_schema=False)

@router.get("/", response_class=HTMLResponse)
def index(request: Request, user: User = Depends(get_optional_user)):
    return templates.TemplateResponse(request=request, name="index.html", context={"user": user})

@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, user: User = Depends(get_optional_user)):
    if user:
        if user.role == "admin":
            return RedirectResponse("/admin", status_code=302)
        return RedirectResponse("/dashboard", status_code=302)
    return templates.TemplateResponse(request=request, name="login.html")

@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, user: User = Depends(get_optional_user)):
    if user:
        return RedirectResponse("/dashboard", status_code=302)
    return templates.TemplateResponse(request=request, name="register.html")

@router.get("/dashboard", response_class=HTMLResponse)
def user_dashboard(request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse("/login?next=/dashboard", status_code=302)
    seed_default_regulations_if_empty(db)
    dossiers = db.query(Dossier).filter(Dossier.user_id == user.id).order_by(Dossier.id.desc()).all()
    sentinel_updates = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.is_active == True).order_by(ImmigrationUpdate.id.desc()).limit(20).all()
    return templates.TemplateResponse(request=request, name="dashboard.html", context={
        "user": user,
        "dossiers": dossiers,
        "sentinel_updates": sentinel_updates
    })

@router.get("/wizard", response_class=HTMLResponse)
def create_wizard(request: Request, user: User = Depends(get_optional_user)):
    if not user:
        return RedirectResponse("/login?next=/wizard", status_code=302)
    if user.credits < 1:
        return RedirectResponse("/dashboard?need_credit=1", status_code=302)
    return templates.TemplateResponse(request=request, name="wizard.html", context={"user": user})

@router.get("/dossiers/{dossier_id}", response_class=HTMLResponse)
def dossier_detail(dossier_id: int, request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse(f"/login?next=/dossiers/{dossier_id}", status_code=302)
    dossier = db.query(Dossier).filter(Dossier.id == dossier_id).first()
    if not dossier:
        raise HTTPException(status_code=404, detail="پرونده یافت نشد.")
    if dossier.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="عدم دسترسی به این پرونده.")

    # بارگذاری محتوای فایل‌ها در صورت تکمیل پرونده
    file_contents = {}
    if dossier.status == "completed":
        storage_path = Path(dossier.storage_dir)
        for fname in ["analysis_report.md", "cv_customized.md", "cv_customized.tex", "motivation_letter.md", "checklist_and_timeline.md"]:
            fpath = storage_path / fname
            if fpath.exists():
                with open(fpath, "r", encoding="utf-8") as f:
                    file_contents[fname] = f.read()

    return templates.TemplateResponse(request=request, name="dossier_detail.html", context={
        "user": user,
        "dossier": dossier,
        "file_contents": file_contents
    })

@router.get("/dossiers/{dossier_id}/dashboard-view", response_class=HTMLResponse)
def dossier_dashboard_view(dossier_id: int, request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse(f"/login?next=/dossiers/{dossier_id}/dashboard-view", status_code=302)
    dossier = db.query(Dossier).filter(Dossier.id == dossier_id).first()
    if not dossier:
        raise HTTPException(status_code=404, detail="پرونده یافت نشد.")
    if dossier.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="عدم دسترسی به این پرونده.")

    dashboard_file = Path(dossier.storage_dir) / "dashboard.html"
    if not dashboard_file.exists():
        raise HTTPException(status_code=404, detail="داشبورد پرونده هنوز آماده نشده است.")

    return FileResponse(dashboard_file, media_type="text/html")

@router.get("/admin", response_class=HTMLResponse)
def admin_panel(request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse("/login?next=/admin", status_code=302)
    if user.role != "admin":
        return RedirectResponse("/dashboard?error=admin_required", status_code=302)

    licenses = db.query(LicenseKey).order_by(LicenseKey.id.desc()).limit(100).all()
    users = db.query(User).order_by(User.id.desc()).limit(50).all()
    dossiers = db.query(Dossier).order_by(Dossier.id.desc()).limit(50).all()
    settings = db.query(SystemSettings).first()
    seed_default_regulations_if_empty(db)
    sentinel_updates = db.query(ImmigrationUpdate).order_by(ImmigrationUpdate.id.desc()).limit(50).all()

    return templates.TemplateResponse(request=request, name="admin.html", context={
        "user": user,
        "admin": user,
        "licenses": licenses,
        "users": users,
        "dossiers": dossiers,
        "settings": settings,
        "sentinel_updates": sentinel_updates
    })

