"""
Master Dossier & Document Synthesizer Agent
تولید پکیج کامل اسناد اپلای: رزومه Markdown، سورس کامپایل‌پذیر LaTeX ModernCV،
انگیزه‌نامه تخصصی (SOP)، گزارش راهبردی و داشبورد تعاملی HTML اختصاصی هر متقاضی.
"""
import json
from pathlib import Path
from typing import Dict, Any
from app.services.ai_service import AIService

def escape_latex(text: str) -> str:
    """ایمن‌سازی کاراکترهای ویژه لاتک برای جلوگیری از خطای کامپایل"""
    if not text:
        return ""
    replacements = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text

async def run_synthesizer_agent(
    ai_service: AIService,
    data: Dict[str, Any],
    grading_eval: Dict[str, Any],
    geolegal_res: Dict[str, Any],
    academic_res: Dict[str, Any],
    profile_res: Dict[str, Any],
    output_dir: Path
) -> Dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)

    full_name = data.get("full_name", "Applicant")
    email = data.get("email", "")
    phone = data.get("phone", "")
    github_user = data.get("github_username", "")
    target_field = data.get("target_field", "")
    target_city = data.get("target_city", "")
    target_country = data.get("target_country", "")
    degree_sought = data.get("degree_sought", "")

    plan_a = academic_res.get("plan_a", {})
    plan_b = academic_res.get("plan_b", {})
    winning_cards = profile_res.get("winning_cards", [])

    special_circs = data.get("special_circumstances", "")
    app_wishes = data.get("applicant_wishes", "")
    sec_cit = data.get("secondary_citizenship", "")
    fam_det = data.get("family_details", "")

    # ۱. ذخیره Master Profile JSON
    master_profile_data = {
        "applicant": {
            "name": full_name,
            "email": email,
            "phone": phone,
            "github_username": github_user,
            "target_field": target_field,
            "degree_sought": degree_sought,
            "target_destination": f"{target_city}, {target_country}",
            "secondary_citizenship": sec_cit,
            "family_details": fam_det,
            "special_circumstances": special_circs,
            "applicant_wishes": app_wishes
        },
        "academic_evaluation": grading_eval,
        "geolegal_intelligence": geolegal_res,
        "academic_intelligence": academic_res,
        "profile_intelligence": profile_res
    }

    master_profile_path = output_dir / "master_profile.json"
    with open(master_profile_path, "w", encoding="utf-8") as f:
        json.dump(master_profile_data, f, ensure_ascii=False, indent=2)

    # ۲. تولید گزارش راهبردی (Analysis Report MD)
    analysis_prompt = f"""
شما تحلیل‌گر ارشد پرونده‌های مهاجرت تحصیلی و پذیرش بین‌المللی هستید.
بر اساس اطلاعات پردازش‌شده زیر، یک سند جامع، فوق‌العاده شیک و خواندنی با فرمت Markdown به زبان فارسی تحت عنوان «گزارش راهبردی و تحلیل پرونده اپلای» تولید کنید:

متقاضی: {full_name}
رشته هدف: {target_field} ({degree_sought})
شهر مقصد: {target_city}، {target_country}
معادل سیستم نمره‌دهی {target_country} ({grading_eval.get('system_name')}): {grading_eval.get('converted_grade')} ({grading_eval.get('classification_fa')})
پلن اصلی (Plan A): {plan_a.get('university_name')} - دوره {plan_a.get('program_name')} (شهریه: {plan_a.get('tuition_eur')})
پلن پشتیبان (Plan B): {plan_b.get('university_name')} - دوره {plan_b.get('program_name')}
قوانین شهریه و حقوقی: {json.dumps(geolegal_res.get('tuition_policy', {}), ensure_ascii=False)}
قوانین ویزا و سفارت: {json.dumps(geolegal_res.get('visa_and_embassy_pathway', {}), ensure_ascii=False)}
برگ‌های برنده استخراج‌شده: {json.dumps(winning_cards, ensure_ascii=False)}

شرایط خاص، جزییات غیرمعمول و خواسته‌های متقاضی:
- تابعیت دوم یا اقامت کشور ثالث: {sec_cit if sec_cit else 'ندارد'}
- بستگان و اعضای خانواده در مقصد: {fam_det if fam_det else 'قید نشده'}
- شرایط خاص، معافیت‌ها یا تجارب غیرمعمول: {special_circs if special_circs else 'قید نشده'}
- خواسته‌ها و اولویت‌های متقاضی: {app_wishes if app_wishes else 'قید نشده'}
- تحلیل اختصاصی شرایط خاص توسط ایجنت حقوقی: {json.dumps(geolegal_res.get('special_circumstances_analysis', {}), ensure_ascii=False)}
- آخرین هشدارهای رادار حقوقی (Sentinel Alerts): {json.dumps(geolegal_res.get('sentinel_alerts_applied', []), ensure_ascii=False)}

ساختار سند باید شامل موارد زیر باشد:
1. ارزیابی جامع شانس پذیرش بر مبنای نمره معادل استاندارد {target_country} و سوابق متقاضی.
2. تحلیل استراتژی دو مسیره (پلن A فوق‌سریع و پلن B ممتاز).
3. برگ‌های برنده تثبیت‌شده متقاضی و چرایی متمایز بودن او.
4. تحلیل نقشه حقوقی ویزا، سفارت، تمکن/تعهد مالی و اسکان در شهر {target_city} ({target_country}) با استناد به آخرین هشدارهای رادار قوانین.
5. استراتژی راهبردی اختصاصی برای شرایط خاص، خواسته‌ها، اقامت کشور ثالث یا حضور خانواده در مقصد.
6. گام‌های طلایی پیش رو تا روز دریافت ویزا.
فقط متن فرمت‌بندی‌شده Markdown بدون تگ‌های اضافی بنویسید.
"""
    analysis_md = await ai_service.chat_completion(
        messages=[{"role": "user", "content": analysis_prompt}],
        temperature=0.35,
        max_tokens=3000
    )
    analysis_path = output_dir / "analysis_report.md"
    with open(analysis_path, "w", encoding="utf-8") as f:
        f.write(analysis_md)

    # ۳. تولید رزومه سفارشی (Customized CV Markdown)
    cv_md_prompt = f"""
یک رزومه انگلیسی استاندارد، فوق‌العاده شیک و ساختاریافته (Academic & Professional CV) در فرمت Markdown برای متقاضی زیر تولید کنید.
رزومه باید دقیقاً برای ارائه به دپارتمان‌های {target_field} در دانشگاه‌های شهر {target_city} ({target_country}) آماده و بهینه‌سازی شده باشد:

نام: {full_name}
ایمیل: {email} | گیت‌هاب: {github_user}
رشته هدف: {target_field}
تیتر حرفه‌ای: {profile_res.get('professional_headline')}
سوابق شغلی: {json.dumps(profile_res.get('synthesized_work_experience', []), ensure_ascii=False)}
پروژه‌های شاخص: {json.dumps(profile_res.get('curated_projects', []), ensure_ascii=False)}
مهارت‌ها: {json.dumps(profile_res.get('refined_skills', {}), ensure_ascii=False)}
معادل سیستم نمره‌دهی {target_country}: {grading_eval.get('converted_grade')} ({grading_eval.get('system_name')})

بخش‌های استاندارد شامل: Personal Information, Academic Background, Selected Technical/Research Projects, Professional Experience, Technical Skills, Language Proficiency.
"""
    cv_md = await ai_service.chat_completion(
        messages=[{"role": "user", "content": cv_md_prompt}],
        temperature=0.3,
        max_tokens=3000
    )
    cv_md_path = output_dir / "cv_customized.md"
    with open(cv_md_path, "w", encoding="utf-8") as f:
        f.write(cv_md)

    # ۴. تولید سورس لاتک تمیز و کامپایل‌پذیر ModernCV
    tex_prompt = f"""
شما متخصص لاتک (LaTeX) هستید. یک سورس کامل و بدون نقص moderncv (style classic یا banking) به زبان انگلیسی برای این متقاضی تولید کنید.
سورس باید کاملاً معتبر و آماده کامپایل بدون خطا باشد (تمام کاراکترهای خاص مانند _ و & و % به درستی اسکیپ شوند):

نام: {full_name}
ایمیل: {email}
گیت‌هاب: {github_user}
رشته: {target_field}
پروژه‌ها و سوابق: {json.dumps(profile_res.get('curated_projects', [])[:3], ensure_ascii=False)}
سوابق کاری: {json.dumps(profile_res.get('synthesized_work_experience', [])[:2], ensure_ascii=False)}
مهارت‌ها: {json.dumps(profile_res.get('refined_skills', {}), ensure_ascii=False)}

خروجی باید با \\documentclass[11pt,a4paper,sans]{{moderncv}} شروع شود و به \\end{{document}} ختم شود.
هیچ توضیح اضافه‌ای ننویسید، فقط کدهای LaTeX معتبر.
"""
    tex_code = await ai_service.chat_completion(
        messages=[{"role": "user", "content": tex_prompt}],
        temperature=0.2,
        max_tokens=3500
    )
    # پاکسازی احیاناً مارک‌داون کد بلاک
    if "```latex" in tex_code:
        tex_code = tex_code.split("```latex")[1].split("```")[0].strip()
    elif "```" in tex_code:
        tex_code = tex_code.split("```")[1].split("```")[0].strip()

    cv_tex_path = output_dir / "cv_customized.tex"
    with open(cv_tex_path, "w", encoding="utf-8") as f:
        f.write(tex_code)

    # ۵. تولید انگیزه‌نامه هدفمند (Motivation Letter / SOP)
    sop_prompt = f"""
یک انگیزه‌نامه (Motivation Letter / Statement of Purpose) فوق‌العاده قوی، حرفه‌ای و متقاعدکننده به زبان انگلیسی برای ارائه به دانشگاه {plan_a.get('university_name', target_city)} برای دوره {plan_a.get('program_name', target_field)} بنویسید.
متقاضی: {full_name}
نقاط تمایز و پروژه‌های شاخص متقاضی: {json.dumps(winning_cards, ensure_ascii=False)}
سوابق شغلی و تحصیلی: {json.dumps(profile_res.get('curated_projects', [])[:2], ensure_ascii=False)}
شهر و دانشگاه مقصد: {target_city} - {plan_a.get('university_name')}

خواسته‌ها و شرایط اختصاصی متقاضی:
- خواسته‌ها و اهداف آکادمیک متقاضی: {app_wishes if app_wishes else 'قید نشده'}
- شرایط خاص یا زمینه بین‌المللی: {special_circs if special_circs else 'قید نشده'}
- پیوند با منطقه/بستگان در مقصد: {fam_det if fam_det else 'قید نشده'}

ویژگی‌های الزامی انگیزه‌نامه:
- پاراگراف افتتاحیه جذاب و مشخص کردن دقیق نام برنامه و دانشگاه.
- شرح پروژه‌های فنی/تحقیقاتی شاخص و نتایج ملموس آنها.
- پیوند دادن تخصص متقاضی به سرفصل‌های دانشگاه، آزمایشگاه‌ها و اکوسیستم صنعتی شهر {target_city} ({target_country}).
- انطباق دقیق انگیزه‌نامه با خواسته‌ها و اهدافی که متقاضی تصریح کرده است.
- در صورت وجود بستگان یا پیوند با شهر مقصد، تبیین طبیعی این ارتباط به عنوان یک کشش منطقی و تعهد به ماندگاری در این محیط دانشگاهی بدون ایجاد شبهه مهاجرتی.
- چرایی انتخاب این شهر و این دانشگاه خاص.
- خاتمه قاطع و حرفه‌ای.
تنها متن کامل انگیزه‌نامه به انگلیسی را بازگردانید.
"""
    sop_text = await ai_service.chat_completion(
        messages=[{"role": "user", "content": sop_prompt}],
        temperature=0.35,
        max_tokens=3000
    )
    sop_path = output_dir / "motivation_letter.md"
    with open(sop_path, "w", encoding="utf-8") as f:
        f.write(sop_text)

    # ۶. تولید چک‌لیست و تقویم اجرایی
    checklist_prompt = f"""
یک چک‌لیست گام‌به‌گام و تقویم اجرایی دوزبانه (فارسی-انگلیسی) با جدول‌های مارک‌داون برای اپلای دانشگاه‌های {target_city} ({plan_a.get('university_name')} و {plan_b.get('university_name')}) تولید کنید.
حتماً شرایط خاص متقاضی (از جمله: تابعیت/اقامت کشور ثالث: {sec_cit if sec_cit else 'ندارد'}، حضور خانواده در مقصد: {fam_det if fam_det else 'ندارد'}، و خواسته‌ها: {app_wishes if app_wishes else 'عادی'}) را در چک‌لیست مدارک و تقویم سفارت مد نظر قرار دهید.
شامل:
- چک‌لیست مدارک مورد نیاز (مدارک ترجمه، انگیزه‌نامه، زبان، مدارک اثبات مالی یا تعهد بستگان Verpflichtungserklärung در صورت وجود، فرم‌های پورتال {plan_a.get('portal_type')}).
- تقویم زمانی دقیق فازبندی‌شده از ددلاین‌ها، باز شدن پورتال، نوبت سفارت (با توجه به امکان اقدام از سفارت‌های سریع‌تر یا حوزه اقامت ثالث)، تا صدور ویزا و ثبت‌نام در {target_city}.
"""
    checklist_text = await ai_service.chat_completion(
        messages=[{"role": "user", "content": checklist_prompt}],
        temperature=0.3,
        max_tokens=2500
    )
    checklist_path = output_dir / "checklist_and_timeline.md"
    with open(checklist_path, "w", encoding="utf-8") as f:
        f.write(checklist_text)

    # ۷. تولید داشبورد تعاملی مستقل HTML برای متقاضی (Applicant Interactive Dashboard)
    html_dashboard = generate_applicant_html_dashboard(
        full_name=full_name,
        target_city=target_city,
        target_country=target_country,
        target_field=target_field,
        degree_sought=degree_sought,
        grading_eval=grading_eval,
        geolegal_res=geolegal_res,
        academic_res=academic_res,
        profile_res=profile_res,
        analysis_md=analysis_md,
        sop_text=sop_text,
        cv_md=cv_md
    )
    dashboard_path = output_dir / "dashboard.html"
    with open(dashboard_path, "w", encoding="utf-8") as f:
        f.write(html_dashboard)

    return {
        "master_profile": str(master_profile_path),
        "analysis_report": str(analysis_path),
        "cv_markdown": str(cv_md_path),
        "cv_latex": str(cv_tex_path),
        "motivation_letter": str(sop_path),
        "checklist_timeline": str(checklist_path),
        "dashboard_html": str(dashboard_path)
    }

