"""
Dossier Pipeline Orchestrator (Async Background Runner)
مدیریت خط لوله پردازش چند ایجنتی پرونده متقاضی به صورت ناهمگام در پس‌زمینه
"""
import json
import logging
from pathlib import Path
from sqlalchemy.orm import Session
from app.models import Dossier, SystemSettings
from app.services.grading_service import calculate_destination_gpa
from app.services.github_service import inspect_github_profile
from app.services.ai_service import AIService
from app.services.agents.geolegal_agent import run_geolegal_agent
from app.services.agents.academic_agent import run_academic_agent
from app.services.agents.profile_agent import run_profile_agent
from app.services.agents.synthesizer_agent import run_synthesizer_agent
from app.config import DEFAULT_AI_BASE_URL, DEFAULT_AI_API_KEY, DEFAULT_AI_MODEL

logger = logging.getLogger(__name__)

async def process_dossier_pipeline(dossier_id: int, db_factory):
    """
    اجرای گام‌به‌گام ایجنت‌ها روی پرونده متقاضی در پس‌زمینه (Background Task)
    """
    db: Session = db_factory()
    try:
        dossier: Dossier = db.query(Dossier).filter(Dossier.id == dossier_id).first()
        if not dossier:
            return

        raw_data = json.loads(dossier.raw_input_json)
        target_country = raw_data.get("target_country", "Germany")

        dossier.status = "processing"
        dossier.step_progress = f"مرحله ۱ از ۵: استخراج نمره معادل استاندارد {target_country} و واکشی سورس‌های گیت‌هاب..."
        db.commit()

        storage_path = Path(dossier.storage_dir)

        # دریافت تنظیمات هوش مصنوعی (تنظیمات ادمین در دیتابیس یا مقادیر اختصاصی کاربر یا پیش‌فرض‌ها)
        settings: SystemSettings = db.query(SystemSettings).first()
        base_url = raw_data.get("custom_ai_base_url") or (settings.ai_base_url if settings and settings.ai_base_url else DEFAULT_AI_BASE_URL)
        api_key = raw_data.get("custom_ai_api_key") or (settings.ai_api_key if settings and settings.ai_api_key else DEFAULT_AI_API_KEY)
        model = raw_data.get("custom_ai_model") or (settings.ai_model if settings and settings.ai_model else DEFAULT_AI_MODEL)

        ai_service = AIService(base_url=base_url, api_key=api_key, model=model)

        # گام ۱: محاسبه نمره معادل استاندارد کشور مقصد
        gpa_val = float(raw_data.get("gpa", 15.0))
        scale_max = float(raw_data.get("scale_max", 20.0))
        scale_min_pass = float(raw_data.get("scale_min_pass", 10.0))
        grading_eval = calculate_destination_gpa(
            target_country=target_country,
            gpa=gpa_val,
            scale_max=scale_max,
            scale_min_pass=scale_min_pass
        )

        # واکشی گیت‌هاب در صورت وجود
        github_res = None
        github_user = raw_data.get("github_username")
        if github_user:
            github_res = await inspect_github_profile(github_user)

        # گام ۲: واکشی رادار هوشمند قوانین و اجرای GeoLegal Agent
        dossier.step_progress = f"مرحله ۲ از ۵: تطبیق با رادار هوشمند قوانین (Sentinel) و تحلیل حقوقی/ویزا توسط GeoLegal Agent..."
        db.commit()
        from app.services.agents.sentinel_agent import get_active_legal_intelligence
        sentinel_intel = get_active_legal_intelligence(country=target_country, db=db)
        geolegal_res = await run_geolegal_agent(ai_service=ai_service, data=raw_data, sentinel_intelligence=sentinel_intel)

        # گام ۳: اجرای ایجنت تطبیق دانشگاهی (Academic Matchmaking Agent)
        dossier.step_progress = f"مرحله ۳ از ۵: تحلیل و تطبیق دانشگاه‌های برتر {raw_data.get('target_city', '')} (پلن A و B) توسط Academic Agent..."
        db.commit()
        academic_res = await run_academic_agent(ai_service=ai_service, data=raw_data, grading_eval=grading_eval)

        # گام ۴: اجرای ایجنت بازرسی سوابق، لینکدین و برگ‌های برنده (Profile Agent)
        dossier.step_progress = "مرحله ۴ از ۵: استخراج برگ‌های برنده و تحلیل لینکدین توسط Profile Agent..."
        db.commit()
        profile_res = await run_profile_agent(ai_service=ai_service, data=raw_data, github_data=github_res)

        # گام ۵: اجرای ایجنت سنتز اسناد نهایی (Synthesizer Agent)
        dossier.step_progress = "مرحله ۵ از ۵: نگارش رزومه Markdown، سورس لاتک ModernCV، انگیزه‌نامه و داشبورد تعاملی..."
        db.commit()
        generated_files = await run_synthesizer_agent(
            ai_service=ai_service,
            data=raw_data,
            grading_eval=grading_eval,
            geolegal_res=geolegal_res,
            academic_res=academic_res,
            profile_res=profile_res,
            output_dir=storage_path
        )

        # ثبت خروجی نهایی
        final_result = {
            "grading_eval": grading_eval,
            "bavarian_eval": grading_eval,  # سازگاری با ریدرهای قبلی
            "github_profile": github_res,
            "geolegal": geolegal_res,
            "academic": academic_res,
            "profile": profile_res,
            "sentinel_intelligence": sentinel_intel,
            "files": generated_files
        }

        dossier.status = "completed"
        dossier.step_progress = "پردازش با موفقیت تکمیل شد! اسناد و داشبورد آماده بهره‌برداری هستند."
        dossier.result_json = json.dumps(final_result, ensure_ascii=False)
        db.commit()

    except Exception as e:
        logger.exception(f"Error processing dossier {dossier_id}: {str(e)}")
        if dossier:
            dossier.status = "failed"
            dossier.error_message = str(e)
            dossier.step_progress = f"خطا در پردازش هوش مصنوعی: {str(e)}"
            db.commit()
    finally:
        db.close()
