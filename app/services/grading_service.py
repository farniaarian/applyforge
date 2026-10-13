"""
Universal Destination Grading Engine
موتور تبدیل و انطباق نمرات متقاضی متناسب با استاندارد رسمی کشور مقصد
(آلمان/اتریش، آمریکا/کانادا، بریتانیا، ایتالیا، فرانسه، هلند، استرالیا و سایر کشورها)
"""
from typing import Dict, Any

def calculate_destination_gpa(
    target_country: str,
    gpa: float,
    scale_max: float = 20.0,
    scale_min_pass: float = 10.0
) -> Dict[str, Any]:
    """
    تبدیل نمره متقاضی بر اساس کشور مقصد
    """
    country_lower = (target_country or "").strip().lower()

    # درصد عملکرد متقاضی نسبت به بازه قبولی تا حداکثر:
    # 0.0 = حداقل قبولی، 1.0 = بیشترین نمره ممکن
    if scale_max <= scale_min_pass:
        scale_max = 20.0
        scale_min_pass = 10.0

    clamped_gpa = max(scale_min_pass, min(scale_max, gpa))
    percentage = (clamped_gpa - scale_min_pass) / (scale_max - scale_min_pass) if (scale_max > scale_min_pass) else 0.5
    raw_percentage_100 = (clamped_gpa / scale_max) * 100.0 if scale_max > 0 else 50.0

    # ۱. آلمان، اتریش، سوئیس (سیستم ۱ تا ۴ باواریا)
    if any(c in country_lower for c in ["germany", "deutschland", "آلمان", "austria", "اتریش", "switzerland", "سوئیس"]):
        raw_bavarian = 1.0 + 3.0 * ((scale_max - clamped_gpa) / (scale_max - scale_min_pass))
        german_grade = round(max(1.0, min(4.0, raw_bavarian)), 2)

        if german_grade <= 1.5:
            classification = "Sehr gut"
            classification_fa = "عالی (ممتاز)"
            comp = "بسیار بالا (شانس پذیرش در دانشگاه‌های تراز اول و TU9)"
        elif german_grade <= 2.5:
            classification = "Gut"
            classification_fa = "خوب (بسیار رقابتی)"
            comp = "بالا (شانس بسیار مناسب در دانشگاه‌های دولتی و کاربردی)"
        elif german_grade <= 3.5:
            classification = "Befriedigend"
            classification_fa = "رضایت‌بخش (متوسط)"
            comp = "متوسط (پیشنهاد رشته‌های بدون شرط معدل سخت‌گیرانه NC)"
        else:
            classification = "Ausreichend"
            classification_fa = "کافی (حداقل قبولی)"
            comp = "مرزی (نیازمند تقویت رزومه و انتخاب دوره‌های باز)"

        return {
            "target_country": target_country,
            "system_name": "سیستم نمره‌دهی ۱ تا ۴ آلمان (Bavarian Formula)",
            "system_code": "DE_BAVARIAN",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": f"{german_grade}",
            "numeric_grade": german_grade,
            "classification": classification,
            "classification_fa": classification_fa,
            "competitiveness": comp,
            "formula_note": "فرمول اصلاح‌شده باواریا (۱.۰ بهترین، ۴.۰ حداقل قبولی)"
        }

    # ۲. ایالات متحده آمریکا و کانادا (مقیاس 4.0 GPA)
    elif any(c in country_lower for c in ["usa", "united states", "آمریکا", "canada", "کانادا", "us"]):
        # نگاشت استاندارد WES به مقیاس 4.0:
        # ۱۰۰٪ -> 4.0
        # حداقل قبولی -> 2.0 (یا C)
        us_gpa = round(2.0 + (percentage * 2.0), 2)
        us_gpa = max(2.0, min(4.0, us_gpa))

        if us_gpa >= 3.7:
            letter = "A / A+"
            classification = "Summa Cum Laude / Outstanding"
            classification_fa = "عالی (A)"
            comp = "بسیار بالا (شانس عالی برای دانشگاه‌های Top Tier و بورسیه RA/TA)"
        elif us_gpa >= 3.3:
            letter = "B+"
            classification = "Magna Cum Laude / Very Good"
            classification_fa = "بسیار خوب (B+)"
            comp = "بالا (شانس پذیرش در دانشگاه‌های معتبر ایالتی)"
        elif us_gpa >= 3.0:
            letter = "B"
            classification = "Good"
            classification_fa = "خوب (B)"
            comp = "مناسب (احراز حداقل معدل 3.0 اغلب دانشگاه‌های آمریکا)"
        else:
            letter = "C / C+"
            classification = "Satisfactory"
            classification_fa = "متوسط (C)"
            comp = "مرزی (نیاز به نمره GRE بالا یا معرفی‌نامه‌های قوی)"

        return {
            "target_country": target_country,
            "system_name": "مقیاس استاندارد 4.0 آمریکا و کانادا (US GPA)",
            "system_code": "US_GPA",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": f"{us_gpa} / 4.0 ({letter})",
            "numeric_grade": us_gpa,
            "classification": classification,
            "classification_fa": classification_fa,
            "competitiveness": comp,
            "formula_note": "معادل‌سازی استاندارد WES بر مبنای مقیاس 4.0"
        }

    # ۳. بریتانیا (انگلستان، اسکاتلند، ولز - Honours Degree Classification)
    elif any(c in country_lower for c in ["uk", "united kingdom", "انگلیس", "بریتانیا", "england", "scotland"]):
        if raw_percentage_100 >= 75 or percentage >= 0.75:
            uk_class = "First-Class Honours (1st)"
            classification = "First Class"
            classification_fa = "رتبه اول ممتاز (1st)"
            comp = "بسیار بالا (شانس پذیرش دانشگاه‌های گروه راسل Russell Group)"
        elif raw_percentage_100 >= 65 or percentage >= 0.55:
            uk_class = "Upper Second-Class Honours (2:1)"
            classification = "Upper Second (2:1)"
            classification_fa = "رتبه دوم عالی (2:1)"
            comp = "بالا (احراز شرط ورود اکثریت قاطع دانشگاه‌های انگلستان)"
        elif raw_percentage_100 >= 55 or percentage >= 0.35:
            uk_class = "Lower Second-Class Honours (2:2)"
            classification = "Lower Second (2:2)"
            classification_fa = "رتبه دوم متوسط (2:2)"
            comp = "متوسط (مناسب برای دانشگاه‌های رده میانی)"
        else:
            uk_class = "Third-Class Honours (3rd)"
            classification = "Third Class (3rd)"
            classification_fa = "رتبه سوم (3rd)"
            comp = "حداقل قبولی"

        return {
            "target_country": target_country,
            "system_name": "سیستم رتبه‌بندی آکادمیک بریتانیا (UK Honours)",
            "system_code": "UK_HONOURS",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": uk_class,
            "numeric_grade": round(raw_percentage_100, 1),
            "classification": classification,
            "classification_fa": classification_fa,
            "competitiveness": comp,
            "formula_note": "استاندارد معادل‌سازی مدارک تحصیلی بریتانیا (UK NARIC / ENIC)"
        }

    # ۴. ایتالیا (مقیاس ۱۱۰ نمره‌ای فارغ‌التحصیلی - Voto di Laurea)
    elif any(c in country_lower for c in ["italy", "ایتالیا", "italia"]):
        # در ایتالیا حداقل قبولی معمولاً ۶۶ از ۱۱۰ است
        italian_grade = round(66.0 + (percentage * 44.0))
        italian_grade = max(66, min(110, italian_grade))

        if italian_grade >= 105:
            classification = "Ottimo / 110 e Lode"
            classification_fa = "عالی (Ottimo)"
            comp = "بسیار بالا (شانس قطعی پذیرش و بورسیه استانی DSU ایتالیا)"
        elif italian_grade >= 95:
            classification = "Distinto"
            classification_fa = "خیلی خوب"
            comp = "بالا (شانس بالا در پلی‌تکنیک میلان و تورین)"
        elif italian_grade >= 80:
            classification = "Buono"
            classification_fa = "خوب"
            comp = "مناسب در اکثر دانشگاه‌های دولتی ایتالیا"
        else:
            classification = "Sufficiente"
            classification_fa = "کافی"
            comp = "مرزی"

        return {
            "target_country": target_country,
            "system_name": "سیستم نمره‌دهی ۱۱۰ تایی ایتالیا (Voto di Laurea)",
            "system_code": "IT_110",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": f"{italian_grade} / 110",
            "numeric_grade": italian_grade,
            "classification": classification,
            "classification_fa": classification_fa,
            "competitiveness": comp,
            "formula_note": "تبدیل به مقیاس ۶۶ الی ۱۱۰ دانشگاه‌های ایتالیا"
        }

    # ۵. فرانسه (مقیاس ۲۰ نمره‌ای فرانسه)
    elif any(c in country_lower for c in ["france", "فرانسه"]):
        french_grade = round(10.0 + (percentage * 10.0), 2)
        if french_grade >= 16.0:
            mention = "Très Bien (عالی)"
            comp = "بسیار بالا برای گرند اکول‌ها و سوربن"
        elif french_grade >= 14.0:
            mention = "Bien (خیلی خوب)"
            comp = "بالا برای دانشگاه‌های دولتی فرانسه"
        elif french_grade >= 12.0:
            mention = "Assez Bien (خوب)"
            comp = "مناسب"
        else:
            mention = "Passable (کافی)"
            comp = "حداقل قبولی"

        return {
            "target_country": target_country,
            "system_name": "سیستم نمره‌دهی ۲۰ تایی فرانسه (Système Français)",
            "system_code": "FR_20",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": f"{french_grade} / 20",
            "numeric_grade": french_grade,
            "classification": mention,
            "classification_fa": mention,
            "competitiveness": comp,
            "formula_note": "مقیاس ۱۰ تا ۲۰ آموزش عالی فرانسه"
        }

    # ۶. هلند (مقیاس ۱۰ نمره‌ای هلند - Dutch 1-10 Scale)
    elif any(c in country_lower for c in ["netherlands", "holland", "هلند"]):
        dutch_grade = round(5.5 + (percentage * 4.5), 2)
        if dutch_grade >= 8.0:
            d_class = "Cum Laude / Excellent"
            comp = "بسیار بالا در دانشگاه‌های پژوهشی TU Delft و آمستردام"
        elif dutch_grade >= 7.0:
            d_class = "Ruim Voldoende (Very Good)"
            comp = "بالا"
        elif dutch_grade >= 6.0:
            d_class = "Voldoende (Pass)"
            comp = "مناسب"
        else:
            d_class = "Twijfelachtig (Borderline)"
            comp = "مرزی"

        return {
            "target_country": target_country,
            "system_name": "سیستم نمره‌دهی ۱۰ تایی هلند (Dutch Scale)",
            "system_code": "NL_10",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": f"{dutch_grade} / 10",
            "numeric_grade": dutch_grade,
            "classification": d_class,
            "classification_fa": d_class,
            "competitiveness": comp,
            "formula_note": "مقیاس استاندارد ۵.۵ تا ۱۰ سیستم Nuffic هلند"
        }

    # ۷. حالت عمومی برای سایر کشورها (استاندارد بین‌المللی 4.0 و ECTS)
    else:
        intl_gpa = round(2.0 + (percentage * 2.0), 2)
        if intl_gpa >= 3.6:
            c_label = "عالی (Excellent - ECTS Grade A)"
            comp = "بسیار بالا"
        elif intl_gpa >= 3.2:
            c_label = "بسیار خوب (Very Good - ECTS Grade B)"
            comp = "بالا"
        elif intl_gpa >= 2.8:
            c_label = "خوب (Good - ECTS Grade C)"
            comp = "مناسب"
        else:
            c_label = "کافی (Pass - ECTS Grade D/E)"
            comp = "مرزی"

        return {
            "target_country": target_country or "بین‌المللی",
            "system_name": f"سیستم استاندارد بین‌المللی برای {target_country}",
            "system_code": "INTL_GPA",
            "original_gpa": gpa,
            "scale_max": scale_max,
            "scale_min_pass": scale_min_pass,
            "converted_grade": f"{intl_gpa} / 4.0",
            "numeric_grade": intl_gpa,
            "classification": c_label,
            "classification_fa": c_label,
            "competitiveness": comp,
            "formula_note": "معادل‌سازی استاندارد بین‌المللی ECTS و 4.0 GPA"
        }
