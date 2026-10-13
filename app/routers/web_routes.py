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
def sitemap_xml(db: Session = Depends(get_db)):
    """نقشه سایت داینامیک برای موتورهای جستجو (GoogleBot / Bing)"""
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
    """فایل استاندارد راهنمای ربات‌های جستجوگر"""
    content = """User-agent: *
Allow: /
Sitemap: https://apply.cinnamonroll.ir/sitemap.xml
"""
    return Response(content=content, media_type="text/plain")


