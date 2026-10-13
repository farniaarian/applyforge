"""
Automated Verification & Test Suite for ApplyForge SaaS
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.models import User, LicenseKey, SystemSettings
from app.services.bavarian_service import calculate_bavarian_gpa
from app.services.license_service import create_license_keys, redeem_license
from app.auth import hash_password, verify_password
from app.main import app

from sqlalchemy.pool import StaticPool

# دیتابیس تستی در حافظه (In-Memory SQLite با StaticPool)
TEST_DB_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture(autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db
    # ایجاد ادمین تستی
    db = TestingSessionLocal()
    admin = User(
        email="testadmin@applyforge.local",
        hashed_password=hash_password("AdminPass123"),
        role="admin",
        credits=10
    )
    db.add(admin)
    settings = SystemSettings(
        ai_base_url="https://api.9router.com/v1",
        ai_api_key="test-key",
        ai_model="test-model"
    )
    db.add(settings)
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.pop(get_db, None)

from app.services.grading_service import calculate_destination_gpa

def test_destination_gpa_germany():
    """تست نمره‌دهی برای مقصد آلمان"""
    res = calculate_destination_gpa(target_country="Germany", gpa=15.67, scale_max=20.0, scale_min_pass=10.0)
    assert res["system_code"] == "DE_BAVARIAN"
    assert 2.2 <= res["numeric_grade"] <= 2.4
    assert res["classification"] == "Gut"

def test_destination_gpa_usa_canada():
    """تست نمره‌دهی برای مقصد آمریکا و کانادا"""
    res = calculate_destination_gpa(target_country="USA", gpa=17.5, scale_max=20.0, scale_min_pass=10.0)
    assert res["system_code"] == "US_GPA"
    assert "4.0" in res["converted_grade"]
    assert res["numeric_grade"] >= 3.3

def test_destination_gpa_uk():
    """تست نمره‌دهی برای مقصد بریتانیا"""
    res = calculate_destination_gpa(target_country="UK", gpa=18.0, scale_max=20.0, scale_min_pass=10.0)
    assert res["system_code"] == "UK_HONOURS"
    assert "First-Class" in res["converted_grade"]

def test_destination_gpa_italy():
    """تست نمره‌دهی برای مقصد ایتالیا (مقیاس ۱۱۰)"""
    res = calculate_destination_gpa(target_country="Italy", gpa=16.0, scale_max=20.0, scale_min_pass=10.0)
    assert res["system_code"] == "IT_110"
    assert "/ 110" in res["converted_grade"]
    assert res["numeric_grade"] >= 80

def test_destination_gpa_france_and_netherlands():
    """تست نمره‌دهی برای فرانسه و هلند"""
    res_fr = calculate_destination_gpa(target_country="France", gpa=16.0, scale_max=20.0, scale_min_pass=10.0)
    assert res_fr["system_code"] == "FR_20"
    assert "/ 20" in res_fr["converted_grade"]

    res_nl = calculate_destination_gpa(target_country="Netherlands", gpa=16.0, scale_max=20.0, scale_min_pass=10.0)
    assert res_nl["system_code"] == "NL_10"
    assert "/ 10" in res_nl["converted_grade"]

def test_license_cycle():
    """تست چرخه کامل تولید لایسنس، فعال‌سازی و جلوگیری از استفاده مجدد"""
    db = TestingSessionLocal()
    user = User(
        email="customer@domain.com",
        hashed_password=hash_password("Pass1234"),
        role="user",
        credits=0
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # ۱. تولید لایسنس
    keys = create_license_keys(db=db, count=1, credits_per_key=3)
    assert len(keys) == 1
    key_code = keys[0].key_code
    assert key_code.startswith("FORGE-")

    # ۲. ردیم موفق
    redeem_res = redeem_license(db=db, user=user, key_code=key_code)
    assert redeem_res["success"] is True
    assert redeem_res["new_balance"] == 3
    assert user.credits == 3

    # ۳. تلاش برای ردیم مجدد همان کد -> باید خطا دهد
    retry_res = redeem_license(db=db, user=user, key_code=key_code)
    assert retry_res["success"] is False
    assert "قبلاً استفاده شده" in retry_res["message"]

    db.close()

def test_api_auth_and_user_flow():
    """تست جریان اندپوینتهای ثبت‌نام، لاگین و دریافت پروفایل با TestClient"""
    client = TestClient(app)

    # ثبت‌نام کاربر جدید
    reg_res = client.post("/api/auth/register", json={
        "email": "newuser@test.com",
        "password": "Password123"
    })
    assert reg_res.status_code == 200
    data = reg_res.json()
    assert data["success"] is True
    assert data["user"]["credits"] == 0  # شروع بدون اعتبار رایگان؛ ۵۰٪ تخفیف اعمال می‌شود

    token = data["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # استعلام وضعیت کاربر
    me_res = client.get("/api/user/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "newuser@test.com"
    assert me_res.json()["credits"] == 0

import json
from unittest.mock import patch
from app.services.orchestrator import process_dossier_pipeline
from app.models import Dossier
from pathlib import Path

@pytest.mark.asyncio
async def test_full_dossier_pipeline_end_to_end(tmp_path):
    """تست اجرای کامل ۵ مرحله پردازش خط لوله پرونده و تولید همه اسناد"""
    db = TestingSessionLocal()
    user = User(
        email="student@univ.de",
        hashed_password=hash_password("Pass123"),
        role="user",
        credits=5
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    dossier_dir = tmp_path / "test_dossier_1"
    dossier_dir.mkdir(parents=True, exist_ok=True)

    input_payload = {
        "title": "پرونده تستی مونیخ",
        "full_name": "Reza Rahmani",
        "email": "reza@example.com",
        "citizenship": "Iranian",
        "residency": "Iran",
        "target_country": "Germany",
        "target_city": "Munich",
        "target_region": "Bavaria",
        "target_field": "Data Science",
        "degree_sought": "Master of Science (M.Sc.)",
        "current_university": "University of Tehran",
        "current_major": "Software Engineering",
        "gpa": 16.5,
        "scale_max": 20.0,
        "scale_min_pass": 10.0,
        "language_skills": "English C1, German B1",
        "work_experience": "Software Engineer at Tech Corp",
        "linkedin_text": "Experienced Python and ML developer",
        "github_username": "",
        "key_projects": "Large scale distributed data pipeline",
        "technical_skills": "Python, SQL, Apache Spark",
        "financial_status": "حساب مسدود",
        "family_in_target": "خیر"
    }

    dossier = Dossier(
        user_id=user.id,
        title="پرونده مونیخ",
        target_country="Germany",
        target_city="Munich",
        target_field="Data Science",
        degree_sought="Master of Science (M.Sc.)",
        status="pending",
        step_progress="شروع",
        raw_input_json=json.dumps(input_payload),
        storage_dir=str(dossier_dir)
    )
    db.add(dossier)
    db.commit()
    db.refresh(dossier)

    # شبیه‌سازی پاسخ‌های هوش مصنوعی برای هر ایجنت
    async def mock_chat(self, messages, temperature=0.4, max_tokens=4000, response_format=None):
        content = messages[-1]["content"]
        if "قوانین آموزش عالی" in content or "tuition_policy" in content:
            return json.dumps({
                "tuition_policy": {"annual_fee_eur": "۰ یورو", "legal_basis": "قانون BayHIG بایرن", "exemptions_available": "رایگان برای همه"},
                "financial_proof": {"blocked_account_amount": "۱۱,۹۰۴ یورو", "sponsorship_option": "تعهدنامه مالی VE", "recommendation": "حساب مسدود"},
                "visa_and_embassy_pathway": {"primary_jurisdiction": "سفارت تهران", "fast_track_options": "مسقط", "estimated_waiting_and_processing": "۴ هفته", "military_or_exit_guidance": "وثیقه سجاد"},
                "housing_and_registration": {"registration_office": "Bürgeramt Munich", "student_dorms": "Studierendenwerk München", "housing_strategy": "ثبت‌نام زودهنگام در خوابگاه"}
            })
        elif "دانشگاه اولویت اول" in content or "plan_a" in content:
            return json.dumps({
                "academic_summary": {"admission_chance_rating": "۹۰٪", "anabin_status": "H+ معتبر", "ects_and_prerequisites_check": "تطبیق کامل دروس ریاضی و کامپیوتر"},
                "plan_a": {"university_name": "Hochschule München (HM)", "program_name": "M.Sc. Data Science", "portal_type": "Primuss", "intake_semester": "Sommersemester", "application_window": "۱۵ نوامبر تا ۱۵ ژانویه", "tuition_eur": "۰ یورو", "pros_and_advantages": ["شهریه صفر", "پذیرش سریع"]},
                "plan_b": {"university_name": "Technical University of Munich (TUM)", "program_name": "M.Sc. Data Engineering and Analytics", "portal_type": "TUMonline", "intake_semester": "Wintersemester", "application_window": "مه تا ژوئیه", "tuition_eur": "۰ یورو", "pros_and_advantages": ["رتبه جهانی ممتاز"]},
                "nearby_alternatives": [{"city": "Augsburg", "university": "Universität Augsburg", "program": "Data Science"}]
            })
        elif "winning_cards" in content:
            return json.dumps({
                "professional_headline": "Data Science & Systems Engineer",
                "executive_summary_fa": "مهندس نرم‌افزار و تحلیل‌گر داده با تخصص در سیستم‌های توزیع‌شده.",
                "winning_cards": [{"title": "پروژه خط لوله داده توزیع‌شده", "impact": "نقطه تمایز در کار با کلان‌داده"}],
                "curated_projects": [{"name": "Distributed Data Pipeline", "category": "Big Data", "tech_stack": ["Python", "Spark"], "description": "High performance data ingestion"}],
                "synthesized_work_experience": [{"role": "Senior Engineer", "company": "Tech Corp", "period": "2023-Present", "key_achievements": ["30% latency reduction"]}],
                "refined_skills": {"core_technical": ["Python", "Spark"], "tools_and_frameworks": ["Docker"], "methodologies_and_soft_skills": ["Agile"]}
            })
        elif "moderncv" in content:
            return "\\documentclass[11pt,a4paper,sans]{moderncv}\n\\firstname{Reza}\\familyname{Rahmani}\n\\begin{document}\n\\makecvtitle\n\\end{document}"
        elif "Motivation Letter" in content:
            return "Dear Admissions Committee,\n\nI am writing to express my strong enthusiasm for the M.Sc. Data Science program..."
        elif "چک‌لیست" in content:
            return "# چک‌لیست اپلای مونیخ\n- مدارک ترجمه شده\n- کارنامه زبان\n- انگیزه‌نامه"
        else:
            return "# گزارش راهبردی پرونده مونیخ\nتحلیل جامع شانس قبولی در مونیخ..."

    with patch("app.services.ai_service.AIService.chat_completion", new=mock_chat):
        await process_dossier_pipeline(dossier.id, TestingSessionLocal)

    db.refresh(dossier)
    assert dossier.status == "completed"
    assert "تکمیل شد" in dossier.step_progress

    # بررسی وجود فایل‌های تولید شده روی دیسک
    assert (dossier_dir / "master_profile.json").exists()
    assert (dossier_dir / "analysis_report.md").exists()
    assert (dossier_dir / "cv_customized.md").exists()
    assert (dossier_dir / "cv_customized.tex").exists()
    assert (dossier_dir / "motivation_letter.md").exists()
    assert (dossier_dir / "checklist_and_timeline.md").exists()
    assert (dossier_dir / "dashboard.html").exists()

    with open(dossier_dir / "master_profile.json", "r", encoding="utf-8") as f:
        saved_profile = json.load(f)
        assert "special_circumstances" in saved_profile["applicant"]

    db.close()


