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

import asyncio
import logging
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.services.agents.sentinel_agent import (
    seed_default_regulations_if_empty,
    run_sentinel_scan
)
from app.services.ai_service import AIService

logger = logging.getLogger("applyforge.scheduler")

async def daily_sentinel_scheduler():
    """
    برنامه‌ریزی خودکار اجرای روزانه رادار هوشمند قوانین راس ساعت ۰۹:۰۰ صبح (به وقت تهران)
    """
    logger.info("Sentinel Agent: Daily 09:00 AM scheduler background task started.")
    tehran_tz = ZoneInfo("Asia/Tehran")
    
    while True:
        try:
            now_tehran = datetime.now(tehran_tz)
            # هدف: ساعت 9:00 صبح به وقت تهران
            target_tehran = now_tehran.replace(hour=9, minute=0, second=0, microsecond=0)
            if now_tehran >= target_tehran:
                target_tehran += timedelta(days=1)
            
            wait_seconds = (target_tehran - now_tehran).total_seconds()
            logger.info(f"Sentinel Agent: Next daily scan scheduled for {target_tehran.strftime('%Y-%m-%d %H:%M:%S %Z')} (in {wait_seconds:.0f} seconds).")
            
            await asyncio.sleep(wait_seconds)
            
            logger.info("Sentinel Agent: Triggering daily 09:00 AM immigration intelligence scan...")
            db = SessionLocal()
            try:
                settings = db.query(SystemSettings).first()
                base_url = settings.ai_base_url if settings and settings.ai_base_url else DEFAULT_AI_BASE_URL
                api_key = settings.ai_api_key if settings and settings.ai_api_key else DEFAULT_AI_API_KEY
                model = settings.ai_model if settings and settings.ai_model else DEFAULT_AI_MODEL
                
                ai_service = AIService(base_url=base_url, api_key=api_key, model=model)
                await run_sentinel_scan(ai_service=ai_service, db=db)
                logger.info("Sentinel Agent: 09:00 AM daily scan completed.")
            finally:
                db.close()
                
        except asyncio.CancelledError:
            logger.info("Sentinel Agent scheduler task cancelled.")
            break
        except Exception as e:
            logger.error(f"Sentinel Agent scheduler unexpected error: {e}", exc_info=True)
            await asyncio.sleep(60)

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

        # ۳. اطمینان از مقداردهی اولیه پایگاه داده رادار قوانین
        seed_default_regulations_if_empty(db)
    finally:
        db.close()

    # ۴. راه‌اندازی پس‌زمینه اسکن خودکار ساعت ۹ صبح
    scheduler_task = asyncio.create_task(daily_sentinel_scheduler())

    yield

    # متوقف‌سازی تسک پس‌زمینه هنگام خاموش شدن سرور
    scheduler_task.cancel()
    try:
        await scheduler_task
    except asyncio.CancelledError:
        pass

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
