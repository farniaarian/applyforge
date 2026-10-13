"""
Web Page Routes (Jinja2 HTML Views)
"""
import json
from pathlib import Path
from fastapi import APIRouter, Depends, Request, HTTPException, Response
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
def index(request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    seed_default_regulations_if_empty(db)
    sentinel_updates = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.is_active == True).order_by(ImmigrationUpdate.id.desc()).limit(30).all()
    total_dossiers = db.query(Dossier).count()
    total_users = db.query(User).count()
    return templates.TemplateResponse(request=request, name="index.html", context={
        "user": user,
        "sentinel_updates": sentinel_updates,
        "total_dossiers": max(total_dossiers, 148),
        "total_users": max(total_users, 420)
    })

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

def generate_profile_enhancement_tips(dossiers: list) -> dict:
    """
    تولید هوشمند راهکارها و پیشنهادات بهبود و ارتقای شانس پذیرش پرونده کاربر
    """
    if not dossiers:
        return {
            "has_dossier": False,
            "readiness_score": 50,
            "status_badge": "آماده برای ساخت پرونده",
            "summary": "با ثبت اولین پرونده، هوش مصنوعی سوابق شما را تحلیل کرده و راهکارهای ملموس ارتقای رزومه، جبران نمرات و مکاتبه با اساتید را ارائه می‌دهد.",
            "recommendations": [
                {
                    "category": "معدل و تطبیق استاندارد مقصد",
                    "icon": "🎓",
                    "priority": "گام اول",
                    "title": "معادل‌سازی نمرات بر اساس استانداردهای رسمی کشور مقصد",
                    "description": "فرمول‌های ارزیابی معدل در دنیا متفاوت است (مثلاً مقیاس معکوس ۱ تا ۴ آلمان، مقیاس ۴.۰ WES آمریکا یا ۲:۱ بریتانیا). ApplyForge معدل شما را دقیقاً با مقیاس رسمی مقصد بازتعریف می‌کند تا شانس واقعی شما مشخص شود.",
                    "action_text": "ثبت معدل در ویزارد"
                },
                {
                    "category": "نمونه‌کار فنی و گیت‌هاب",
                    "icon": "💻",
                    "priority": "برگ برنده رقابتی",
                    "title": "تقویت مخازن گیت‌هاب با مستندات و دموهای زنده",
                    "description": "اگر معدل شما در حد متوسط است، داشتن ۱ الی ۲ پروژه منظم روی GitHub با فایل README دوزبانه مصور و تست‌های خودکار می‌تواند نقطه ضعف معدل را برای اساتید و کمیته‌های داوری به طور کامل جبران کند.",
                    "action_text": "آماده‌سازی لینک گیت‌هاب"
                },
                {
                    "category": "شرایط خاص و حقوقی",
                    "icon": "🧩",
                    "priority": "اهرم کلیدی",
                    "title": "بررسی تسهیلات اقامت کشور ثالث و بستگان در مقصد",
                    "description": "وجود اقوام در مقصد، اقامت کشور ثالث، یا معافیت‌های تحصیلی می‌توانند مسیر اسکان، تعهدنامه مالی و نوبت سفارت را بسیار آسان‌تر کنند.",
                    "action_text": "ثبت در فرم شرایط خاص"
                }
            ]
        }

    latest = dossiers[0]
    raw = {}
    if latest.raw_input_json:
        try:
            raw = json.loads(latest.raw_input_json)
        except Exception:
            raw = {}

    score = 75
    recommendations = []

    # ۱. بررسی معدل و جبران
    try:
        gpa_val = float(raw.get("gpa") or 15.0)
    except Exception:
        gpa_val = 15.0

    if gpa_val < 16.0:
        score -= 10
        recommendations.append({
            "category": "راهکار جبران معدل (GPA Compensation)",
            "icon": "📈",
            "priority": "اقدام اولویت‌دار",
            "title": "جبران معدل با آزمون GRE یا دوره‌های گواهی‌دار بین‌المللی",
            "description": f"معدل ثبت‌شده شما ({gpa_val}) در محدوده متوسط است. پیشنهاد اکید می‌شود برای متقاعدسازی کمیته پذیرش، نمره بالای ۱۶۵ در بخش Quantitative آزمون GRE یا ۲ گواهی تخصصی معتبر از پلتفرم‌های بین‌المللی (Coursera / edX) ضمیمه نمایید.",
            "action_text": "مشاهده راهکارهای تکمیلی"
        })
    else:
        score += 10
        recommendations.append({
            "category": "نقطه قوت تحصیلی (Academic Strength)",
            "icon": "🌟",
            "priority": "مزیت رقابتی",
            "title": "معدل در محدوده ممتاز؛ رقابت برای بورسیه‌ها و موقعیت‌های تحقیقاتی",
            "description": f"معدل شما ({gpa_val}) در اکثر دانشگاه‌های مقصد مزیت رقابتی بالایی ایجاد می‌کند. در انگیزه‌نامه (SOP) تولیدشده، بر دروسی که بالاترین نمرات را در آن‌ها کسب کرده‌اید و ارتباط آن‌ها با آزمایشگاه مقصد تاکید ویژه‌ای شده است.",
            "action_text": "مشاهده انگیزه‌نامه"
        })

    # ۲. بررسی سوابق گیت‌هاب
    github = (raw.get("github_url") or "").strip()
    if not github:
        score -= 5
        recommendations.append({
            "category": "تقویت نمونه‌کار فنی (Portfolio Edge)",
            "icon": "⭐",
            "priority": "توصیه موکد",
            "title": "ایجاد و مستندسازی مخازن پروژه‌ها روی گیت‌هاب",
            "description": "پروفایل گیت‌هاب در این پرونده ثبت نشده است. ایجاد حداقل ۱ الی ۲ مخزن منظم با فایل README دوزبانه مصور، دموهای زنده و تست‌های پوششی، شانس جلب نظر اساتید در مصاحبه و کمیته پذیرش را به شدت بالا می‌برد.",
            "action_text": "افزودن لینک به پرونده بعدی"
        })
    else:
        score += 5
        recommendations.append({
            "category": "بهینه‌سازی مخازن کد (GitHub Polish)",
            "icon": "🐙",
            "priority": "اقدام موثر",
            "title": "مستندسازی دوزبانه، معماری و دموی زنده در مخازن اصلی",
            "description": f"پروفایل گیت‌هاب شما ({github}) در پرونده لحاظ شد. برای اثربخشی حداکثری، اطمینان حاصل کنید که مخازن برتر دارای گیف پیش‌نمایش، دستور تک‌خطی Docker برای اجرا و تست‌های خودکار هستند.",
            "action_text": "بررسی مخازن برتر"
        })

    # ۳. بررسی شرایط خاص و بستگان
    spec = (raw.get("special_circumstances") or "").strip()
    if not spec:
        recommendations.append({
            "category": "اهرم‌های پنهان پذیرش (Hidden Leverage)",
            "icon": "🧩",
            "priority": "فرصت ارتقا",
            "title": "بررسی تسهیلات شرایط خاص و بستگان در مقصد",
            "description": "اگر عضوی از خانواده در کشور مقصد سکونت دارد، تعهدنامه رسمی مالی (Verpflichtungserklärung) یا اثبات محل سکونت اولیه می‌تواند بخش مهمی از تمکن مالی و دغدغه ویزا را رفع کند.",
            "action_text": "تکمیل در پرونده بعدی"
        })
    else:
        score += 5
        recommendations.append({
            "category": "اهرم حقوقی فعال (Legal Leverage)",
            "icon": "🛡️",
            "priority": "اعمال‌شده",
            "title": "بهره‌گیری از شرایط خاص ثبت‌شده در راهبرد ویزا و اسکان",
            "description": "جزییات خاص ثبت‌شده شما توسط ایجنت حقوقی در اسناد نهایی و چک‌لیست سفارت ادغام گردید و راهکارهای متناسب ارائه شد.",
            "action_text": "مشاهده چک‌لیست حقوقی"
        })

    # ۴. پیشنهاد اختصاصی بر مبنای کشور مقصد
    country = latest.target_country or ""
    if "germany" in country.lower():
        recommendations.append({
            "category": "راهبرد ویزا و تمکن آلمان",
            "icon": "🇩🇪",
            "priority": "رعایت الزامات رسمی",
            "title": "آماده‌سازی تمکن ۱۱,۹۰۴ یورویی و تاییدیه ZAB/VPD",
            "description": "با توجه به آخرین ابلاغیه Auswärtiges Amt، حساب مسدود ماهانه ۹۹۲ یورو است. همچنین بررسی کنید آیا دانشگاه مقصد نیاز به ارزشیابی پیش‌نیاز Uni-Assist (VPD) دارد یا خیر تا زمان را از دست ندهید.",
            "action_text": "مشاهده جزئیات سفارت"
        })
    elif "canada" in country.lower():
        recommendations.append({
            "category": "راهبرد ویزای تحصیلی کانادا",
            "icon": "🇨🇦",
            "priority": "رعایت الزامات رسمی",
            "title": "دریافت نامه استانی PAL و تمکن ۲۰,۶۳۵ دلاری IRCC",
            "description": "علاوه بر نامه پذیرش دانشگاه (LOA)، گواهی استانی PAL اجباری است. منبع وجوه تمکن باید دارای گردش حساب باسابقه حداقل ۴ ماه باشد.",
            "action_text": "بررسی الزامات IRCC"
        })
    elif "italy" in country.lower():
        recommendations.append({
            "category": "فرصت بورسیه استانی ایتالیا",
            "icon": "🇮🇹",
            "priority": "فرصت طلایی",
            "title": "تهیه مدارک درآمدی خانوار جهت بورسیه استانی DSU",
            "description": "ایتالیا امکان بورسیه استانی DSU (شامل خوابگاه و کمک‌هزینه تا ۸,۰۰۰ یورو) را ارائه می‌دهد. ترجمه مدارک مالی خانوار و گواهی ISEE Parificato را از بهار آغاز نمایید.",
            "action_text": "بررسی چک‌لیست DSU"
        })
    else:
        recommendations.append({
            "category": "ارتباط هدفمند با اساتید (Cold Outreach)",
            "icon": "✉️",
            "priority": "توصیه راهبردی",
            "title": "مکاتبه با اساتید راهنما مستند به مقالات جدید آزمایشگاه",
            "description": "قبل از ارسال درخواست رسمی، به ۲ الی ۳ استاد فعال در دپارتمان مقصد ایمیل کوتاه ارسال کنید و در پاراگراف دوم به آخرین مقاله سال جاری آن‌ها و ارتباط آن با پایان‌نامه خود ارجاع دهید.",
            "action_text": "قالب ایمیل ارتباطی"
        })

    score = max(55, min(score, 95))
    status_badge = "آمادگی بسیار خوب" if score >= 80 else ("آمادگی متوسط و نیازمند بهینه‌سازی" if score >= 65 else "نیازمند تقویت جدی")

    return {
        "has_dossier": True,
        "latest_title": latest.title,
        "target_country": latest.target_country,
        "readiness_score": score,
        "status_badge": status_badge,
        "summary": f"بر اساس تحلیل هوشمند پرونده اخیر «{latest.title}»، اقدامات زیر بیشترین تاثیر را بر ارتقای شانس پذیرش و کاهش ریسک ویزای شما دارند:",
        "recommendations": recommendations
    }


