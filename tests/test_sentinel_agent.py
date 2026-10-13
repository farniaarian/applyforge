"""
Test Suite for Legal Sentinel Agent (رادار هوشمند قوانین مهاجرتی و تمکن مالی)
"""
import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.models import User, SystemSettings, ImmigrationUpdate
from app.services.agents.sentinel_agent import (
    seed_default_regulations_if_empty,
    get_active_legal_intelligence,
    run_sentinel_scan
)
from app.services.agents.geolegal_agent import run_geolegal_agent
from app.services.ai_service import AIService
from app.auth import hash_password, create_access_token
from app.main import app

# دیتابیس تستی در حافظه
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
    db = TestingSessionLocal()

    admin = User(
        email="root",
        hashed_password=hash_password("zoxfev-6mufhE-qecmav"),
        role="admin",
        credits=999
    )
    user = User(
        email="student@example.com",
        hashed_password=hash_password("Pass1234"),
        role="user",
        credits=2
    )
    settings = SystemSettings(
        ai_base_url="https://api.9router.com/v1",
        ai_api_key="test-key",
        ai_model="google/gemini-2.0-flash-exp:free"
    )
    db.add(admin)
    db.add(user)
    db.add(settings)
    db.commit()
    db.close()

    yield

    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.pop(get_db, None)


def test_seed_default_regulations():
    db = TestingSessionLocal()
    try:
        # بار اول باید آیتم‌ها تزریق شوند
        count1 = seed_default_regulations_if_empty(db)
        assert count1 > 0
        total = db.query(ImmigrationUpdate).count()
        assert total == count1

        # بار دوم نباید تکراری اضافه شود
        count2 = seed_default_regulations_if_empty(db)
        assert count2 == count1
        assert db.query(ImmigrationUpdate).count() == count1
    finally:
        db.close()


def test_get_active_legal_intelligence_filtering():
    db = TestingSessionLocal()
    try:
        seed_default_regulations_if_empty(db)

        # واکشی برای آلمان
        de_intel = get_active_legal_intelligence("Germany", db)
        assert len(de_intel) > 0
        countries = [x["country"] for x in de_intel]
        assert "Germany" in countries
        titles = [x["title"] for x in de_intel]
        assert any("Sperrkonto" in t or "حساب مسدود" in t for t in titles)

        # واکشی برای کانادا
        ca_intel = get_active_legal_intelligence("Canada", db)
        assert len(ca_intel) > 0
        assert any("۲۰,۶۳۵" in x["title"] or "IRCC" in x["source_name"] for x in ca_intel)
    finally:
        db.close()


@pytest.mark.asyncio
async def test_run_sentinel_scan_mock():
    db = TestingSessionLocal()
    try:
        mock_ai = AIService(base_url="http://fake", api_key="fake", model="fake")
        mock_response = """
        {
          "scan_status": "success",
          "scan_summary": "آزمایش اسکن رادار",
          "updates": [
            {
              "country": "Germany",
              "country_code": "DE",
              "category": "تمکن مالی",
              "title": "افزایش آزمایشی جدید حساب مسدود به ۱۲,۰۰۰ یورو",
              "summary": "تست آزمایشی واحد",
              "key_changes": "مبلغ ۱۲,۰۰۰ یورو",
              "impact_level": "بحرانی (Critical)",
              "source_name": "تست رسمی",
              "source_url": "https://test.com",
              "effective_date": "۲۰۲۵"
            }
          ]
        }
        """
        mock_ai.chat_completion = AsyncMock(return_value=mock_response)

        result = await run_sentinel_scan(mock_ai, db, target_countries=["Germany"])
        assert result["success"] is True
        assert result["new_updates_count"] >= 1

        # بررسی در دیتابیس
        saved = db.query(ImmigrationUpdate).filter(
            ImmigrationUpdate.title == "افزایش آزمایشی جدید حساب مسدود به ۱۲,۰۰۰ یورو"
        ).first()
        assert saved is not None
        assert saved.country == "Germany"

        # بررسی به‌روزرسانی SystemSettings
        settings = db.query(SystemSettings).first()
        assert settings.last_sentinel_run is not None
        assert "اسکن موفق" in settings.sentinel_status
    finally:
        db.close()


@pytest.mark.asyncio
async def test_geolegal_agent_with_sentinel_intel():
    mock_ai = AIService(base_url="http://fake", api_key="fake", model="fake")
    mock_response = """
    {
      "tuition_policy": {
        "annual_fee_eur": "۰ یورو",
        "legal_basis": "قانون آموزش عالی بایرن BayHIG",
        "exemptions_available": "معافیت کامل"
      },
      "financial_proof": {
        "blocked_account_amount": "۱۱,۹۰۴ یورو در سال (۹۹۲ یورو در ماه)",
        "sponsorship_option": "تعهدنامه رسمی ماده ۶۸ AufenthG",
        "recommendation": "افتتاح حساب مسدود در کوراکل یا اکسپاتریو"
      },
      "visa_and_embassy_pathway": {
        "primary_jurisdiction": "ویزامتریک تهران",
        "fast_track_options": "اقدام از طریق مسقط با اقامت عمان",
        "estimated_waiting_and_processing": "۱۰ الی ۱۲ ماه",
        "military_or_exit_guidance": "وثیقه خروج دانشجویی"
      },
      "housing_and_registration": {
        "registration_office": "Bürgeramt München",
        "student_dorms": "Studierendenwerk München",
        "housing_strategy": "ثبت‌نام زودهنگام در خوابگاه"
      },
      "special_circumstances_analysis": {
        "third_country_impact": "تسهیل وقت سفارت با کارت اقامت عمان",
        "family_leverage_strategy": "کاهش هزینه با سکونت اولیه نزد بستگان",
        "custom_recommendations": "ارائه مدارک ثبت‌نام"
      },
      "sentinel_alerts_applied": [
        "افزایش تمکن مالی به ۱۱,۹۰۴ یورو اعمال گردید."
      ]
    }
    """
    mock_ai.chat_completion = AsyncMock(return_value=mock_response)

    sentinel_intel = [
        {
            "category": "تمکن مالی",
            "title": "افزایش حساب مسدود به ۱۱,۹۰۴ یورو",
            "key_changes": "ماهانه ۹۹۲ یورو",
            "source_name": "Auswärtiges Amt"
        }
    ]

    res = await run_geolegal_agent(
        ai_service=mock_ai,
        data={
            "target_country": "Germany",
            "target_city": "Munich",
            "special_circumstances": "تابعیت یا اقامت عمان"
        },
        sentinel_intelligence=sentinel_intel
    )

    assert "financial_proof" in res
    assert "۱۱,۹۰۴" in res["financial_proof"]["blocked_account_amount"]
    assert "sentinel_alerts_applied" in res
    assert len(res["sentinel_alerts_applied"]) > 0


