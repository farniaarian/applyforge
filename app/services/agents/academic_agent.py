"""
Academic & University Matchmaking Agent
تطبیق هوشمند رشته و نمرات متقاضی با دانشگاه‌های برتر شهر هدف و برنامه‌ریزی دو مسیره (پلن A و B)
"""
from typing import Dict, Any
from app.services.ai_service import AIService

async def run_academic_agent(
    ai_service: AIService,
    data: Dict[str, Any],
    grading_eval: Dict[str, Any]
) -> Dict[str, Any]:
    target_field = data.get("target_field", "Computer Science")
    degree_sought = data.get("degree_sought", "Master of Science (M.Sc.)")
    target_city = data.get("target_city", "")
    target_country = data.get("target_country", "Germany")
    current_university = data.get("current_university", "")
    current_major = data.get("current_major", "")
    language_skills = data.get("language_skills", "انگلیسی B2/C1")
    applicant_wishes = data.get("applicant_wishes", "")
    special_circumstances = data.get("special_circumstances", "")

    prompt = f"""
شما یک مشاور ارشد پذیرش آکادمیک دانشگاه‌های بین‌المللی هستید.
بر اساس مشخصات تحصیلی زیر، دانشگاه‌ها و برنامه‌های متناسب در شهر «{target_city}» (کشور {target_country}) و حومه آن (فاصله حداکثر ۱ ساعت قطار) را تحلیل و استخراج کنید و حتماً خواسته‌ها و ترجیحات خاص متقاضی را در اولویت قرار دهید:

مشخصات متقاضی:
- رشته هدف: {target_field}
- مقطع هدف: {degree_sought}
- شهر و کشور هدف: {target_city}، {target_country}
- دانشگاه فعلی/مبدأ: {current_university} (رشته: {current_major})
- ارزیابی معدل در استاندارد رسمی {target_country} ({grading_eval.get('system_name', '')}): معادل {grading_eval.get('converted_grade')} (ارزیابی کیفی: {grading_eval.get('classification_fa', '')})
- نمره اصلی: {grading_eval.get('original_gpa')} از {grading_eval.get('scale_max')}
- مهارت‌های زبانی: {language_skills}
- خواسته‌ها، ترجیحات و اولویت‌های متقاضی: {applicant_wishes if applicant_wishes else 'قید نشده'}
- شرایط خاص یا محدودیت‌های متقاضی: {special_circumstances if special_circumstances else 'قید نشده'}

لطفاً دقیقاً یک شیء JSON با ساختار زیر بازگردانید (بدون هیچ متن اضافی):
{{
  "academic_summary": {{
    "admission_chance_rating": "درصد تخمینی شانس قبولی کلی (مثلاً ۸۵٪ یا شانس عالی)",
    "anabin_status": "وضعیت انطباق دانشگاه مبدأ در آنابین (H+ / معتبر)",
    "ects_and_prerequisites_check": "تحلیل انطباق دروس گذرانده‌شده با پیش‌نیازهای رشته در آلمان"
  }},
  "plan_a": {{
    "university_name": "نام دانشگاه اولویت اول (معمولاً دانشگاه علوم کاربردی FH با شهریه ۰ یا پذیرش سریع)",
    "program_name": "نام دقیق دوره تحصیلی ارشد",
    "portal_type": "نوع پورتال اپلای (مثلاً Primuss یا Uni-Assist یا پرتال مستقیم)",
    "intake_semester": "ترم ورودی (ترم تابستان Sommersemester یا زمستان)",
    "application_window": "بازه باز شدن تا ددلاین ثبت‌نام",
    "tuition_eur": "مبلغ شهریه ترمی یا سالانه به یورو",
    "pros_and_advantages": ["مزیت ۱", "مزیت ۲", "مزیت ۳"]
  }},
  "plan_b": {{
    "university_name": "نام دانشگاه اولویت دوم (معمولاً دانشگاه تحقیقاتی/جامع با رتبه ممتاز و ریسرچ‌محور)",
    "program_name": "نام دقیق دوره تحصیلی",
    "portal_type": "نوع پورتال اپلای",
    "intake_semester": "ترم ورودی (معمولاً ترم زمستان Wintersemester)",
    "application_window": "بازه ثبت‌نام و ددلاین",
    "tuition_eur": "مبلغ شهریه ترمی یا سالانه",
    "pros_and_advantages": ["مزیت ۱", "مزیت ۲"]
  }},
  "nearby_alternatives": [
    {{
      "city": "شهر مجاور با فاصله کمتر از ۱ ساعت",
      "university": "نام دانشگاه جایگزین",
      "program": "رشته پیشنهادی"
    }}
  ]
}}
"""

    messages = [
        {"role": "system", "content": "You are a university admissions strategist. Output valid JSON only."},
        {"role": "user", "content": prompt}
    ]

    response_text = await ai_service.chat_completion(messages=messages, temperature=0.3, max_tokens=2500)
    return AIService.extract_json_block(response_text)
