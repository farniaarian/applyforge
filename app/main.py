"""
ApplyForge SaaS - Main Application Entrypoint
"""
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.config import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    DEFAULT_AI_BASE_URL,
    DEFAULT_AI_API_KEY,
    DEFAULT_AI_MODEL
)
from app.database import engine, Base, SessionLocal
from app.models import User, SystemSettings
from app.auth import hash_password
from app.routers.api_routes import router as api_router
from app.routers.web_routes import router as web_router

BASE_DIR = Path(__file__).resolve().parent

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ۱. ایجاد تمام جداول در صورت عدم وجود
    Base.metadata.create_all(bind=engine)

    # ۲. ایجاد کاربر مدیر و تنظیمات پایه در نخستین اجرا
    db: Session = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.email == ADMIN_EMAIL.lower()).first()
        if not admin_user:
            admin_user = User(
                email=ADMIN_EMAIL.lower(),
                hashed_password=hash_password(ADMIN_PASSWORD),
                role="admin",
                credits=9999
            )
            db.add(admin_user)
            db.commit()
        else:
            admin_user.hashed_password = hash_password(ADMIN_PASSWORD)
            admin_user.role = "admin"
            db.commit()


        settings = db.query(SystemSettings).first()
        if not settings:
            settings = SystemSettings(
                ai_base_url=DEFAULT_AI_BASE_URL,
                ai_api_key=DEFAULT_AI_API_KEY,
                ai_model=DEFAULT_AI_MODEL,
                site_title="ApplyForge SaaS"
            )
            db.add(settings)
            db.commit()
    finally:
        db.close()

    yield

app = FastAPI(
    title="ApplyForge SaaS",
    description="Universal Study & Career Dossier Generation Platform with Multi-Agent AI",
    version="1.0.0",
    lifespan=lifespan
)

# اتصال مسیرهای وب و API
app.include_router(api_router)
app.include_router(web_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
