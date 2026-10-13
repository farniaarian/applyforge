"""
Profile & Evidence Inspector Agent
تحلیل عمیق سوابق کاری، داده‌های لینکدین و بازرسی فنی مخازن گیت‌هاب جهت استخراج برگ‌های برنده
"""
import json
from typing import Dict, Any, Optional
from app.services.ai_service import AIService

async def run_profile_agent(
    ai_service: AIService,
    data: Dict[str, Any],
    github_data: Optional[Dict[str, Any]]
) -> Dict[str, Any]:
    full_name = data.get("full_name", "")
    target_field = data.get("target_field", "")
    work_experience = data.get("work_experience", "")
    linkedin_text = data.get("linkedin_text", "")
    key_projects = data.get("key_projects", "")
    technical_skills = data.get("technical_skills", "")
    special_circumstances = data.get("special_circumstances", "")
    applicant_wishes = data.get("applicant_wishes", "")

    github_context = "اطلاعات گیت‌هاب متصل نشده است."
    if github_data and github_data.get("available"):
        github_context = json.dumps({
            "username": github_data.get("username"),
            "languages": github_data.get("top_languages"),
            "stars": github_data.get("total_stars"),
            "repos": github_data.get("featured_repos")
        }, ensure_ascii=False)

    prompt = f"""
شما یک تحلیل‌گر ارشد استعداد و ارزیاب رزومه‌های تخصصی بین‌المللی هستید.
وظیفه شما ارزیابی داده‌های خام متقاضی زیر و استخراج «برگ‌های برنده قطعی» و مهارت‌های برجسته برای کمیته‌های پذیرش یا استخدام است:

اطلاعات متقاضی:
- نام: {full_name}
- رشته هدف: {target_field}
- سوابق شغلی و فعالیت‌ها:
{work_experience}

- اطلاعات و خلاصه پروفایل LinkedIn:
{linkedin_text}

- پروژه‌های کلیدی و تحقیقاتی:
{key_projects}

- مهارت‌های فنی و ابزارها:
{technical_skills}

- شرایط خاص، تجارب غیرمعمول یا پس‌زمینه بین‌المللی:
{special_circumstances if special_circumstances else 'قید نشده'}

- تحلیل داده‌های GitHub (مخازن و زبان‌ها):
{github_context}

لطفاً یک شیء JSON با ساختار زیر تولید کنید (دقیقاً بدون هیچ متن اضافی):
{{
  "professional_headline": "یک تیتر حرفه‌ای انگلیسی برای بالای رزومه متقاضی",
  "executive_summary_fa": "خلاصه مدیریتی ۲ پاراگرافی از مهارت‌ها و اهداف به فارسی",
  "winning_cards": [
    {{
      "title": "عنوان برگ برنده (مثلاً پروژه شاخص، تخصص سیستم یا مزیت رقابتی)",
      "impact": "توضیح اثرگذاری و چرایی نقطه تمایز بودن این مورد در کمیته پذیرش"
    }}
  ],
  "curated_projects": [
    {{
      "name": "نام پروژه شاخص",
      "category": "دسته‌بندی (مثلاً Machine Learning / Systems / Engineering)",
      "tech_stack": ["فناوری ۱", "فناوری ۲"],
      "description": "شرح دستاورد فنی با افعال اکشن و مدل‌های ریاضی/مهندسی به کار رفته"
    }}
  ],
  "synthesized_work_experience": [
    {{
      "role": "عنوان سمت شغلی",
      "company": "نام شرکت یا سازمان",
      "period": "بازه زمانی",
      "key_achievements": ["دستاورد ۱ با آمار و عدد", "دستاورد ۲"]
    }}
  ],
  "refined_skills": {{
    "core_technical": ["مهارت کلیدی ۱", "مهارت ۲"],
    "tools_and_frameworks": ["ابزار ۱", "ابزار ۲"],
    "methodologies_and_soft_skills": ["متدولوژی ۱", "مهارت ۲"]
  }}
}}
"""

    messages = [
        {"role": "system", "content": "You are an elite technical career profiler. Output valid JSON only."},
        {"role": "user", "content": prompt}
    ]

    response_text = await ai_service.chat_completion(messages=messages, temperature=0.35, max_tokens=3000)
    return AIService.extract_json_block(response_text)
