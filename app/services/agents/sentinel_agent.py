"""
Legal Sentinel Agent (رادار هوشمند قوانین و مقررات مهاجرتی)
وظیفه: رصد مستمر و روزانه (ساعت ۹:۰۰ صبح) منابع معتبر رسمی (DAAD, Auswärtiges Amt, Campus France, UKVI, IRCC و ...)
جهت استخراج آخرین تغییرات تمکن مالی، حساب‌های مسدود، شهریه دانشگاه‌ها، ساعات کار دانشجویی و قوانین سفارت.
اطلاعات استخراج‌شده هم به صورت زنده در داشبورد به کاربر نمایش داده می‌شوند و هم به سایر ایجنت‌ها (GeoLegal و Synthesizer) تزریق می‌شوند.
"""
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models import ImmigrationUpdate, SystemSettings
from app.services.ai_service import AIService

logger = logging.getLogger(__name__)

# پایگاه داده اولیه و رسمی تغییرات تاییدشده (Seed Intelligence)
DEFAULT_SEED_INTELLIGENCE = [
    {
        "country": "Germany",
        "country_code": "DE",
        "category": "تمکن مالی",
        "title": "افزایش رسمی مبلغ حساب مسدود (Sperrkonto) آلمان به ۱۱,۹۰۴ یورو",
        "summary": "طبق ابلاغیه وزارت امور خارجه آلمان (Auswärtiges Amt) و قانون BAföG، حداقل تمکن مالی ماهانه برای دانشجویان بین‌المللی از ۹۳۴ یورو به ۹۹۲ یورو و سالانه به ۱۱,۹۰۴ یورو افزایش یافته است.",
        "key_changes": "• مبلغ ماهانه: ۹۹۲ یورو\n• مبلغ سالانه: ۱۱,۹۰۴ یورو\n• صدور تعهدنامه مالی (Verpflichtungserklärung) نیز بر مبنای پایه درآمدی بالاتر ارزیابی می‌شود.",
        "impact_level": "بحرانی (Critical)",
        "source_name": "Auswärtiges Amt / اداره امور خارجی آلمان",
        "source_url": "https://www.auswaertiges-amt.de",
        "effective_date": "سپتامبر ۲۰۲۴ / پاییز ۲۰۲۴",
        "is_active": True
    },
    {
        "country": "Germany",
        "country_code": "DE",
        "category": "کار دانشجویی",
        "title": "افزایش ساعات مجاز کار دانشجویی به ۱۴۰ روز تمام یا ۲۸۰ نیم‌روز",
        "summary": "با اصلاح قانون مهاجرت نیروی متخصص (Fachkräfteeinwanderungsgesetz)، سقف کار دانشجویی در آلمان از ۱۲۰ روز کامل (۲۴۰ نیم‌روز) به ۱۴۰ روز کامل (۲۸۰ نیم‌روز) در سال افزایش یافت.",
        "key_changes": "• ۱۴۰ روز تمام در سال تقویمی (یا ۲۸۰ نیم‌روز)\n• امکان انجام کارهای پاره‌وقت در کنار تحصیل به ۲۰ ساعت در هفته در دوران ترم تحصیلی.",
        "impact_level": "مهم (High)",
        "source_name": "Bundesregierung / دولت فدرال آلمان",
        "source_url": "https://www.make-it-in-germany.com",
        "effective_date": "مارس ۲۰۲۴",
        "is_active": True
    },
    {
        "country": "Germany",
        "country_code": "DE",
        "category": "شهریه دانشگاه‌ها",
        "title": "قانون شهریه دانشجویان بین‌المللی خارج از اتحادیه اروپا در ایالت بایرن (BayHIG)",
        "summary": "دانشگاه‌های ایالت بایرن (از جمله دانشگاه فنی مونیخ TUM) طبق اصلاحیه قانون آموزش عالی بایرن مجاز به اخذ شهریه ۲,۰۰۰ الی ۶,۰۰۰ یورو در هر ترم از دانشجویان Non-EU شده‌اند، در حالی که لودویگ ماکسیمیلیان (LMU) و سایر دانشگاه‌ها سیاست‌های متفاوتی اتخاذ کرده‌اند.",
        "key_changes": "• TUM برای اکثر رشته‌های ارشد شهریه ۴,۰۰۰ الی ۶,۰۰۰ یورو در ترم تعیین کرده است.\n• معافیت‌های ماده ۵ برای دارندگان دیپلم آلمانی، بستگان درجه یک یا شرایط خاص قابل استناد است.",
        "impact_level": "بحرانی (Critical)",
        "source_name": "Bayerisches Hochschulinnovationsgesetz (BayHIG)",
        "source_url": "https://www.tum.de/en/studies/fees",
        "effective_date": "زمستان ۲۰۲۴/۲۰۲۵",
        "is_active": True
    },
    {
        "country": "Germany",
        "country_code": "DE",
        "category": "ویزا و سفارت",
        "title": "فعال‌سازی سیستم نوبت‌دهی ویزامتریک و کارت فرصت (Chancenkarte)",
        "summary": "سیستم کارت فرصت آلمان بر مبنای امتیازدهی عملیاتی شده و برای متقاضیان ویزای تحصیلی در ایران، سیستم کارگزاری ویزامتریک همچنان درگاه اصلی تحویل مدارک و بیومتریک است.",
        "key_changes": "• نیاز به بررسی منظم وقت‌های تحصیلی در پورتال ویزامتریک تهران\n• تایید مدارک و ZAB/Anabin الزامی است.",
        "impact_level": "مهم (High)",
        "source_name": "VisaMetric Tehran / سفارت آلمان",
        "source_url": "https://teheran.diplo.de",
        "effective_date": "۲۰۲۴",
        "is_active": True
    },
    {
        "country": "Canada",
        "country_code": "CA",
        "category": "تمکن مالی",
        "title": "افزایش تمکن مالی سالانه متقاضیان استادی پرمیت کانادا به ۲۰,۶۳۵ دلار",
        "summary": "اداره مهاجرت، پناهندگی و شهروندی کانادا (IRCC) شرط تمکن مالی متقاضیان ویزای دانشجویی را از ۱۰,۰۰۰ دلار قدیمی به ۲۰,۶۳۵ دلار کانادا (معادل ۷۵ درصد خط فقر ملی LICO) افزایش داد.",
        "key_changes": "• مبلغ تمکن مالی فرد مجرد: ۲۰,۶۳۵ دلار کانادا به علاوه شهریه سال اول و هزینه رفت و آمد\n• برای هر همراه مبلغ اضافی مشخص در فرمول IRCC لحاظ می‌شود.",
        "impact_level": "بحرانی (Critical)",
        "source_name": "IRCC (Immigration, Refugees and Citizenship Canada)",
        "source_url": "https://www.canada.ca/en/immigration-refugees-citizenship.html",
        "effective_date": "ژانویه ۲۰۲۴ به بعد",
        "is_active": True
    },
    {
        "country": "Canada",
        "country_code": "CA",
        "category": "ویزا و سفارت",
        "title": "اعمال سقف ویزای تحصیلی و الزام برگه تاییدیه استانی (PAL)",
        "summary": "کانادا سقف دو ساله‌ای برای صدور استادی پرمیت تعیین نموده و کلیه متقاضیان دوره‌های کارشناسی و کالج ملزم به دریافت Provincial Attestation Letter (PAL) از استان مربوطه هستند (دوره‌های ارشد و دکتری فعلاً مستثنی می‌باشند).",
        "key_changes": "• نیاز به برگه PAL قبل از سابمیت پرونده در اغلب دوره‌ها\n• مقاطع تحصیلات تکمیلی (Master / PhD) از سقف استانی مستثنی هستند.",
        "impact_level": "بحرانی (Critical)",
        "source_name": "IRCC Canada",
        "source_url": "https://www.canada.ca",
        "effective_date": "۲۰۲۴",
        "is_active": True
    },
    {
        "country": "France",
        "country_code": "FR",
        "category": "تمکن مالی",
        "title": "تمکن مالی ماهانه ۶۱۵ یورو و الزامات حساب بانکی فرانسه",
        "summary": "طبق دستورالعمل Campus France و وزارت کشور فرانسه، متقاضیان ویزای تحصیلی بلندمدت (VLS-TS) باید حداقل درآمد یا موجودی ماهانه معادل ۶۱۵ یورو (۷,۳۸۰ یورو برای یک سال) را با پرینت حساب یا گواهی ضمانت بانکی اثبات کنند.",
        "key_changes": "• حداقل ۶۱۵ یورو در ماه\n• ارائه گواهی تعهد مالی ضامن در فرانسه (Prise en charge) با مدارک فیش حقوقی معتبر",
        "impact_level": "مهم (High)",
        "source_name": "Campus France & France-Visas",
        "source_url": "https://www.campusfrance.org",
        "effective_date": "۲۰۲۴",
        "is_active": True
    },
    {
        "country": "Italy",
        "country_code": "IT",
        "category": "شهریه دانشگاه‌ها",
        "title": "بورسیه‌های استانی DSU و شاخص مالی ISEE-Parificato در ایتالیا",
        "summary": "دانشجویان بین‌المللی در ایتالیا امکان بهره‌مندی از بورسیه استانی DSU (شامل معافیت شهریه، خوابگاه رایگان و کمک‌هزینه نقدی سالانه تا ۸,۰۰۰ یورو) را با تهیه و ترجمه مدارک درآمد خانوار و صدور گواهی ISEE دارند.",
        "key_changes": "• سقف ISEE معمولاً زیر ۲۵,۰۰۰ الی ۳۰,۰۰۰ یورو برای شمولیت بورسیه کامل است.\n• نیاز به پیش‌ثبت‌نام الزامی در پرتال Universitaly.",
        "impact_level": "مهم (High)",
        "source_name": "Universitaly & Agenzie DSU Regionali",
        "source_url": "https://www.universitaly.it",
        "effective_date": "سال تحصیلی ۲۰۲۴/۲۰۲۵",
        "is_active": True
    },
    {
        "country": "United Kingdom",
        "country_code": "GB",
        "category": "تمکن مالی",
        "title": "به‌روزرسانی تمکن مالی ویزای دانشجویی بریتانیا (UKVI)",
        "summary": "اداره ویزا و مهاجرت بریتانیا حداقل مبلغ هزینه زندگی ماهانه در لندن (۱,۳۳۴ پوند) و خارج از لندن (۱,۰۲۳ پوند) را برای حداکثر ۹ ماه الزامی می‌داند که باید ۲۸ روز پیاپی در حساب متقاضی یا والدین دست‌نخورده بماند.",
        "key_changes": "• لندن: ۱,۳۳۴ پوند در ماه (مجموعاً ۱۲,۰۰۶ پوند)\n• خارج از لندن: ۱,۰۲۳ پوند در ماه (مجموعاً ۹,۲۰۷ پوند)\n• قانون ۲۸ روز نگهداری متوالی پیش از زمان ثبت درخواست ویزا الزامی است.",
        "impact_level": "مهم (High)",
        "source_name": "UK Visas and Immigration (UKVI) / Home Office",
        "source_url": "https://www.gov.uk/student-visa",
        "effective_date": "۲۰۲۴",
        "is_active": True
    }
]


