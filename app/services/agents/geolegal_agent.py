"""
GeoLegal & Immigration Intelligence Agent
تحلیل تخصصی قوانین شهریه، اقامت، ویزا، سفارت و تعهدنامه مالی برای هر شهر و کشور هدف
"""
from typing import Dict, Any, Optional, List
from app.services.ai_service import AIService

async def run_geolegal_agent(
    ai_service: AIService,
    data: Dict[str, Any],
    sentinel_intelligence: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    target_country = data.get("target_country", "Germany")
    target_city = data.get("target_city", "")
    target_region = data.get("target_region", "")
    citizenship = data.get("citizenship", "Iranian")
    residency = data.get("residency", "Iran")
    financial_status = data.get("financial_status", "حساب مسدود یا ساپورت خانواده")
    family_in_target = data.get("family_in_target", "خیر")
    secondary_citizenship = data.get("secondary_citizenship", "")
    family_details = data.get("family_details", "")
    special_circumstances = data.get("special_circumstances", "")
    applicant_wishes = data.get("applicant_wishes", "")

    # قالب‌بندی بخشنامه‌های رادار هوشمند قوانین (Sentinel Intelligence)
    sentinel_text = "هیچ بخشنامه بحرانی جدیدی گزارش نشده است."
    if sentinel_intelligence:
        bullet_points = []
        for s in sentinel_intelligence:
            cat = s.get("category", "قوانین")
            title = s.get("title", "")
            changes = s.get("key_changes", "")
            src = s.get("source_name", "")
            bullet_points.append(f"• [{cat}] {title}\n  نکات کلیدی: {changes} (مرجع: {src})")
        sentinel_text = "\n".join(bullet_points)

    prompt = f"""
شما یک مشاور ارشد حقوق مهاجرت تحصیلی و قوانین بین‌المللی دانشگاهی هستید.
وظیفه شما این است که برای مقصد زیر، دقیق‌ترین تحلیل حقوقی، مالی و ویزایی را با توجه به تمامی ریزجزییات، شرایط خاص متقاضی و آخرین بخشنامه‌های رسمی استخراج کنید:

اطلاعات متقاضی:
- کشور هدف: {target_country}
- شهر هدف: {target_city}
- ایالت یا استان: {target_region}
- تابعیت متقاضی: {citizenship}
- کشور محل اقامت فعلی: {residency}
- تابعیت دوم یا اقامت کشور ثالث (در صورت وجود): {secondary_citizenship if secondary_citizenship else 'ندارد'}
- وضعیت تمکن مالی / اسکان: {financial_status}
- حضور خانواده یا فامیل در شهر مقصد: {family_in_target}
- جزییات خانواده و بستگان در مقصد: {family_details if family_details else 'قید نشده'}
- شرایط خاص و جزییات غیرمعمول متقاضی: {special_circumstances if special_circumstances else 'مورد خاصی قید نشده'}
- خواسته‌ها و اولویت‌های متقاضی: {applicant_wishes if applicant_wishes else 'قید نشده'}

📡 آخرین بخشنامه‌ها و تغییرات رسمی ثبت‌شده توسط رادار هوشمند قوانین (Legal Sentinel Radar):
{sentinel_text}

نکته راهبردی: ارقام تمکن مالی، مبالغ حساب مسدود (مثلاً ۱۱,۹۰۴ یورو در آلمان)، ساعات مجاز کار و سیاست‌های شهریه (مانند BayHIG بایرن) را حتماً با این آخرین بخشنامه‌های رادار تطبیق دهید.

لطفاً دقیقاً یک شیء JSON با ساختار زیر تولید کنید (بدون متن اضافه قبل یا بعد از JSON):
{{
  "tuition_policy": {{
    "annual_fee_eur": "مبلغ شهریه دقیق یا ۰ یورو",
    "legal_basis": "مستند قانونی شهریه (مثلاً قانون آموزش عالی بایرن BayHIG یا قانون LHGebG بادن-وورتمبرگ یا معافیت‌ها)",
    "exemptions_available": "شرایط معافیت از شهریه (مثلاً معافیت ماده ۵ قانون، بورسیه یا خویشاوندان)"
  }},
  "financial_proof": {{
    "blocked_account_amount": "مبلغ تمکن مالی یا حساب مسدود به یورو (مطابق آخرین بخشنامه رادار)",
    "sponsorship_option": "امکان ارائه تعهدنامه رسمی مالی (مانند Verpflichtungserklärung طبق ماده ۶۸ قانون اقامت آلمان AufenthG)",
    "recommendation": "بهترین استراتژی اثبات مالی متقاضی با توجه به شرایطش"
  }},
  "visa_and_embassy_pathway": {{
    "primary_jurisdiction": "حوزه قضایی سفارت اصلی برای مصاحبه ویزا بر اساس اقامت فعلی متقاضی",
    "fast_track_options": "مسیرهای سریع‌تر احتمالی (مثلاً سفارت در مسقط با اقامت عمان، یا سایر حوزه‌های خلیج فارس و همسایه با توجه به تابعیت دوم/اقامت ثالث)",
    "estimated_waiting_and_processing": "تخمین زمان انتظار نوبت و زمان صدور ویزا",
    "military_or_exit_guidance": "راهنمای وثیقه خروج و نظام وظیفه (سامانه سجاد/سخا) در صورت مشمول بودن متقاضی ایرانی"
  }},
  "housing_and_registration": {{
    "registration_office": "نام اداره ثبت شهروندان و اقامت در شهر هدف (مانند Bürgeramt و Ausländerbehörde)",
    "student_dorms": "نهاد ارائه‌دهنده خوابگاه دانشجویی (مانند Studierendenwerk مربوط به آن شهر)",
    "housing_strategy": "راهکار عملی برای یافتن خانه و ثبت آدرس (Anmeldung)"
  }},
  "special_circumstances_analysis": {{
    "third_country_impact": "تاثیر تابعیت دوم، پاسپورت یا اقامت کشور ثالث متقاضی در کاهش زمان انتظار یا تسهیل پروسه ویزا",
    "family_leverage_strategy": "نحوه استفاده حداکثری از حضور بستگان در مقصد برای اسکان، ثبت آدرس و کاهش هزینه‌ها",
    "custom_recommendations": "پاسخ حقوقی و اجرایی به خواسته‌ها و شرایط خاص مطرح شده متقاضی"
  }},
  "sentinel_alerts_applied": [
    "فهرست تغییرات و بخشنامه‌های رادار قوانین که در این تحلیل لحاظ شده‌اند"
  ]
}}
"""

    messages = [
        {"role": "system", "content": "You are an expert immigration legal analyst. Output valid JSON only."},
        {"role": "user", "content": prompt}
    ]

    response_text = await ai_service.chat_completion(messages=messages, temperature=0.3, max_tokens=2500)
    return AIService.extract_json_block(response_text)