@router.get("/dashboard", response_class=HTMLResponse)
def user_dashboard(request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    if not user:
        return RedirectResponse("/login?next=/dashboard", status_code=302)
    seed_default_regulations_if_empty(db)
    dossiers = db.query(Dossier).filter(Dossier.user_id == user.id).order_by(Dossier.id.desc()).all()
    sentinel_updates = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.is_active == True).order_by(ImmigrationUpdate.id.desc()).limit(20).all()
    enhancement_tips = generate_profile_enhancement_tips(dossiers)

    return templates.TemplateResponse(request=request, name="dashboard.html", context={
        "user": user,
        "dossiers": dossiers,
        "sentinel_updates": sentinel_updates,
        "enhancement_tips": enhancement_tips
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


@router.get("/news/{update_id}", response_class=HTMLResponse)
def news_detail(update_id: int, request: Request, user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    """صفحه اختصاصی و سئو محور هر بخشنامه و خبر مهاجرتی"""
    seed_default_regulations_if_empty(db)
    update = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.id == update_id).first()
    if not update:
        raise HTTPException(status_code=404, detail="بخشنامه یا مقاله مورد نظر یافت نشد.")

    related_updates = db.query(ImmigrationUpdate).filter(
        ImmigrationUpdate.id != update_id,
        ImmigrationUpdate.is_active == True
    ).order_by(ImmigrationUpdate.id.desc()).limit(3).all()

    return templates.TemplateResponse(request=request, name="news_detail.html", context={
        "user": user,
        "update": update,
        "related_updates": related_updates
    })


@router.get("/sitemap.xml")
def sitemap_xml(user: User = Depends(get_optional_user), db: Session = Depends(get_db)):
    """نقشه سایت (خصوصی و در دسترس فقط برای مدیر کل سیستم طبق دستور حریم خصوصی)"""
    if not user or user.role != "admin":
        raise HTTPException(status_code=404, detail="صفحه یافت نشد")
    
    seed_default_regulations_if_empty(db)
    updates = db.query(ImmigrationUpdate).filter(ImmigrationUpdate.is_active == True).all()
    base_url = "https://apply.cinnamonroll.ir"

    xml_items = [
        f"""  <url>
    <loc>{base_url}/</loc>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>""",
        f"""  <url>
    <loc>{base_url}/register</loc>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>""",
        f"""  <url>
    <loc>{base_url}/login</loc>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
  </url>"""
    ]

    for u in updates:
        mod_date = u.updated_at.strftime("%Y-%m-%d") if u.updated_at else "2026-10-14"
        xml_items.append(f"""  <url>
    <loc>{base_url}/news/{u.id}</loc>
    <lastmod>{mod_date}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>""")

    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{chr(10).join(xml_items)}
</urlset>"""
    return Response(content=xml_content, media_type="application/xml")


@router.get("/robots.txt")
def robots_txt():
    """فایل استاندارد راهنمای ربات‌های جستجوگر (بدون افشای نقشه سایت داخلی)"""
    content = "User-agent: *\nAllow: /\n"
    return Response(content=content, media_type="text/plain")