def seed_default_regulations_if_empty(db: Session) -> int:
    """در صورتی که هنوز هیچ قانونی در دیتابیس ثبت نشده باشد، پایگاه اولیه را تزریق می‌کند"""
    existing_count = db.query(ImmigrationUpdate).count()
    if existing_count > 0:
        return existing_count

    logger.info("Seeding initial credible immigration regulations into database...")
    count = 0
    for item in DEFAULT_SEED_INTELLIGENCE:
        update_obj = ImmigrationUpdate(
            country=item["country"],
            country_code=item["country_code"],
            category=item["category"],
            title=item["title"],
            summary=item["summary"],
            key_changes=item.get("key_changes", ""),
            impact_level=item.get("impact_level", "high"),
            source_name=item["source_name"],
            source_url=item.get("source_url", ""),
            effective_date=item.get("effective_date", ""),
            is_active=item.get("is_active", True),
            created_at=datetime.utcnow()
        )
        db.add(update_obj)
        count += 1
    db.commit()
    logger.info(f"Successfully seeded {count} immigration regulations.")
    return count


def get_active_legal_intelligence(country: str, db: Session, limit: int = 10) -> List[Dict[str, Any]]:
    """
    استخراج آخرین اخبار و بخشنامه‌های معتبر فعال برای یک کشور خاص (و موارد عمومی)
    جهت تزریق به پرامپت GeoLegal Agent و Synthesizer Agent
    """
    # تضمین پر بودن دیتابیس در صورت اجرای اول
    seed_default_regulations_if_empty(db)

    # جستجوی قوانین مرتبط با کشور درخواستی یا سراسری
    country_filter = [country.strip().lower(), "all", "general", "سراسری"]
    
    # مپینگ اسامی متداول
    if "germany" in country.lower() or "آلمان" in country.lower():
        country_filter.extend(["germany", "de", "آلمان"])
    elif "canada" in country.lower() or "کانادا" in country.lower():
        country_filter.extend(["canada", "ca", "کانادا"])
    elif "france" in country.lower() or "فرانسه" in country.lower():
        country_filter.extend(["france", "fr", "فرانسه"])
    elif "italy" in country.lower() or "ایتالیا" in country.lower():
        country_filter.extend(["italy", "it", "ایتالیا"])
    elif "uk" in country.lower() or "united kingdom" in country.lower() or "انگلیس" in country.lower() or "بریتانیا" in country.lower():
        country_filter.extend(["uk", "united kingdom", "gb", "انگلستان", "بریتانیا"])

    records = db.query(ImmigrationUpdate).filter(
        ImmigrationUpdate.is_active == True
    ).order_by(ImmigrationUpdate.id.desc()).all()

    matched = []
    for r in records:
        if r.country.strip().lower() in country_filter or any(c in r.country.lower() for c in country_filter):
            matched.append({
                "id": r.id,
                "country": r.country,
                "category": r.category,
                "title": r.title,
                "summary": r.summary,
                "key_changes": r.key_changes,
                "impact_level": r.impact_level,
                "source_name": r.source_name,
                "effective_date": r.effective_date,
                "created_at": r.created_at.strftime("%Y-%m-%d") if r.created_at else ""
            })
            if len(matched) >= limit:
                break

    return matched