def generate_applicant_html_dashboard(
    full_name: str,
    target_city: str,
    target_country: str,
    target_field: str,
    degree_sought: str,
    grading_eval: Dict[str, Any],
    geolegal_res: Dict[str, Any],
    academic_res: Dict[str, Any],
    profile_res: Dict[str, Any],
    analysis_md: str,
    sop_text: str,
    cv_md: str
) -> str:
    """ساخت یک داشبورد مستقل HTML و دارک‌مود با استایل، تب‌ها و محتوای سفارشی"""
    plan_a = academic_res.get("plan_a", {})
    plan_b = academic_res.get("plan_b", {})
    tuition = geolegal_res.get("tuition_policy", {})
    visa = geolegal_res.get("visa_and_embassy_pathway", {})
    financial = geolegal_res.get("financial_proof", {})
    winning_cards = profile_res.get("winning_cards", [])
    sentinel_alerts = geolegal_res.get("sentinel_alerts_applied", [])

    sentinel_html = ""
    if sentinel_alerts:
        items = "".join([f"<li class='text-xs text-sky-200'>• {a}</li>" for a in sentinel_alerts])
        sentinel_html = f"""
        <div class="bg-gradient-to-r from-sky-950/80 to-slate-900 p-5 rounded-2xl border border-sky-500/30 mb-6">
            <h4 class="text-sm font-bold text-sky-400 mb-2 flex items-center gap-2">
                <span>📡</span> آخرین هشدارهای رادار هوشمند قوانین (Legal Sentinel Alerts)
            </h4>
            <ul class="space-y-1.5 list-none">
                {items}
            </ul>
        </div>
        """

    cards_html = ""
    for card in winning_cards:
        cards_html += f"""
        <div class="card p-4 bg-slate-800/80 rounded-xl border border-slate-700">
            <h4 class="text-sky-400 font-bold mb-1">⭐ {card.get('title', '')}</h4>
            <p class="text-slate-300 text-sm leading-relaxed">{card.get('impact', '')}</p>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>پرونده هوشمند اپلای | {full_name} - {target_city}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;600;700;800;900&display=swap" rel="stylesheet">
    <style>
        body {{ font-family: 'Vazirmatn', sans-serif; background-color: #0b1120; color: #f1f5f9; }}
        .tab-btn.active {{ background-color: #0284c7; color: #ffffff; border-color: #38bdf8; }}
        pre, code {{ font-family: monospace; direction: ltr; text-align: left; }}
    </style>
</head>
<body class="min-h-screen flex flex-col">
    <header class="bg-slate-900 border-b border-slate-800 px-6 py-4 flex flex-wrap items-center justify-between gap-4">
        <div>
            <div class="flex items-center gap-2">
                <span class="px-2 py-0.5 text-xs font-bold bg-sky-500/20 text-sky-400 rounded border border-sky-500/30">پرونده هوشمند اپلای</span>
                <span class="text-xs text-slate-400">ApplyForge Suite</span>
            </div>
            <h1 class="text-xl md:text-2xl font-black text-white mt-1">{full_name} — {target_field}</h1>
            <p class="text-xs text-slate-400">مقصد هدف: {target_city}، {target_country} | مقطع: {degree_sought}</p>
        </div>
        <div class="flex items-center gap-3">
            <div class="bg-slate-800/90 px-4 py-2 rounded-xl border border-slate-700 text-center">
                <span class="text-xs text-slate-400 block">{grading_eval.get('system_name', 'معادل استاندارد مقصد')}</span>
                <span class="text-lg font-black text-emerald-400">{grading_eval.get('converted_grade', '-')}</span>
                <span class="text-[10px] text-slate-400 block">({grading_eval.get('classification_fa', '')})</span>
            </div>
            <div class="bg-slate-800/90 px-4 py-2 rounded-xl border border-slate-700 text-center">
                <span class="text-xs text-slate-400 block">شهریه برآوردشده</span>
                <span class="text-lg font-black text-sky-400">{tuition.get('annual_fee_eur', 'طبق قوانین مقصد')}</span>
                <span class="text-[10px] text-slate-400 block">{target_city}، {target_country}</span>
            </div>
        </div>
    </header>

    <div class="bg-slate-900/60 border-b border-slate-800 px-6 py-2 flex gap-2 overflow-x-auto">
        <button onclick="switchTab('overview')" id="btn-overview" class="tab-btn active px-4 py-2 rounded-lg text-sm font-semibold border border-transparent transition">🧭 نمای کلی و استراتژی</button>
        <button onclick="switchTab('universities')" id="btn-universities" class="tab-btn px-4 py-2 rounded-lg text-sm font-semibold border border-transparent transition">🎓 دانشگاه‌ها (پلن A و B)</button>
        <button onclick="switchTab('legal')" id="btn-legal" class="tab-btn px-4 py-2 rounded-lg text-sm font-semibold border border-transparent transition">🏛️ قوانین ویزا و سفارت</button>
        <button onclick="switchTab('sop')" id="btn-sop" class="tab-btn px-4 py-2 rounded-lg text-sm font-semibold border border-transparent transition">✍️ انگیزه‌نامه (SOP)</button>
        <button onclick="switchTab('cv')" id="btn-cv" class="tab-btn px-4 py-2 rounded-lg text-sm font-semibold border border-transparent transition">📄 سورس رزومه CV</button>
    </div>

    <main class="flex-1 p-6 max-w-7xl mx-auto w-full">
        <!-- Tab 1: Overview -->
        <div id="tab-overview" class="space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800 md:col-span-2">
                    <h3 class="text-lg font-bold text-white mb-4 flex items-center gap-2">
                        <span class="text-sky-400">💡</span> برگ‌های برنده تثبیت‌شده در پرونده
                    </h3>
                    <div class="grid grid-cols-1 gap-4">
                        {cards_html}
                    </div>
                </div>
                <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                    <h3 class="text-lg font-bold text-white mb-4">📊 خلاصه ارزیابی قبولی</h3>
                    <div class="space-y-3 text-sm text-slate-300">
                        <div class="flex justify-between py-2 border-b border-slate-800">
                            <span class="text-slate-400">نمره اولیه متقاضی:</span>
                            <span class="font-bold">{grading_eval.get('original_gpa')} از {grading_eval.get('scale_max')}</span>
                        </div>
                        <div class="flex justify-between py-2 border-b border-slate-800">
                            <span class="text-slate-400">معادل استاندارد {target_country}:</span>
                            <span class="font-bold text-emerald-400">{grading_eval.get('converted_grade')}</span>
                        </div>
                        <div class="flex justify-between py-2 border-b border-slate-800">
                            <span class="text-slate-400">سطح رقابت‌پذیری:</span>
                            <span class="font-bold text-sky-400">{grading_eval.get('competitiveness')}</span>
                        </div>
                        <div class="flex justify-between py-2 border-b border-slate-800">
                            <span class="text-slate-400">سیستم تطبیق:</span>
                            <span class="font-bold text-slate-300">{grading_eval.get('system_code')}</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                <h3 class="text-lg font-bold text-white mb-4">📑 متن گزارش راهبردی هوش مصنوعی</h3>
                <div class="prose prose-invert max-w-none text-slate-300 leading-relaxed text-sm whitespace-pre-wrap">{analysis_md}</div>
            </div>
        </div>

        <!-- Tab 2: Universities -->
        <div id="tab-universities" class="hidden space-y-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="bg-slate-900 p-6 rounded-2xl border-2 border-sky-500/50 relative overflow-hidden">
                    <div class="absolute top-3 left-3 bg-sky-500 text-slate-950 font-black text-xs px-3 py-1 rounded-full">پلن اصلی A (فوق‌سریع)</div>
                    <h3 class="text-xl font-bold text-white mt-4">{plan_a.get('university_name', 'دانشگاه اولویت اول')}</h3>
                    <p class="text-sm text-sky-400 mb-4">{plan_a.get('program_name', target_field)}</p>
                    <div class="space-y-2 text-sm text-slate-300">
                        <p><span class="text-slate-400">پورتال اپلای:</span> <span class="font-bold">{plan_a.get('portal_type', '-')}</span></p>
                        <p><span class="text-slate-400">ترم ورودی:</span> <span class="font-bold">{plan_a.get('intake_semester', '-')}</span></p>
                        <p><span class="text-slate-400">ددلاین ثبت‌نام:</span> <span class="font-bold text-amber-400">{plan_a.get('application_window', '-')}</span></p>
                        <p><span class="text-slate-400">شهریه:</span> <span class="font-bold text-emerald-400">{plan_a.get('tuition_eur', '-')}</span></p>
                    </div>
                </div>

                <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800 relative">
                    <div class="absolute top-3 left-3 bg-indigo-500 text-white font-bold text-xs px-3 py-1 rounded-full">پلن B (ریسرچ و ممتاز)</div>
                    <h3 class="text-xl font-bold text-white mt-4">{plan_b.get('university_name', 'دانشگاه اولویت دوم')}</h3>
                    <p class="text-sm text-indigo-400 mb-4">{plan_b.get('program_name', target_field)}</p>
                    <div class="space-y-2 text-sm text-slate-300">
                        <p><span class="text-slate-400">پورتال اپلای:</span> <span class="font-bold">{plan_b.get('portal_type', '-')}</span></p>
                        <p><span class="text-slate-400">ترم ورودی:</span> <span class="font-bold">{plan_b.get('intake_semester', '-')}</span></p>
                        <p><span class="text-slate-400">ددلاین ثبت‌نام:</span> <span class="font-bold text-amber-400">{plan_b.get('application_window', '-')}</span></p>
                        <p><span class="text-slate-400">شهریه:</span> <span class="font-bold">{plan_b.get('tuition_eur', '-')}</span></p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Tab 3: Legal & Visa -->
        <div id="tab-legal" class="hidden space-y-6">
            {sentinel_html}
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                    <h3 class="text-lg font-bold text-white mb-3">📜 مقررات شهریه و مبانی قانونی</h3>
                    <p class="text-sm text-slate-300 leading-relaxed mb-3">{tuition.get('legal_basis', '')}</p>
                    <div class="bg-slate-800/60 p-4 rounded-xl text-xs text-sky-300 border border-slate-700">
                        {tuition.get('exemptions_available', '')}
                    </div>
                </div>

                <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                    <h3 class="text-lg font-bold text-white mb-3">💰 اثبات تمکن مالی و حساب مسدود</h3>
                    <p class="text-sm text-slate-300 mb-2"><strong class="text-emerald-400">مبلغ حساب مسدود:</strong> {financial.get('blocked_account_amount', '۱۱,۹۰۴ یورو')}</p>
                    <p class="text-sm text-slate-300 leading-relaxed"><strong class="text-sky-400">گزینه تعهد مالی:</strong> {financial.get('sponsorship_option', '')}</p>
                </div>
            </div>

            <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                <h3 class="text-lg font-bold text-white mb-3">🛂 مسیر سفارت و نوبت ویزا</h3>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-slate-300">
                    <p><span class="text-slate-400">حوزه قضایی اصلی:</span> {visa.get('primary_jurisdiction', '-')}</p>
                    <p><span class="text-slate-400">مسیرهای سریع‌تر:</span> {visa.get('fast_track_options', '-')}</p>
                    <p><span class="text-slate-400">تخمین نوبت و صدور:</span> {visa.get('estimated_waiting_and_processing', '-')}</p>
                    <p><span class="text-slate-400">راهنمای وثیقه/سربازی:</span> {visa.get('military_or_exit_guidance', '-')}</p>
                </div>
            </div>
        </div>

        <!-- Tab 4: SOP -->
        <div id="tab-sop" class="hidden space-y-6">
            <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-lg font-bold text-white">✍️ انگیزه‌نامه تخصصی (Statement of Purpose / Motivation Letter)</h3>
                    <span class="text-xs text-slate-400">Language: English</span>
                </div>
                <div class="bg-slate-950 p-6 rounded-xl border border-slate-800 text-slate-200 text-sm leading-relaxed whitespace-pre-wrap font-sans" dir="ltr">{sop_text}</div>
            </div>
        </div>

        <!-- Tab 5: CV -->
        <div id="tab-cv" class="hidden space-y-6">
            <div class="bg-slate-900 p-6 rounded-2xl border border-slate-800">
                <div class="flex justify-between items-center mb-4">
                    <h3 class="text-lg font-bold text-white">📄 سورس مارک‌داون رزومه (Markdown CV)</h3>
                    <span class="text-xs text-slate-400">ATS-Friendly</span>
                </div>
                <pre class="bg-slate-950 p-6 rounded-xl border border-slate-800 text-emerald-400 text-xs overflow-x-auto">{cv_md}</pre>
            </div>
        </div>
    </main>

    <footer class="bg-slate-900 border-t border-slate-800 py-4 text-center text-xs text-slate-500">
        تولید شده توسط ApplyForge SaaS — پلتفرم هوشمند تحلیل و پرونده‌سازی اپلای دانشگاهی
    </footer>

    <script>
        function switchTab(tabId) {{
            const tabs = ['overview', 'universities', 'legal', 'sop', 'cv'];
            tabs.forEach(t => {{
                const el = document.getElementById('tab-' + t);
                const btn = document.getElementById('btn-' + t);
                if (t === tabId) {{
                    el.classList.remove('hidden');
                    btn.classList.add('active');
                }} else {{
                    el.classList.add('hidden');
                    btn.classList.remove('active');
                }}
            }});
        }}
    </script>
</body>
</html>"""