def test_api_sentinel_endpoints():
    client = TestClient(app)

    # ۱. دریافت عمومی بخشنامه‌ها
    res = client.get("/api/sentinel/updates")
    assert res.status_code == 200
    updates = res.json()
    assert len(updates) > 0

    # ۲. فیلتر بر اساس کشور
    res_de = client.get("/api/sentinel/updates?country=Germany")
    assert res_de.status_code == 200
    de_list = res_de.json()
    assert len(de_list) > 0
    assert all("germany" in x["country"].lower() for x in de_list)

    # ۳. ورود ادمین root و ایجاد دستی بخشنامه
    db = TestingSessionLocal()
    admin_user = db.query(User).filter(User.role == "admin").first()
    token = create_access_token({"sub": str(admin_user.id), "role": "admin"})
    db.close()
    auth_header = {"Authorization": f"Bearer {token}"}

    payload = {
        "country": "Germany",
        "country_code": "DE",
        "category": "ویزا و سفارت",
        "title": "تغییر فرایند ویزای تحصیلی ۲۰۲۵",
        "summary": "تست ایجاد دستی توسط ادمین",
        "key_changes": "تغییر وقت‌ها به پورتال جدید",
        "impact_level": "مهم (High)",
        "source_name": "سفارت آلمان",
        "source_url": "https://teheran.diplo.de",
        "effective_date": "۲۰۲۵"
    }

    create_res = client.post("/api/admin/sentinel/update", headers=auth_header, json=payload)
    assert create_res.status_code == 200
    created_data = create_res.json()
    assert created_data["success"] is True
    update_id = created_data["id"]

    # ۴. حذف بخشنامه ایجادشده
    del_res = client.delete(f"/api/admin/sentinel/update/{update_id}", headers=auth_header)
    assert del_res.status_code == 200
    assert del_res.json()["success"] is True


def test_landing_page_and_seo_routes():
    """
    بررسی لندینگ پیج جدید، صفحات وبلاگی مجزای اخبار و فایل‌های SEO
    """
    client = TestClient(app)
    db = TestingSessionLocal()
    seed_default_regulations_if_empty(db)
    sample_news = db.query(ImmigrationUpdate).first()
    db.close()

    # ۱. تست لندینگ پیج اصلی (/)
    res_index = client.get("/")
    assert res_index.status_code == 200
    html_index = res_index.text
    assert "اپلای‌فورج" in html_index or "ApplyForge" in html_index
    assert "رادار و مجله هوشمند قوانین مهاجرتی" in html_index
    assert "ماشین حساب باواریا" not in html_index
    assert "9router" not in html_index

    # ۲. تست صفحه جزییات خبر و رگولیشن با متاتگ‌های SEO
    assert sample_news is not None
    res_news = client.get(f"/news/{sample_news.id}")
    assert res_news.status_code == 200
    html_news = res_news.text
    assert sample_news.title in html_news
    assert "schema.org" in html_news
    assert "NewsArticle" in html_news

    # ۳. تست sitemap.xml: عموم کاربران نباید به آن دسترسی داشته باشند (۴۰۴)
    res_sitemap_public = client.get("/sitemap.xml")
    assert res_sitemap_public.status_code == 404

    # ادمین سیستم با احراز هویت امکان مشاهده نقشه سایت را دارد
    db = TestingSessionLocal()
    admin_user = db.query(User).filter(User.role == "admin").first()
    token = create_access_token({"sub": str(admin_user.id), "role": "admin"})
    db.close()
    client.cookies.set("access_token", token)

    res_sitemap_admin = client.get("/sitemap.xml")
    assert res_sitemap_admin.status_code == 200
    assert "application/xml" in res_sitemap_admin.headers.get("content-type", "")
    assert "<urlset" in res_sitemap_admin.text

    # ۴. تست robots.txt: عدم افشای آدرس نقشه سایت به عموم
    res_robots = client.get("/robots.txt")
    assert res_robots.status_code == 200
    assert "text/plain" in res_robots.headers.get("content-type", "")
    assert "Sitemap:" not in res_robots.text

    # ۵. تست داشبورد کاربری و بخش راهکارهای هوشمند ارتقای پرونده (Profile Booster Engine)
    res_dashboard = client.get("/dashboard")
    assert res_dashboard.status_code == 200
    html_dash = res_dashboard.text
    assert "راهکارهای هوشمند ارتقای شانس پذیرش پرونده" in html_dash
    assert "امتیاز آمادگی پرونده" in html_dash
    assert "Profile Booster Engine" in html_dash