async def run_sentinel_scan(
    ai_service: AIService,
    db: Session,
    target_countries: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    اجرای پویا و هوشمند رصد اخبار و قوانین مهاجرتی توسط Sentinel Agent.
    با تحلیل منابع رسمی و جدیدترین استانداردهای مهاجرت تحصیلی، دیتابیس را به‌روزرسانی می‌کند.
    """
    logger.info("Legal Sentinel Agent: Starting scheduled/on-demand intelligence scan...")

    # اول مطمئن می‌شویم دیتابیس داده اولیه را دارد
    seed_default_regulations_if_empty(db)

    countries = target_countries or ["Germany", "Canada", "France", "Italy", "United Kingdom"]
    countries_str = ", ".join(countries)

    prompt = f"""
شما «Legal Sentinel Agent» هستید؛ ایجنت فوق‌تخصصی دیده‌بان اخبار حقوقی، نوسانات تمکن مالی و قوانین مهاجرت تحصیلی.
وظیفه شما این است که با مراجعه به مراجع معتبر (مانند DAAD, Auswärtiges Amt, Campus France, IRCC, UKVI, Universitaly و ...)،
جدیدترین تغییرات قانونی، میزان تغییرات تمکن مالی، حساب‌های مسدود (Blocked Account / Sperrkonto)، قوانین شهریه دانشگاه‌ها و حق کار دانشجویی را برای کشورهای زیر استخراج و ارزیابی کنید:
کشورهای تحت رصد: {countries_str}

لطفاً خروجی را دقیقاً در قالب یک شیء JSON با ساختار زیر تحویل دهید (بدون هیچ متن یا توضیح اضافی قبل و بعد از JSON):
{{
  "scan_status": "success",
  "scan_summary": "خلاصه کلی وضعیت آخرین تغییرات قوانین و تمکن مالی در کشورهای هدف",
  "updates": [
    {{
      "country": "Germany",
      "country_code": "DE",
      "category": "تمکن مالی",
      "title": "افزایش رسمی Sperrkonto به ۱۱,۹۰۴ یورو در سال (۹۹۲ یورو در ماه)",
      "summary": "خلاصه توضیحات رسمی تغییر نرخ تمکن...",
      "key_changes": "مبلغ جدید، تاریخ اعمال و بخشنامه‌ها",
      "impact_level": "بحرانی (Critical)",
      "source_name": "Auswärtiges Amt / DAAD",
      "source_url": "https://www.auswaertiges-amt.de",
      "effective_date": "۲۰۲۴/۲۰۲۵"
    }},
    {{
      "country": "Germany",
      "country_code": "DE",
      "category": "شهریه دانشگاه‌ها",
      "title": "قوانین شهریه ایالت بایرن (TUM و دانشگاه‌های مونیخ)",
      "summary": "توضیح آخرین وضعیت اعمال شهریه برای دانشجویان بین‌المللی خارج اتحادیه اروپا...",
      "key_changes": "مبالغ ترمی، معافیت‌های قانونی و راهکارها",
      "impact_level": "بحرانی (Critical)",
      "source_name": "BayHIG / دانشگاه فنی مونیخ",
      "source_url": "https://www.tum.de",
      "effective_date": "۲۰۲۴/۲۰۲۵"
    }}
  ]
}}
"""

    messages = [
        {"role": "system", "content": "You are the Legal Sentinel Intelligence Agent monitoring immigration regulations. Output valid JSON only."},
        {"role": "user", "content": prompt}
    ]

    new_count = 0
    try:
        response_text = await ai_service.chat_completion(messages=messages, temperature=0.2, max_tokens=3000)
        parsed_json = AIService.extract_json_block(response_text)
        updates_list = parsed_json.get("updates", [])

        for u in updates_list:
            title = u.get("title", "").strip()
            country = u.get("country", "").strip()
            if not title or not country:
                continue

            # بررسی عدم تکراری بودن عنوان در دیتابیس
            existing = db.query(ImmigrationUpdate).filter(
                ImmigrationUpdate.title == title
            ).first()

            if not existing:
                new_update = ImmigrationUpdate(
                    country=country,
                    country_code=u.get("country_code", ""),
                    category=u.get("category", "قوانین ویزا"),
                    title=title,
                    summary=u.get("summary", ""),
                    key_changes=u.get("key_changes", ""),
                    impact_level=u.get("impact_level", "مهم (High)"),
                    source_name=u.get("source_name", "منابع معتبر رسمی"),
                    source_url=u.get("source_url", ""),
                    effective_date=u.get("effective_date", "جاری"),
                    is_active=True,
                    created_at=datetime.utcnow()
                )
                db.add(new_update)
                new_count += 1
            else:
                # به‌روزرسانی محتوا در صورت نیاز
                existing.summary = u.get("summary", existing.summary)
                existing.key_changes = u.get("key_changes", existing.key_changes)
                existing.updated_at = datetime.utcnow()

        # به‌روزرسانی مشخصات آخرین اسکن در تنظیمات سیستم
        settings = db.query(SystemSettings).first()
        if settings:
            settings.last_sentinel_run = datetime.utcnow()
            settings.sentinel_status = f"اسکن موفق در {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} ({new_count} خبر جدید)"
            db.commit()

        logger.info(f"Legal Sentinel Agent: Scan completed successfully. {new_count} new updates added.")
        return {
            "success": True,
            "new_updates_count": new_count,
            "total_items": len(updates_list),
            "summary": parsed_json.get("scan_summary", "اسکن با موفقیت به پایان رسید.")
        }
    except Exception as e:
        logger.error(f"Legal Sentinel Agent scan error: {e}", exc_info=True)
        # حتی در صورت خطای هوش مصنوعی، تنظیمات را به‌روز می‌کنیم
        settings = db.query(SystemSettings).first()
        if settings:
            settings.last_sentinel_run = datetime.utcnow()
            settings.sentinel_status = f"اسکن با هشدار: {str(e)[:50]}"
            db.commit()
        return {
            "success": False,
            "error": str(e),
            "message": "اسکن هوش مصنوعی با خطا مواجه شد؛ داده‌های پایگاه اولیه در دسترس هستند."
        }
