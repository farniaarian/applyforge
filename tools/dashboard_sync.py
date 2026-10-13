#!/usr/bin/env python3
"""
Dynamic Dashboard Auto-Synchronizer for Arian Farnia's Master's Dossier
Refactored to:
1. Directly display and embed complete documents in their respective topic tabs
   (Universities, Dossiers, Family Base, Muscat Embassy, Military, Finance, Timeline, Profile).
2. Keep the dedicated Bavarian GPA Calculator strictly in its own tools tab (tab-tools).
3. Maintain the Master Central Archive (tab-doc-hub) with all 21 project files, search, and reading progress.
"""

import os
import json
import re

REPO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_HTML = os.path.join(REPO_DIR, "dashboard.html")

EXCLUDE_DIRS = {".git", "graphify-out", "__pycache__", ".idea", ".vscode", "node_modules"}
EXCLUDE_FILES = {"dashboard.html", ".DS_Store"}

CATEGORY_META = {
    "intelligence": {"name": "دانشگاه‌ها و هوش تحصیلی", "id": "cat_uni", "badge": "هوش دانشگاهی"},
    "applications": {"name": "پرونده‌ها و مدارک اپلای", "id": "cat_apps", "badge": "پرونده اپلای"},
    "mentorship": {"name": "ویزا، سفارت و اقامت", "id": "cat_mentorship", "badge": "مهاجرت و ویزا"},
    "docs": {"name": "دانشنامه و لاگ تصمیمات", "id": "cat_docs", "badge": "نکات و تصمیمات"},
    "profile": {"name": "پروفایل آکادمیک و رزومه", "id": "cat_profile", "badge": "رزومه و سوابق"},
    "tools": {"name": "ابزارها و اسکریپت‌ها", "id": "cat_tools", "badge": "کد و ابزار"},
    "root": {"name": "پیکربندی و مستندات پایه", "id": "cat_root", "badge": "تنظیمات"}
}

def get_file_category(rel_path):
    parts = rel_path.split(os.sep)
    if len(parts) > 1:
        top_dir = parts[0]
        if top_dir in CATEGORY_META:
            return CATEGORY_META[top_dir]
    return CATEGORY_META["root"]

def extract_title_and_summary(content, rel_path):
    lines = [line.strip() for line in content.splitlines() if line.strip()]
    title = ""
    for line in lines:
        if line.startswith("# "):
            title = line.replace("# ", "").strip()
            break
            
    if not title:
        basename = os.path.basename(rel_path)
        title = basename.replace("_", " ").replace("-", " ")
        if title.endswith(".py"):
            title = f"اسکریپت پایتون: {title[:-3]}"
        elif title.endswith(".json"):
            title = f"داده ساختاریافته: {title[:-5]}"
        elif title.endswith(".tex"):
            title = f"سورس لاتک: {title[:-4]}"
            
    non_heading_lines = [l for l in lines if not l.startswith("#") and not l.startswith("```") and len(l) > 15]
    summary = non_heading_lines[0][:200] if non_heading_lines else f"محتوای کامل فایل {rel_path} در مخزن پروژه."
    return title, summary

def scan_all_files():
    documents = []
    for root, dirs, files in os.walk(REPO_DIR):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for f in files:
            if f in EXCLUDE_FILES or f.startswith(".git"):
                continue
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, REPO_DIR)
            
            try:
                with open(full_path, "r", encoding="utf-8", errors="replace") as file_obj:
                    content = file_obj.read()
            except Exception as e:
                print(f"Error reading {rel_path}: {e}")
                continue
                
            cat = get_file_category(rel_path)
            title, summary = extract_title_and_summary(content, rel_path)
            words = len(content.split())
            read_minutes = max(1, round(words / 150))
            doc_id = "doc_" + re.sub(r'[^a-zA-Z0-9_]', '_', rel_path)

            if "ulm_family_advantages" in rel_path:
                title = "مزایای استراتژیک حضور خانواده در اولم (معافیت شهریه و حذف حساب مسدود)"
                summary = "ماده ۶۸ قانون اقامت آلمان (تعهدنامه مالی Verpflichtungserklärung جهت حذف واریز ۱۱,۹۰۴€ مسدود) و ماده ۵ قانون LHGebG (معافیت ۱۰۰٪ از شهریه ترمی ۱۵۰۰€ دانشگاه اولم)."
            elif "master_cv_general.md" in rel_path:
                title = "رزومه مستر جامع متقاضی (Master CV General - Markdown)"
                summary = "متن جامع و ساختاریافته رزومه کاری و آکادمیک انگلیسی آرین فرنیا با استانداردهای دانشگاه‌های اروپایی."
            elif "master_cv_general.tex" in rel_path:
                title = "سورس لاتک رزومه آکادمیک مستر (Master CV LaTeX - ModernCV)"
                summary = "کد سورس کامل TeX رزومه استاندارد اروپایی مدرن‌سی‌وی با تم Classic Blue شامل سوابق مهندسی سیستم، پروژه‌های لینوکس و داکر، ترید الگوریتمی، پردازش تصویر و شبکه‌های پیشرفته."
            elif "MENTOR_INSIGHTS_AND_TIPS" in rel_path:
                title = "دانشنامه نکات کلیدی و تجربیات منتورینگ اپلای آلمان (Mentor Insights & Expert Tips)"
                summary = "مجموعه نکات حیاتی و ناگفته مهاجرت تحصیلی: برگ برنده سفارت مسقط، فرم VIDEX، تعهد مالی VE، معافیت شهریه، ثبت شهرداری Anmeldung، چارچوب‌بندی آکادمیک ترید و دور زدن فیلترینگ، صداقت زبانی آلمانی (None/Planned) و مهارت‌های لینوکس و داکر برای کار دانشجویی."
            elif "CHANGELOG_AND_DECISIONS" in rel_path:
                title = "لاگ تاریخچه تصمیمات و تغییرات پرونده (Decisions & Changelog)"
                summary = "ثبت مستند ۹ تصمیم استراتژیک کلیدی پرونده: معماری دو مسیره (پلن A و B)، سفارت مسقط، تغییرات تمکن مالی ۱۱,۹۰۴€، پایگاه خانواده در اولم، استخراج پروژه‌های گیت‌هاب (MQL5، بات ترید، MasterDnsVPN، لینوکس و داکر)، و استاندارد صداقت زبانی."
            elif "VERSION_CONTROL_AND_SNAPSHOTS" in rel_path:
                title = "سامانه کنترل نسخه و بایگانی اسناد (Version Control & Document Snapshots)"
                summary = "راهنمای ساختار آرشیو ۳ سطحی مدارک، رزومه‌ها و انگیزه‌نامه‌ها (V1 اولیه، V2 ترید و شبکه، و V3 سیستم‌ها و دوآپس) همراه با درخت فایل‌ها و سیاست بازگشت به نسخه‌های قبل (Rollback Policy)."
            elif "dashboard_sync.py" in rel_path:
                title = "موتور همگام‌ساز خودکار داشبورد (Dashboard Sync Engine)"
                summary = "اسکریپت پایتون ماژولار جهت پویش خودکار کلیه اسناد پروژه، استخراج ساختارها و تولید داشبورد تعاملی بدون از دست رفتن اطلاعات."

            # Append version clarity to title if inside versions folder
            if "v1_initial" in rel_path:
                title += " (آرشیو نسخه ۱ - تمرکز حاکم-سونو)"
            elif "v2_trading_network" in rel_path:
                title += " (آرشیو نسخه ۲ - ترید و شبکه)"
            elif "v3_systems_devops_current" in rel_path:
                title += " (آرشیو نسخه ۳ - سیستم‌ها و دوآپس)"

            documents.append({
                "id": doc_id,
                "title": title,
                "category": cat["name"],
                "category_id": cat["id"],
                "badge": cat["badge"],
                "filePath": rel_path,
                "summary": summary,
                "readTime": f"{read_minutes} دقیقه",
                "content": content,
                "lineCount": len(content.splitlines()),
                "wordCount": words
            })
            
    documents.sort(key=lambda d: (d["category_id"], d["filePath"]))
    return documents

def generate_dashboard_html(documents):
    # Escape < and > with raw unicode escapes so script tags in embedded files never close the HTML script tag prematurely
    docs_json_str = json.dumps(documents, ensure_ascii=False).replace("<", r"\u003c").replace(">", r"\u003e")
    total_docs = len(documents)

    html = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>داشبورد جامع، اسناد و پذیرش کارشناسی ارشد آلمان | آرین فرنیا</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Vazirmatn:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --font-fa: 'Vazirmatn', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-en: 'Plus Jakarta Sans', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
      
      --bg-base: #0a0f1d;
      --bg-surface: #111827;
      --bg-card: #182235;
      --bg-card-hover: #1f2d45;
      --border-subtle: #1e293b;
      --border-bright: #334155;
      
      --text-main: #f1f5f9;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      
      --primary: #38bdf8;
      --primary-hover: #0284c7;
      --primary-glow: rgba(56, 189, 248, 0.25);
      
      --accent: #818cf8;
      --accent-glow: rgba(129, 140, 248, 0.2);
      --success: #34d399;
      --warning: #fbbf24;
      --danger: #f87171;
      
      --shadow-sm: 0 2px 4px rgba(0,0,0,0.3);
      --shadow-md: 0 4px 12px rgba(0,0,0,0.4);
      --shadow-lg: 0 10px 25px -5px rgba(0,0,0,0.5);
    }}

    [data-theme="light"] {{
      --bg-base: #f8fafc;
      --bg-surface: #ffffff;
      --bg-card: #f1f5f9;
      --bg-card-hover: #e2e8f0;
      --border-subtle: #e2e8f0;
      --border-bright: #cbd5e1;
      
      --text-main: #0f172a;
      --text-muted: #475569;
      --text-dim: #94a3b8;
      
      --primary: #0284c7;
      --primary-hover: #0369a1;
      --primary-glow: rgba(2, 132, 199, 0.15);
      --accent: #6366f1;
      --success: #059669;
      --warning: #d97706;
      --danger: #dc2626;
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-font-smoothing: antialiased; }}
    body {{
      font-family: var(--font-fa);
      background-color: var(--bg-base);
      color: var(--text-main);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      line-height: 1.6;
      transition: background-color 0.25s, color 0.25s;
    }}

    .en {{ font-family: var(--font-en); direction: ltr; display: inline-block; }}
    .mono {{ font-family: var(--font-mono); direction: ltr; }}

    .app-container {{
      max-width: 1540px;
      margin: 0 auto;
      padding: 24px 20px 80px;
      width: 100%;
    }}

    /* Header */
    header.hero-header {{
      background: linear-gradient(135deg, rgba(24, 34, 53, 0.95), rgba(17, 24, 39, 0.98));
      border: 1px solid var(--border-bright);
      border-radius: 20px;
      padding: 26px 30px;
      margin-bottom: 24px;
      box-shadow: var(--shadow-md);
      position: relative;
      overflow: hidden;
      backdrop-filter: blur(12px);
    }}

    header.hero-header::before {{
      content: '';
      position: absolute;
      top: -100px;
      left: -100px;
      width: 300px;
      height: 300px;
      background: radial-gradient(circle, var(--primary-glow) 0%, transparent 70%);
      pointer-events: none;
    }}

    .header-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
      margin-bottom: 18px;
    }}

    .applicant-brand {{
      display: flex;
      align-items: center;
      gap: 18px;
    }}

    .avatar-icon {{
      width: 60px;
      height: 60px;
      border-radius: 16px;
      background: linear-gradient(135deg, var(--primary), var(--accent));
      color: #fff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      font-size: 26px;
      box-shadow: 0 4px 15px var(--primary-glow);
      flex-shrink: 0;
    }}

    .brand-text h1 {{
      font-size: 23px;
      font-weight: 800;
      display: flex;
      align-items: center;
      gap: 12px;
      letter-spacing: -0.5px;
    }}

    .brand-text h1 span.subtitle {{
      font-size: 13.5px;
      font-weight: 600;
      color: var(--primary);
      background: rgba(56, 189, 248, 0.1);
      padding: 3px 10px;
      border-radius: 20px;
      border: 1px solid rgba(56, 189, 248, 0.25);
    }}

    .brand-text p {{
      color: var(--text-muted);
      font-size: 13.5px;
      margin-top: 4px;
    }}

    .header-controls {{
      display: flex;
      align-items: center;
      gap: 12px;
      flex-wrap: wrap;
    }}

    .search-bar {{
      position: relative;
      display: flex;
      align-items: center;
    }}

    .search-bar input {{
      background: var(--bg-surface);
      border: 1px solid var(--border-bright);
      color: var(--text-main);
      padding: 10px 14px 10px 38px;
      border-radius: 12px;
      font-family: var(--font-fa);
      font-size: 13px;
      width: 260px;
      transition: all 0.2s;
    }}
    .search-bar input:focus {{
      outline: none;
      border-color: var(--primary);
      box-shadow: 0 0 0 3px var(--primary-glow);
      width: 300px;
    }}
    .search-bar svg {{
      position: absolute;
      left: 12px;
      width: 16px;
      height: 16px;
      fill: var(--text-dim);
      pointer-events: none;
    }}

    .btn-icon {{
      background: var(--bg-surface);
      border: 1px solid var(--border-bright);
      color: var(--text-main);
      width: 40px;
      height: 40px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .btn-icon:hover {{
      background: var(--bg-card-hover);
      border-color: var(--primary);
      color: var(--primary);
    }}

    .status-badges-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      padding-top: 14px;
      border-top: 1px solid rgba(255, 255, 255, 0.08);
      align-items: center;
    }}

    .badge-pill {{
      background: var(--bg-surface);
      border: 1px solid var(--border-bright);
      padding: 5px 12px;
      border-radius: 30px;
      font-size: 12px;
      font-weight: 500;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      color: var(--text-muted);
    }}
    .badge-pill strong {{ color: var(--text-main); }}
    .badge-pill.success {{ border-color: rgba(52, 211, 153, 0.4); background: rgba(52, 211, 153, 0.08); color: var(--success); }}
    .badge-pill.primary {{ border-color: rgba(56, 189, 248, 0.4); background: rgba(56, 189, 248, 0.08); color: var(--primary); }}
    .badge-pill.accent {{ border-color: rgba(129, 140, 248, 0.4); background: rgba(129, 140, 248, 0.08); color: var(--accent); }}
    .badge-pill.warning {{ border-color: rgba(251, 191, 36, 0.4); background: rgba(251, 191, 36, 0.08); color: var(--warning); }}

    .dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; }}
    .dot.success {{ background: var(--success); box-shadow: 0 0 8px var(--success); }}
    .dot.primary {{ background: var(--primary); box-shadow: 0 0 8px var(--primary); }}
    .dot.warning {{ background: var(--warning); box-shadow: 0 0 8px var(--warning); }}

    /* WRAP NAV TABS */
    .nav-tabs-wrapper {{
      position: sticky;
      top: 12px;
      z-index: 100;
      background: rgba(17, 24, 39, 0.95);
      backdrop-filter: blur(16px);
      border: 1px solid var(--border-bright);
      border-radius: 16px;
      padding: 8px;
      margin-bottom: 24px;
      box-shadow: var(--shadow-md);
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }}

    .tab-btn {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      font-family: var(--font-fa);
      font-size: 13.5px;
      font-weight: 600;
      padding: 9px 15px;
      border-radius: 12px;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
      white-space: nowrap;
      transition: all 0.2s;
    }}

    .tab-btn:hover {{
      color: var(--text-main);
      background: var(--bg-card-hover);
      border-color: var(--border-bright);
    }}

    .tab-btn.active {{
      background: var(--primary);
      color: #04101e;
      font-weight: 700;
      border-color: var(--primary);
      box-shadow: 0 2px 12px var(--primary-glow);
    }}

    .tab-btn.highlight-gold {{
      border-color: rgba(251, 191, 36, 0.4);
      background: rgba(251, 191, 36, 0.06);
      color: var(--warning);
    }}
    .tab-btn.highlight-gold.active {{
      background: linear-gradient(135deg, #fbbf24, #f59e0b);
      color: #04101e;
      border-color: #f59e0b;
    }}

    .tab-btn span.count-tag {{
      background: rgba(0,0,0,0.25);
      color: currentColor;
      padding: 1px 7px;
      border-radius: 10px;
      font-size: 11px;
    }}
    .tab-btn.active span.count-tag {{
      background: rgba(0,0,0,0.2);
      color: #04101e;
    }}

    .tab-content {{ display: none; animation: fadeIn 0.25s ease forwards; }}
    .tab-content.active {{ display: block; }}

    @keyframes fadeIn {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}

    .grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-bottom: 24px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 20px; margin-bottom: 24px; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 24px; margin-bottom: 24px; }}

    .card {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 18px;
      padding: 24px;
      box-shadow: var(--shadow-sm);
      transition: border-color 0.2s, box-shadow 0.2s;
      position: relative;
    }}
    .card:hover {{ border-color: var(--border-bright); box-shadow: var(--shadow-md); }}
    .card.highlight-blue {{ border-top: 3px solid var(--primary); }}
    .card.highlight-purple {{ border-top: 3px solid var(--accent); }}
    .card.highlight-green {{ border-top: 3px solid var(--success); }}
    .card.highlight-gold {{ border-top: 3px solid var(--warning); }}

    .card-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      gap: 12px;
    }}

    .card-title {{
      font-size: 16.5px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--text-main);
    }}
    .card-title svg {{ width: 20px; height: 20px; fill: var(--primary); }}

    .stat-widget {{
      padding: 20px;
      border-radius: 16px;
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}

    .stat-label {{
      font-size: 13px;
      color: var(--text-muted);
      font-weight: 500;
      margin-bottom: 6px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .stat-val {{
      font-size: 28px;
      font-weight: 800;
      letter-spacing: -0.5px;
      color: var(--text-main);
      display: flex;
      align-items: baseline;
      gap: 8px;
    }}
    .stat-val span.sub {{ font-size: 13px; font-weight: 500; color: var(--text-dim); }}
    .stat-footer {{ font-size: 12px; color: var(--text-muted); margin-top: 10px; display: flex; align-items: center; gap: 6px; }}

    .progress-bar-container {{
      width: 100%;
      height: 8px;
      background: var(--bg-card);
      border-radius: 10px;
      overflow: hidden;
      margin-top: 8px;
    }}
    .progress-fill {{ height: 100%; background: linear-gradient(90deg, var(--primary), var(--accent)); border-radius: 10px; transition: width 0.4s ease; }}
    .progress-fill.gold {{ background: linear-gradient(90deg, #f59e0b, #fbbf24); }}

    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 3px 9px;
      border-radius: 6px;
      font-size: 11.5px;
      font-weight: 600;
    }}
    .badge-success {{ background: rgba(52, 211, 153, 0.15); color: var(--success); border: 1px solid rgba(52, 211, 153, 0.3); }}
    .badge-primary {{ background: rgba(56, 189, 248, 0.15); color: var(--primary); border: 1px solid rgba(56, 189, 248, 0.3); }}
    .badge-accent {{ background: rgba(129, 140, 248, 0.15); color: var(--accent); border: 1px solid rgba(129, 140, 248, 0.3); }}
    .badge-warning {{ background: rgba(251, 191, 36, 0.15); color: var(--warning); border: 1px solid rgba(251, 191, 36, 0.3); }}

    .table-container {{
      overflow-x: auto;
      border-radius: 14px;
      border: 1px solid var(--border-subtle);
      background: var(--bg-surface);
      margin-top: 14px;
    }}
    table.custom-table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; text-align: right; }}
    table.custom-table th {{ background: var(--bg-card); padding: 14px 16px; font-weight: 700; color: var(--text-muted); border-bottom: 1px solid var(--border-subtle); white-space: nowrap; }}
    table.custom-table td {{ padding: 14px 16px; border-bottom: 1px solid var(--border-subtle); color: var(--text-main); vertical-align: middle; }}
    table.custom-table tr:hover td {{ background: var(--bg-card-hover); }}

    /* In-Tab Complete Document Box */
    .in-tab-doc-box {{
      background: #090d16;
      border: 1px solid var(--border-bright);
      border-radius: 14px;
      margin-top: 16px;
      overflow: hidden;
    }}

    .in-tab-doc-header {{
      background: var(--bg-card);
      padding: 12px 18px;
      border-bottom: 1px solid var(--border-bright);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }}

    .in-tab-doc-title {{
      font-size: 13.5px;
      font-weight: 700;
      color: var(--text-main);
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    .in-tab-doc-content {{
      padding: 20px 24px;
      font-family: var(--font-fa);
      font-size: 13.5px;
      line-height: 1.85;
      color: #cbd5e1;
      max-height: 540px;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
    }}
    .in-tab-doc-content.is-english {{ font-family: var(--font-en); direction: ltr; text-align: left; }}
    .in-tab-doc-content.is-code {{ font-family: var(--font-mono); direction: ltr; text-align: left; font-size: 12.5px; }}

    .btn-action {{
      background: var(--bg-card);
      border: 1px solid var(--border-bright);
      color: var(--text-main);
      padding: 7px 14px;
      border-radius: 10px;
      font-family: var(--font-fa);
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s;
    }}
    .btn-action:hover {{ background: var(--primary); border-color: var(--primary); color: #04101e; }}
    .btn-action.btn-sm {{ padding: 4px 10px; font-size: 11px; }}
    .btn-action.active {{ background: var(--primary); color: #04101e; border-color: var(--primary); }}

    /* Document Hub */
    .doc-hub-layout {{
      display: grid;
      grid-template-columns: 380px 1fr;
      gap: 24px;
      min-height: 780px;
    }}
    @media (max-width: 1024px) {{ .doc-hub-layout {{ grid-template-columns: 1fr; }} }}

    .doc-sidebar {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 18px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      height: calc(100vh - 220px);
      min-height: 700px;
      position: sticky;
      top: 90px;
    }}
    .doc-search-input {{
      width: 100%;
      background: var(--bg-card);
      border: 1px solid var(--border-bright);
      color: var(--text-main);
      padding: 10px 14px;
      border-radius: 10px;
      font-family: var(--font-fa);
      font-size: 13px;
      margin-bottom: 12px;
    }}
    .doc-search-input:focus {{ outline: none; border-color: var(--primary); }}

    .category-pills-row {{
      display: flex;
      gap: 6px;
      overflow-x: auto;
      padding-bottom: 8px;
      margin-bottom: 12px;
      scrollbar-width: none;
    }}
    .category-pills-row::-webkit-scrollbar {{ display: none; }}
    .cat-pill {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      color: var(--text-muted);
      padding: 4px 10px;
      border-radius: 8px;
      font-size: 11.5px;
      font-weight: 500;
      white-space: nowrap;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .cat-pill.active, .cat-pill:hover {{
      background: var(--primary-glow);
      border-color: var(--primary);
      color: var(--primary);
    }}

    .doc-items-list {{
      overflow-y: auto;
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    .doc-card-nav {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 12px 14px;
      cursor: pointer;
      transition: all 0.2s;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .doc-card-nav:hover {{ border-color: var(--border-bright); background: var(--bg-card-hover); }}
    .doc-card-nav.active {{ border-color: var(--primary); background: rgba(56, 189, 248, 0.08); box-shadow: 0 0 12px var(--primary-glow); }}
    .doc-card-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .doc-card-title {{ font-size: 13px; font-weight: 700; color: var(--text-main); line-height: 1.4; }}
    .doc-card-meta {{ display: flex; align-items: center; gap: 8px; font-size: 11px; color: var(--text-dim); margin-top: 4px; }}

    .read-status-badge {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 10px;
      font-weight: 700;
      padding: 2px 6px;
      border-radius: 5px;
    }}
    .read-status-badge.unread {{ background: rgba(251, 191, 36, 0.15); color: var(--warning); border: 1px solid rgba(251, 191, 36, 0.3); }}
    .read-status-badge.read {{ background: rgba(52, 211, 153, 0.15); color: var(--success); border: 1px solid rgba(52, 211, 153, 0.3); }}

    .doc-reader-main {{
      background: var(--bg-surface);
      border: 1px solid var(--border-subtle);
      border-radius: 18px;
      padding: 28px;
      display: flex;
      flex-direction: column;
      min-height: 700px;
    }}
    .reader-header {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 20px;
      flex-wrap: wrap;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border-subtle);
      margin-bottom: 20px;
    }}
    .reader-titles h2 {{ font-size: 20px; font-weight: 800; color: var(--text-main); margin-bottom: 6px; }}
    .reader-path-row {{ display: flex; align-items: center; gap: 10px; font-size: 12.5px; color: var(--text-muted); }}

    .doc-summary-callout {{
      background: var(--bg-card);
      border: 1px solid var(--border-bright);
      border-right: 4px solid var(--primary);
      border-radius: 12px;
      padding: 14px 18px;
      font-size: 13.5px;
      color: var(--text-muted);
      line-height: 1.7;
      margin-bottom: 20px;
    }}
    .doc-summary-callout strong {{ color: var(--primary); }}

    .reader-content-body {{
      background: #090d16;
      border: 1px solid var(--border-bright);
      border-radius: 14px;
      padding: 24px;
      font-family: var(--font-fa);
      font-size: 13.5px;
      line-height: 1.85;
      color: #cbd5e1;
      max-height: 720px;
      overflow-y: auto;
      white-space: pre-wrap;
      word-break: break-word;
    }}
    .reader-content-body.is-english {{ font-family: var(--font-en); direction: ltr; text-align: left; }}
    .reader-content-body.is-code {{ font-family: var(--font-mono); direction: ltr; text-align: left; font-size: 12.5px; }}

    .reader-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-top: 20px;
      border-top: 1px solid var(--border-subtle);
      margin-top: 24px;
    }}

    /* Calculator */
    .calc-container {{
      background: var(--bg-card);
      border: 1px solid var(--border-bright);
      border-radius: 16px;
      padding: 24px;
    }}
    .form-group {{ margin-bottom: 18px; }}
    .form-label {{ display: flex; justify-content: space-between; font-size: 13.5px; font-weight: 600; color: var(--text-muted); margin-bottom: 8px; }}
    .form-input {{
      width: 100%;
      background: var(--bg-surface);
      border: 1px solid var(--border-bright);
      color: var(--text-main);
      padding: 12px 16px;
      border-radius: 10px;
      font-family: var(--font-en);
      font-size: 18px;
      font-weight: 700;
    }}
    .form-input:focus {{ outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-glow); }}
    input[type=range] {{ width: 100%; height: 8px; background: var(--border-bright); border-radius: 5px; outline: none; cursor: pointer; }}

    #toast-notification {{
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(100px);
      background: var(--bg-surface);
      border: 1px solid var(--primary);
      color: var(--text-main);
      padding: 12px 24px;
      border-radius: 12px;
      font-size: 13.5px;
      font-weight: 600;
      box-shadow: var(--shadow-lg);
      display: flex;
      align-items: center;
      gap: 10px;
      z-index: 9999;
      opacity: 0;
      transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }}
    #toast-notification.show {{ transform: translateX(-50%) translateY(0); opacity: 1; }}

    .timeline-steps {{ position: relative; padding-right: 28px; }}
    .timeline-steps::before {{ content: ''; position: absolute; top: 10px; bottom: 10px; right: 9px; width: 2px; background: var(--border-bright); }}
    .timeline-step-item {{ position: relative; margin-bottom: 24px; }}
    .timeline-step-item:last-child {{ margin-bottom: 0; }}
    .step-marker {{ position: absolute; right: -28px; top: 0; width: 20px; height: 20px; border-radius: 50%; background: var(--bg-surface); border: 3px solid var(--primary); box-shadow: 0 0 10px var(--primary-glow); }}
    .step-header {{ display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }}
    .step-title {{ font-size: 15px; font-weight: 700; color: var(--text-main); }}
    .step-desc {{ font-size: 13px; color: var(--text-muted); line-height: 1.6; }}

    .checklist-list {{ display: flex; flex-direction: column; gap: 10px; }}
    .checklist-item {{ display: flex; align-items: flex-start; gap: 12px; padding: 12px 14px; background: var(--bg-card); border: 1px solid var(--border-subtle); border-radius: 12px; cursor: pointer; }}
    .checklist-item input[type="checkbox"] {{ width: 20px; height: 20px; margin-top: 2px; }}
    .checklist-label {{ flex: 1; font-size: 13.5px; line-height: 1.5; color: var(--text-main); }}
    .checklist-sub {{ display: block; font-size: 12px; color: var(--text-muted); margin-top: 3px; }}
  </style>
</head>
<body>

  <div class="app-container">
    
    <!-- Top Executive Header -->
    <header class="hero-header">
      <div class="header-top">
        <div class="applicant-brand">
          <div class="avatar-icon">AF</div>
          <div class="brand-text">
            <h1>
              <span>آرین فرنیا (Arian Farnia)</span>
              <span class="subtitle">M.Sc. Computer Science Dossier</span>
            </h1>
            <p>داشبورد جامع نظارت، پایش اسناد و اجرای پذیرش کارشناسی ارشد آلمان، ویزای مسقط، نظام وظیفه و تطبیق دوره‌ها</p>
          </div>
        </div>

        <div class="header-controls">
          <div class="search-bar">
            <svg viewBox="0 0 24 24"><path d="M15.5 14h-.79l-.28-.27A6.471 6.471 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z"/></svg>
            <input type="text" id="globalSearchInput" placeholder="جستجو در تمام {total_docs} سند پروژه...">
          </div>

          <button class="btn-icon" id="themeToggleBtn" title="تغییر تم (دارک / لایت)">
            <svg id="themeIcon" width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 3c-4.97 0-9 4.03-9 9s4.03 9 9 9 9-4.03 9-9c0-.46-.04-.92-.1-1.36-.98 1.37-2.58 2.26-4.4 2.26-2.98 0-5.4-2.42-5.4-5.4 0-1.81.89-3.42 2.26-4.4-.44-.06-.9-.1-1.36-.1z"/>
            </svg>
          </button>
          <button class="btn-icon" onclick="window.print()" title="چاپ یا خروجی PDF">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
              <path d="M19 8H5c-1.66 0-3 1.34-3 3v6h4v4h12v-4h4v-6c0-1.66-1.34-3-3-3zm-3 11H8v-5h8v5zm3-7c-.55 0-1-.45-1-1s.45-1 1-1 1 .45 1 1-.45 1-1 1zm-1-9H6v4h12V3z"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- Quick Badges Bar -->
      <div class="status-badges-row">
        <div class="badge-pill warning" style="cursor: pointer;" onclick="switchTab('tab-doc-hub')">
          <span class="dot warning"></span>
          <span>پایش مطالعه اسناد:</span>
          <strong id="headerDocsReadSummary">۰ از {total_docs} سند خوانده شده</strong>
        </div>
        <div class="badge-pill primary" style="cursor: pointer;" onclick="switchTab('tab-tools')">
          <span class="dot primary"></span>
          <span>معدل باواریا:</span>
          <strong>2.30 (Gut - خوب)</strong>
        </div>
        <div class="badge-pill success">
          <span class="dot success"></span>
          <span>اعتبار آنابین:</span>
          <strong>H+ (علوم و تحقیقات تهران)</strong>
        </div>
        <div class="badge-pill accent" style="cursor: pointer;" onclick="switchTab('tab-family')">
          <span class="dot accent"></span>
          <span>پایگاه خانواده در اولم:</span>
          <strong>حذف احتمالی حساب مسدود و معافیت شهریه ⭐</strong>
        </div>
        <div class="badge-pill success" style="cursor: pointer;" onclick="switchTab('tab-muscat')">
          <span class="dot success"></span>
          <span>برگ برنده ویزا:</span>
          <strong>اقامت فعال مسقط (Fast Track)</strong>
        </div>
      </div>
    </header>

    <!-- WRAP-ENABLED NAVIGATION TABS BAR -->
    <nav class="nav-tabs-wrapper" id="mainTabNav">
      <button class="tab-btn active" data-tab="tab-overview">
        📊 نمای کلی و وضعیت
      </button>
      <button class="tab-btn" data-tab="tab-universities">
        🏛️ سبد دانشگاه‌ها <span class="count-tag">۷ دوره</span>
      </button>
      <button class="tab-btn" data-tab="tab-dossiers">
        📁 پرونده‌های اپلای <span class="count-tag">Uni Ulm & HNU</span>
      </button>
      <button class="tab-btn" data-tab="tab-family">
        🏡 پایگاه خانواده در اولم <span class="count-tag" style="background: rgba(52, 211, 153, 0.2); color: var(--success);">مزایای طلایی</span>
      </button>
      <button class="tab-btn" data-tab="tab-muscat">
        🇴🇲 استراتژی سفارت مسقط
      </button>
      <button class="tab-btn" data-tab="tab-military">
        🛡️ نظام وظیفه و سامانه سجاد
      </button>
      <button class="tab-btn" data-tab="tab-finance">
        💰 حساب مسدود و اشتغال
      </button>
      <button class="tab-btn" data-tab="tab-timeline">
        🗓️ تقویم مایلستون‌ها
      </button>
      <button class="tab-btn" data-tab="tab-profile">
        👤 پروفایل و ریزنمرات
      </button>
      <button class="tab-btn highlight-gold" data-tab="tab-insights">
        💡 نکات منتورینگ و تصمیمات <span class="count-tag" style="background: rgba(251, 191, 36, 0.2); color: var(--warning);">دانشنامه طلایی</span>
      </button>
      <button class="tab-btn" data-tab="tab-tools">
        🧮 ابزارها و ماشین‌حساب باواریا
      </button>
      <button class="tab-btn highlight-gold" data-tab="tab-doc-hub">
        📚 کتابخانه و بایگانی کل اسناد <span class="count-tag" id="navDocsBadge">{total_docs} سند</span>
      </button>
    </nav>

    <!-- =================================================================== -->
    <!-- TAB 1: OVERVIEW -->
    <!-- =================================================================== -->
    <section class="tab-content active" id="tab-overview">
      <div class="grid-4">
        <div class="stat-widget card highlight-blue" style="cursor: pointer;" onclick="switchTab('tab-tools')">
          <div class="stat-label">
            <span>معدل رسمی آلمان (Bavarian GPA)</span>
            <span class="badge badge-success">احراز کامل NC</span>
          </div>
          <div class="stat-val">
            <span>2.30</span>
            <span class="sub">/ 1.0 (Gut)</span>
          </div>
          <div class="stat-footer">
            <span>معدل کارشناسی: ۱۵.۶۷ (علوم و تحقیقات)</span>
          </div>
        </div>

        <div class="stat-widget card highlight-purple" style="cursor: pointer;" onclick="switchTab('tab-muscat')">
          <div class="stat-label">
            <span>وضعیت نوبت سفارت در مسقط</span>
            <span class="badge badge-accent">مسیر مستقیم</span>
          </div>
          <div class="stat-val">
            <span>۱ الی ۴</span>
            <span class="sub">هفته انتظار</span>
          </div>
          <div class="stat-footer">
            <span>در مقایسه با صف‌های چند ماهه TLScontact در تهران</span>
          </div>
        </div>

        <div class="stat-widget card highlight-green" style="cursor: pointer;" onclick="switchTab('tab-family')">
          <div class="stat-label">
            <span>معافیت شهریه با پایگاه خانواده</span>
            <span class="badge badge-success">۰ یورو (رایگان)</span>
          </div>
          <div class="stat-val">
            <span>0 €</span>
            <span class="sub">Uni Ulm & HNU</span>
          </div>
          <div class="stat-footer">
            <span>طبق قانون LHGebG بادن-وورتمبرگ و بایرن</span>
          </div>
        </div>

        <div class="stat-widget card highlight-gold" style="cursor: pointer;" onclick="switchTab('tab-doc-hub')">
          <div class="stat-label">
            <span>کل مستندات پروژه</span>
            <span class="badge badge-warning">{total_docs} سند کامل</span>
          </div>
          <div class="stat-val">
            <span id="overviewReadStat">0</span>
            <span class="sub">/ {total_docs} مطالعه شده 📚</span>
          </div>
          <div class="progress-bar-container">
            <div class="progress-fill gold" id="overviewDocsProgress" style="width: 0%;"></div>
          </div>
        </div>
      </div>

      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <h2 class="card-title">
              <svg viewBox="0 0 24 24"><path d="M12 3L1 9l11 6 9-4.91V17h2V9L12 3zm0 8.55L4.41 9 12 5.45 19.59 9 12 11.55zM6 13.9v3.42c1.78.99 4.14 1.68 6 1.68s4.22-.69 6-1.68v-3.42C16.32 15.34 14.18 16 12 16s-4.32-.66-6-2.1z"/></svg>
              مشخصات آکادمیک و نقاط قوت پرونده
            </h2>
            <span class="badge badge-primary">علوم کامپیوتر</span>
          </div>
          <div style="font-size: 13.5px; line-height: 1.8; color: var(--text-muted);">
            <p style="margin-bottom: 10px;">
              <strong style="color: var(--text-main);">• مدرک پایه:</strong> کارشناسی علوم کامپیوتر از دانشگاه آزاد اسلامی واحد علوم و تحقیقات تهران با وضعیت رسمی 
              <span class="badge badge-success">H+ در Anabin</span> و معادل مدرک ۴ ساله آلمان (معدل باواریا: ۲.۳۰ - Gut).
            </p>
            <p style="margin-bottom: 10px;">
              <strong style="color: var(--text-main);">• پورتفولیوی ۴ گانه پروژه‌های فنی و مهندسی:</strong>
              <br>۱. <strong>زیرساخت سرور، لینوکس و DevOps:</strong> معماری چندکانتینری داکر، پروکسی معکوس Nginx، تیونینگ هسته لینوکس (TCP BBR) و اتوماسیون SSL.
              <br>۲. <strong>بینایی ماشین و هوش مصنوعی:</strong> پروژه پزشکی Hakim-Sono با لوکاس-کاناده و SVD برای دوره Cognitive Systems دانشگاه اولم.
              <br>۳. <strong>مهندسی مالی محاسباتی (Quantitative):</strong> اکسپرت ادوایزر SpeedRiskManager_MT5 با MQL5/C++ و اسکنر مارکت Trade Observatory Bot با Python AsyncIO.
              <br>۴. <strong>مهندسی پروتکل‌های شبکه و دور زدن DPI:</strong> پروژه‌های MasterDnsVPN (تانلینگ DNS با Go و الگوریتم ARQ) و SNI-Spoofing در سطح سوکت‌های خام لینوکس.
            </p>
            <p>
              <strong style="color: var(--text-main);">• مهارت‌های زبانی و صداقت آکادمیک ۱۰۰٪:</strong> در حال آماده‌سازی برای آزمون رسمی آیلتس آکادمیک (هدف: ۶.۵ الی ۷.۵) جهت دوره‌های ۱۰۰٪ انگلیسی‌زبان، و وضعیت زبان آلمانی با صداقت کامل به صورت <span class="badge badge-warning">German: None / Planned</span> بدون هرگونه ادعای صوری.
            </p>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h2 class="card-title">
              <svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm1 15h-2v-2h2v2zm0-4h-2V7h2v6z"/></svg>
              اقدامات اولویت‌دار و پنجره‌های زمانی
            </h2>
            <span class="badge badge-warning">گام‌های فوری</span>
          </div>
          <div class="checklist-list">
            <div class="checklist-item" onclick="toggleTask(this, 'task_ielts')">
              <input type="checkbox" id="task_ielts">
              <div class="checklist-label">
                <strong>شرکت در آزمون آیلتس آکادمیک (IELTS Academic)</strong>
                <span class="checklist-sub">هدف: کسب نمره حداقل ۶.۵ اورال (کلید اصلی باز شدن تمام پورتال‌های اپلای)</span>
              </div>
            </div>
            <div class="checklist-item" onclick="toggleTask(this, 'task_family_ve')">
              <input type="checkbox" id="task_family_ve">
              <div class="checklist-label">
                <strong>پیگیری برگه تعهد مالی Verpflichtungserklärung در اداره اتباع اولم</strong>
                <span class="checklist-sub">جهت حذف قطعی واریز ۱۱,۹۰۴ یورو در حساب مسدود سفارت</span>
              </div>
            </div>
            <div class="checklist-item" onclick="toggleTask(this, 'task_transcripts')">
              <input type="checkbox" id="task_transcripts">
              <div class="checklist-label">
                <strong>ترجمه رسمی دانشنامه و ریزنمرات با تایید دادگستری و امور خارجه</strong>
                <span class="checklist-sub">مدرک کارشناسی علوم و تحقیقات + پرینت صفحه تاییدیه Anabin H+</span>
              </div>
            </div>
            <div class="checklist-item" onclick="toggleTask(this, 'task_oman_id')">
              <input type="checkbox" id="task_oman_id">
              <div class="checklist-label">
                <strong>اطمینان از اعتبار کارت مقیم عمان (Civil ID) و پاسپورت</strong>
                <span class="checklist-sub">حداقل ۶ ماه اعتبار جهت اقدام مستقیم از سفارت آلمان در مسقط بدون معطلی</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- TAB 2: UNIVERSITIES WITH DIRECT EMBEDDED COMPLETE DOCUMENTS -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-universities">
      
      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M4 10v7h3v-7H4zm6 0v7h3v-7h-3zM2 22h19v-3H2v3zm14-12v7h3v-7h-3zm-5-7L2 7v2h19V7l-9-4z"/></svg>
            جدول مقایسه‌ای سبد دوره‌های کارشناسی ارشد (منطقه اولم و همجوار)
          </h2>
          <div style="display: flex; gap: 8px;">
            <button class="btn-action btn-sm active" onclick="filterUniversities('all', this)">همه (۷ دوره)</button>
            <button class="btn-action btn-sm" onclick="filterUniversities('free', this)">شهریه ۰ یورو (بایرن)</button>
            <button class="btn-action btn-sm" onclick="filterUniversities('top', this)">اولویت‌های اصلی (۱ و ۲)</button>
          </div>
        </div>

        <div class="table-container">
          <table class="custom-table" id="uniTable">
            <thead>
              <tr>
                <th>اولویت</th>
                <th>دانشگاه و ایالت</th>
                <th>عنوان دوره کارشناسی ارشد (M.Sc.)</th>
                <th>شهریه ترمی</th>
                <th>فاصله تا اولم</th>
                <th>اعتبار وزارت علوم (MSRT)</th>
                <th>ددلاین تقریبی</th>
              </tr>
            </thead>
            <tbody>
              <tr data-type="free top" class="uni-row">
                <td><span class="badge badge-success">۱ (انتخاب اول)</span></td>
                <td><strong>Hochschule Neu-Ulm (HNU)</strong><br><span style="font-size: 12px; color: var(--text-dim);">نوی‌اولم - بایرن</span></td>
                <td><strong>M.Sc. Digital Transformation & Global Entrepreneurship</strong></td>
                <td><span class="badge badge-success">۰ یورو (رایگان)</span></td>
                <td>۰ دقیقه (پیاده/تراموا)</td>
                <td><span class="badge badge-primary">مورد تایید (گروه ب)</span></td>
                <td>۲ مه تا ۱۵ ژوئیه</td>
              </tr>
              <tr data-type="top" class="uni-row">
                <td><span class="badge badge-accent">۲ (انتخاب علمی)</span></td>
                <td><strong>Universität Ulm (Uni Ulm)</strong><br><span style="font-size: 12px; color: var(--text-dim);">اولم - بادن-وورتمبرگ</span></td>
                <td><strong>M.Sc. Cognitive Systems</strong><br><span style="font-size: 12px; color: var(--primary);">تطبیق ۱۰۰٪ با Hakim-Sono</span></td>
                <td><span class="badge badge-warning">۱۵۰۰€ (معاف با قانون LHGebG)</span></td>
                <td>در خود شهر اولم</td>
                <td><span class="badge badge-success">گروه الف (ممتاز)</span></td>
                <td>۱۵ مارس / ۱۵ مه</td>
              </tr>
              <tr data-type="free" class="uni-row">
                <td><span class="badge badge-primary">۳</span></td>
                <td><strong>Universität Augsburg</strong><br><span style="font-size: 12px; color: var(--text-dim);">آوکسبورگ - بایرن</span></td>
                <td><strong>M.Sc. Software Engineering / Informatics</strong></td>
                <td><span class="badge badge-success">۰ یورو (رایگان)</span></td>
                <td>۴۰ دقیقه با قطار</td>
                <td><span class="badge badge-success">گروه الف (ممتاز)</span></td>
                <td>۱۵ ژوئیه</td>
              </tr>
              <tr data-type="other" class="uni-row">
                <td><span class="badge badge-primary">۴</span></td>
                <td><strong>TH Ulm (THU)</strong><br><span style="font-size: 12px; color: var(--text-dim);">دانشگاه فنی اولم</span></td>
                <td><strong>M.Eng. Systems Engineering</strong></td>
                <td><span class="badge badge-warning">۱۵۰۰ یورو در ترم</span></td>
                <td>در خود شهر اولم</td>
                <td><span class="badge badge-primary">مورد تایید</span></td>
                <td>۱۵ مه</td>
              </tr>
              <tr data-type="other" class="uni-row">
                <td><span class="badge badge-primary">۵</span></td>
                <td><strong>Universität Stuttgart</strong><br><span style="font-size: 12px; color: var(--text-dim);">اشتوتگارت</span></td>
                <td><strong>M.Sc. Computer Science / INFOTECH</strong></td>
                <td><span class="badge badge-warning">۱۵۰۰ یورو در ترم</span></td>
                <td>۵۰ دقیقه با قطار</td>
                <td><span class="badge badge-success">گروه الف (ممتاز)</span></td>
                <td>۱۵ ژوئیه</td>
              </tr>
              <tr data-type="other" class="uni-row">
                <td><span class="badge badge-primary">۶</span></td>
                <td><strong>Hochschule Aalen</strong><br><span style="font-size: 12px; color: var(--text-dim);">آلن</span></td>
                <td><strong>M.Sc. Applied Computer Science</strong></td>
                <td><span class="badge badge-warning">۱۵۰۰ یورو در ترم</span></td>
                <td>۴۵ دقیقه با قطار</td>
                <td><span class="badge badge-primary">مورد تایید</span></td>
                <td>۱۵ ژوئیه</td>
              </tr>
              <tr data-type="free" class="uni-row">
                <td><span class="badge badge-primary">۷</span></td>
                <td><strong>TH Ingolstadt (THI)</strong><br><span style="font-size: 12px; color: var(--text-dim);">اینگولشتات - بایرن</span></td>
                <td><strong>M.Sc. Computer Science / AI</strong></td>
                <td><span class="badge badge-success">۰ یورو (رایگان)</span></td>
                <td>۷۵ دقیقه</td>
                <td><span class="badge badge-primary">مورد تایید</span></td>
                <td>۱۵ ژوئیه</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE UNIVERSITY DOCUMENTS -->
      <div class="card highlight-blue" style="margin-bottom: 24px;">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل سند دیتابیس دانشگاه‌ها (intelligence/universities_shortlist.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_intelligence_universities_shortlist_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_intelligence_universities_shortlist_md_content">در حال بارگذاری...</div>
        </div>
      </div>

      <div class="card highlight-gold">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل اعتبارسنجی وزارت علوم ایران (intelligence/msrt_accreditation.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_intelligence_msrt_accreditation_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_intelligence_msrt_accreditation_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 3: APPLICATION DOSSIERS WITH DIRECT EMBEDDED DOCUMENTS -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-dossiers">
      
      <div style="display: flex; gap: 12px; margin-bottom: 20px;">
        <button class="btn-action active" id="btnDossierUlmTab" onclick="selectDossierDirect('ulm')">
          🏛️ پرونده کامل Universität Ulm (Cognitive Systems)
        </button>
        <button class="btn-action" id="btnDossierHnuTab" onclick="selectDossierDirect('hnu')">
          🏛️ پرونده کامل Hochschule Neu-Ulm (HNU Digital Transformation)
        </button>
      </div>

      <!-- UNI ULM DOSSIER -->
      <div id="dossier-direct-ulm">
        <div class="card highlight-blue" style="margin-bottom: 24px;">
          <div class="card-header">
            <h3 class="card-title">📝 انگیزه‌نامه کامل دانشگاه اولم (Letter of Motivation - Cognitive Systems)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_applications_uni_ulm_cognitive_systems_motivation_letter_md_content')">📋 کپی انگیزه‌نامه</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content is-english" id="doc_applications_uni_ulm_cognitive_systems_motivation_letter_md_content">در حال بارگذاری...</div>
          </div>
        </div>

        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <h3 class="card-title">📄 رزومه آکادمیک سفارشی دانشگاه اولم (Academic CV - Cognitive Systems)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_applications_uni_ulm_cognitive_systems_cv_customized_md_content')">📋 کپی رزومه</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content is-english" id="doc_applications_uni_ulm_cognitive_systems_cv_customized_md_content">در حال بارگذاری...</div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">📋 چک‌لیست مدارک و ددلاین‌های دانشگاه اولم (checklist.md)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_applications_uni_ulm_cognitive_systems_checklist_md_content')">📋 کپی چک‌لیست</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content" id="doc_applications_uni_ulm_cognitive_systems_checklist_md_content">در حال بارگذاری...</div>
          </div>
        </div>
      </div>

      <!-- HNU DOSSIER -->
      <div id="dossier-direct-hnu" style="display: none;">
        <div class="card highlight-green" style="margin-bottom: 24px;">
          <div class="card-header">
            <h3 class="card-title">📝 انگیزه‌نامه کامل دانشگاه نوی‌اولم (Letter of Motivation - HNU)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_applications_hnu_neu_ulm_motivation_letter_md_content')">📋 کپی انگیزه‌نامه</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content is-english" id="doc_applications_hnu_neu_ulm_motivation_letter_md_content">در حال بارگذاری...</div>
          </div>
        </div>

        <div class="card" style="margin-bottom: 24px;">
          <div class="card-header">
            <h3 class="card-title">📄 رزومه اختصاصی دانشگاه نوی‌اولم (Tailored CV - Digital Transformation)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_applications_hnu_neu_ulm_cv_customized_md_content')">📋 کپی رزومه</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content is-english" id="doc_applications_hnu_neu_ulm_cv_customized_md_content">در حال بارگذاری...</div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">📋 چک‌لیست و راهنمای ثبت‌نام پورتال Primuss دانشگاه HNU (checklist.md)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_applications_hnu_neu_ulm_checklist_md_content')">📋 کپی چک‌لیست</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content" id="doc_applications_hnu_neu_ulm_checklist_md_content">در حال بارگذاری...</div>
          </div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 4: FAMILY BASE IN ULM (WITH DIRECT EMBEDDED COMPLETE DOCUMENT) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-family">
      
      <div class="grid-3" style="margin-bottom: 24px;">
        <div class="card highlight-blue">
          <div class="card-header">
            <h3 class="card-title">۱. حذف احتمالی حساب مسدود</h3>
            <span class="badge badge-primary">§ 68 AufenthG</span>
          </div>
          <p style="font-size: 13px; color: var(--text-muted); line-height: 1.7;">
            با <strong>تعهدنامه رسمی مالی (*Verpflichtungserklärung*)</strong> از اداره اتباع اولم، نیاز به واریز ۱۱,۹۰۴ یورو به حساب مسدود به طور کامل حذف می‌شود!
          </p>
        </div>

        <div class="card highlight-green">
          <div class="card-header">
            <h3 class="card-title">۲. معافیت از شهریه ۱۵۰۰€</h3>
            <span class="badge badge-success">§ 5 LHGebG</span>
          </div>
          <p style="font-size: 13px; color: var(--text-muted); line-height: 1.7;">
            طبق قانون شهریه بادن-وورتمبرگ، در صورت سابقه اقامت و اشتغال ۳ ساله والدین در آلمان، تحصیل در <strong>دانشگاه دولتی اولم کاملاً رایگان (۰ یورو)</strong> خواهد شد.
          </p>
        </div>

        <div class="card highlight-gold">
          <div class="card-header">
            <h3 class="card-title">۳. حل بحران مسکن و ثبت آدرس</h3>
            <span class="badge badge-warning">صرفه‌جویی ۱۰,۰۰۰€</span>
          </div>
          <p style="font-size: 13px; color: var(--text-muted); line-height: 1.7;">
            اسکان تضمین‌شده از روز اول، ثبت فوری آدرس (Anmeldung) ظرف ۲۴ ساعت، و صرفه‌جویی سالانه ۷,۰۰۰ تا ۱۰,۰۰۰ یورو در اجاره‌بها.
          </p>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT -->
      <div class="card highlight-green">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل تحلیل حقوقی مزایای حضور خانواده در اولم (mentorship/ulm_family_advantages.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_mentorship_ulm_family_advantages_md_content')">📋 کپی متن کامل سند</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_mentorship_ulm_family_advantages_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 5: MUSCAT EMBASSY (WITH DIRECT EMBEDDED COMPLETE DOCUMENT) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-muscat">
      
      <div class="card highlight-purple" style="margin-bottom: 24px;">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-1 17.93c-3.95-.49-7-3.85-7-7.93 0-.62.08-1.21.21-1.79L9 15v1c0 1.1.9 2 2 2v1.93zm6.9-2.54c-.26-.81-1-1.39-1.9-1.39h-1v-3c0-.55-.45-1-1-1H8v-2h2c.55 0 1-.45 1-1V7h2c1.1 0 2-.9 2-2v-.41c2.93 1.19 5 4.06 5 7.41 0 2.08-.8 3.97-2.1 5.39z"/></svg>
            راهنمای اختصاصی اقدام ویزای تحصیلی از سفارت آلمان در مسقط (Deutsche Botschaft Maskat)
          </h2>
          <span class="badge badge-accent">نوبت‌دهی ۱ تا ۴ هفته</span>
        </div>
        <p style="font-size: 14px; line-height: 1.8; color: var(--text-muted);">
          داشتن <strong>کارت اقامت عمان (بطاقة مقیم)</strong> بر اساس ماده ۳۶ AufenthV صلاحیت کامل کنسولی به سفارت آلمان در مسقط می‌دهد تا پرونده ویزای ملی تایپ D شما را بدون صف‌های طولانی TLScontact تهران بررسی کند.
        </p>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT -->
      <div class="card highlight-purple">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل راهنمای سفارت آلمان در مسقط (mentorship/oman_muscat_embassy_pathway.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_mentorship_oman_muscat_embassy_pathway_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_mentorship_oman_muscat_embassy_pathway_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 6: MILITARY (WITH DIRECT EMBEDDED COMPLETE DOCUMENT) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-military">
      
      <div class="card highlight-gold" style="margin-bottom: 24px;">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm0 10.99h7c-.53 4.12-3.28 7.79-7 8.94V12H5V6.3l7-3.11v8.8z"/></svg>
            گردش کار نظام وظیفه، سامانه سجاد و چتر نجات کنکور
          </h2>
          <span class="badge badge-warning">ریسک غیبت = صفر</span>
        </div>
        <p style="font-size: 14px; line-height: 1.8; color: var(--text-muted);">
          فرآیند مکانیزه صدور معافیت تحصیلی خارج از کشور، تودیع وثیقه بانکی و نحوه استفاده از ثبت‌نام موقت در کنکور ارشد داخل به عنوان سپر اطمینان فرجه قانونی.
        </p>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT -->
      <div class="card highlight-gold">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل راهنمای نظام وظیفه و سامانه سجاد (mentorship/military_sajjad_guide.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_mentorship_military_sajjad_guide_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_mentorship_military_sajjad_guide_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 7: FINANCE & BLOCKED ACCOUNT (WITH DIRECT EMBEDDED DOCUMENT) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-finance">
      
      <div class="grid-3" style="margin-bottom: 24px;">
        <div class="stat-widget card highlight-blue">
          <div class="stat-label">
            <span>مبلغ مصوب حساب مسدود (Sperrkonto)</span>
            <span class="badge badge-primary">سفارت آلمان</span>
          </div>
          <div class="stat-val"><span>11,904 €</span><span class="sub">سالیانه</span></div>
          <div class="stat-footer"><span>قابل حذف با تعهدنامه مالی خانواده در اولم</span></div>
        </div>
        <div class="stat-widget card highlight-green">
          <div class="stat-label">
            <span>حقوق کار دانشجویی مجاز (Werkstudent)</span>
            <span class="badge badge-success">۱۵ تا ۲۲ € / ساعت</span>
          </div>
          <div class="stat-val"><span>1,200 – 1,700 €</span><span class="sub">درآمد ماهانه</span></div>
          <div class="stat-footer"><span>سقف قانونی: ۱۴۰ روز کاری کامل</span></div>
        </div>
        <div class="stat-widget card highlight-purple">
          <div class="stat-label">
            <span>بیمه دولتی دانشجویی (TK Insurance)</span>
            <span class="badge badge-accent">پوشش ۱۰۰٪</span>
          </div>
          <div class="stat-val"><span>~130 €</span><span class="sub">ماهیانه</span></div>
          <div class="stat-footer"><span>پرداخت از روز اول ترم تحصیلی</span></div>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT -->
      <div class="card highlight-blue">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل راهنمای حساب مسدود و اشتغال دانشجویی (mentorship/blocked_account_visa.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_mentorship_blocked_account_visa_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_mentorship_blocked_account_visa_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 8: TIMELINE (WITH DIRECT EMBEDDED COMPLETE DOCUMENT) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-timeline">
      
      <div class="card highlight-purple" style="margin-bottom: 24px;">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M19 4h-1V2h-2v2H8V2H6v2H5c-1.11 0-1.99.9-1.99 2L3 20c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H5V10h14v10zm0-12H5V6h14v2z"/></svg>
            نقشه راه گام‌به‌گام و فازهای تقویم ۱۰ ماهه مهاجرت تحصیلی
          </h2>
          <span class="badge badge-accent">مسیر مسقط و آلمان</span>
        </div>

        <div class="timeline-steps" style="margin-top: 14px;">
          <div class="timeline-step-item">
            <div class="step-marker" style="border-color: var(--warning);"></div>
            <div class="step-header">
              <span class="step-title">ماه ۱ الی ۲: آماده‌سازی زبان و ترجمه رسمی مدارک</span>
              <span class="badge badge-warning">فاز در حال اجرا</span>
            </div>
            <div class="step-desc">
              • شرکت در آزمون IELTS Academic و کسب نمره ۶.۵+.<br>
              • ترجمه رسمی دانشنامه و ریزنمرات کارشناسی علوم کامپیوتر.<br>
              • کنترل اعتبار ۶ ماهه کارت اقامت عمان و پاسپورت.
            </div>
          </div>
          <div class="timeline-step-item">
            <div class="step-marker"></div>
            <div class="step-header">
              <span class="step-title">ماه ۳ الی ۴: ارسال اپلیکیشن‌ها به HNU و Uni Ulm</span>
            </div>
            <div class="step-desc">
              • بارگذاری پرونده‌ها در پورتال Primuss و Campus Portal.
            </div>
          </div>
          <div class="timeline-step-item">
            <div class="step-marker"></div>
            <div class="step-header">
              <span class="step-title">ماه ۵ الی ۶: دریافت پذیرش، نوبت سفارت مسقط و سجاد</span>
            </div>
            <div class="step-desc">
              • رزرو نوبت در maskat.diplo.de و بارگذاری در سامانه سجاد.
            </div>
          </div>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT -->
      <div class="card highlight-purple">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل تقویم و برنامه‌ریزی ۱۰ ماهه (mentorship/timeline_planner.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_mentorship_timeline_planner_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_mentorship_timeline_planner_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 9: PROFILE & TRANSCRIPTS (WITH DIRECT EMBEDDED DOCUMENTS) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-profile">
      
      <div class="card highlight-blue" style="margin-bottom: 24px;">
        <div class="card-header">
          <h3 class="card-title">📖 تحلیل آکادمیک ریزنمرات و تطبیق ECTS (profile/academic_transcript.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_profile_academic_transcript_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_profile_academic_transcript_md_content">در حال بارگذاری...</div>
        </div>
      </div>

      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <h3 class="card-title">📄 رزومه مستر جامع متقاضی (profile/master_cv_general.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_profile_master_cv_general_md_content')">📋 کپی رزومه</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content is-english" id="doc_profile_master_cv_general_md_content">در حال بارگذاری...</div>
        </div>
      </div>

      <div class="card" style="margin-bottom: 24px;">
        <div class="card-header">
          <h3 class="card-title">📄 سورس لاتک رزومه آکادمیک مستر (profile/master_cv_general.tex)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_profile_master_cv_general_tex_content')">📋 کپی سورس TeX</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content is-code" id="doc_profile_master_cv_general_tex_content">در حال بارگذاری...</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">💾 دیتابیس پروفایل مستر (profile/master_profile.json)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_profile_master_profile_json_content')">📋 کپی JSON</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content is-code" id="doc_profile_master_profile_json_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 10: MENTOR INSIGHTS & STRATEGIC DECISION LOG -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-insights">
      
      <!-- Key Insights Summary Grid -->
      <div class="card highlight-gold" style="margin-bottom: 24px;">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M9 21c0 .55.45 1 1 1h4c.55 0 1-.45 1-1v-1H9v1zm3-19C8.14 2 5 5.14 5 9c0 2.38 1.19 4.47 3 5.74V17c0 .55.45 1 1 1h6c.55 0 1-.45 1-1v-2.26c1.81-1.27 3-3.36 3-5.74 0-3.86-3.14-7-7-7z"/></svg>
            دانشنامه نکات طلایی منتورینگ و تصمیمات راهبردی پرونده
          </h2>
          <span class="badge badge-warning">مرجع دائمی تجربیات</span>
        </div>
        <p style="font-size: 13.5px; color: var(--text-muted); margin-bottom: 16px;">
          این بخش حاوی تجربیات عملی، جزئیات حقوقی سفارت، اصول مصاحبه، راهکارهای مالی و استراتژی‌های فنی است که مستقیماً بر مبنای آخرین به‌روزرسانی‌های پرونده آرین فرنیا تدوین شده است.
        </p>

        <div class="grid-3">
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--primary); font-size: 14px; margin-bottom: 8px;">🇴🇲 برتری حقوقی سفارت مسقط</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              بررسی مستقیم در باجه کنسولی سفارت، عدم وجود سوءظن امنیتی تهران، صف انتظار ۱ تا ۴ هفته‌ای، و صدور ویزا در ۴ تا ۶ هفته با کارت اقامت عمان.
            </p>
          </div>
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--success); font-size: 14px; margin-bottom: 8px;">💰 تعهد مالی رسمی (VE) و معافیت</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              امکان حذف کامل ودیعه ۱۱,۹۰۴ یورویی با برگه Verpflichtungserklärung خانواده در اداره اتباع اولم (هزینه اداری فقط ۲۹€)، و معافیت شهریه ۱۵۰۰€ طبق ماده ۵ قانون LHGebG.
            </p>
          </div>
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--accent); font-size: 14px; margin-bottom: 8px;">🇩🇪 صداقت آکادمیک زبانی</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              درج صریح وضعیت زبانی به صورت <code class="mono">German: None / Planned</code> به جای ادعای صوری مدرک A1، که در فرهنگ آلمان نشانه اصالت، راستی‌آزمایی علمی و شفافیت مطلق است.
            </p>
          </div>
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--warning); font-size: 14px; margin-bottom: 8px;">📈 چارچوب‌بندی مهندسی ترید</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              معرفی پروژه‌های ترید به عنوان مهندسی مالی محاسباتی (Quantitative Finance)، مدیریت بلادرنگ ریسک با MQL5/C++ و پردازش سری‌های زمانی مالی با AsyncIO پایتون.
            </p>
          </div>
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--primary); font-size: 14px; margin-bottom: 8px;">🛡️ پروتکل‌های شبکه و عبور از DPI</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              ارائه پروژه‌های VPN تحت عنوان مهندسی پروتکل‌های لایه انتقال شبکه، سوکت‌های خام لینوکس، الگوریتم‌های بازیابی ARQ در Go و فرگمنت کردن TLS ClientHello.
            </p>
          </div>
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--success); font-size: 14px; margin-bottom: 8px;">🐧 مهارت‌های DevOps و لینوکس</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              ارزش طلایی تسلط بر داکر، سرورهای لینوکس و Nginx در اخذ سریع موقعیت‌های شغلی دانشجویی پردرآمد (Werkstudent با حقوق ۱۷ تا ۲۴ یورو در ساعت) در منطقه اولم.
            </p>
          </div>
          <div class="card" style="background: var(--bg-card);">
            <h4 style="color: var(--warning); font-size: 14px; margin-bottom: 8px;">🗂️ سامانه ۳ سطحی نسخه‌بندی اسناد</h4>
            <p style="font-size: 12.5px; color: var(--text-muted); line-height: 1.7;">
              بایگانی تفکیک‌شده ۳ نسل مدارک (V1 تمرکز اولیه حاکم-سونو، V2 ترید و شبکه، V3 سیستم‌ها و دوآپس فعال) برای بازیابی و مقایسه بدون ریسک بازنویسی.
            </p>
          </div>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT 1: MENTOR INSIGHTS -->
      <div class="card highlight-gold" style="margin-bottom: 24px;">
        <div class="card-header">
          <h3 class="card-title">📖 متن کامل دانشنامه نکات کلیدی و تجربیات منتورینگ (docs/MENTOR_INSIGHTS_AND_TIPS.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_docs_MENTOR_INSIGHTS_AND_TIPS_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_docs_MENTOR_INSIGHTS_AND_TIPS_md_content">در حال بارگذاری...</div>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT 2: CHANGELOG & DECISIONS -->
      <div class="card highlight-purple" style="margin-bottom: 24px;">
        <div class="card-header">
          <h3 class="card-title">📋 متن کامل لاگ تاریخچه تصمیمات و تغییرات پرونده (docs/CHANGELOG_AND_DECISIONS.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_docs_CHANGELOG_AND_DECISIONS_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_docs_CHANGELOG_AND_DECISIONS_md_content">در حال بارگذاری...</div>
        </div>
      </div>

      <!-- DIRECTLY EMBEDDED COMPLETE DOCUMENT 3: VERSION CONTROL & SNAPSHOTS -->
      <div class="card highlight-blue">
        <div class="card-header">
          <h3 class="card-title">🗂️ متن کامل سامانه کنترل نسخه و بایگانی اسناد (docs/VERSION_CONTROL_AND_SNAPSHOTS.md)</h3>
          <button class="btn-action btn-sm" onclick="copyContentById('doc_docs_VERSION_CONTROL_AND_SNAPSHOTS_md_content')">📋 کپی متن کامل</button>
        </div>
        <div class="in-tab-doc-box">
          <div class="in-tab-doc-content" id="doc_docs_VERSION_CONTROL_AND_SNAPSHOTS_md_content">در حال بارگذاری...</div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 11: TOOLS & BAVARIAN CALCULATOR (IN ITS PROPER DEDICATED PLACE) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-tools">
      
      <div class="card highlight-blue" style="margin-bottom: 24px; box-shadow: 0 10px 30px rgba(56, 189, 248, 0.15);">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm-5 14H7v-2h7v2zm3-4H7v-2h10v2zm0-4H7V7h10v2z"/></svg>
            ماشین‌حساب هوشمند و زنده تبدیل معدل به مقیاس آلمانی (فرمول اصلاح‌شده باواریا)
          </h2>
          <span class="badge badge-primary">Modifizierte bayerische Formel</span>
        </div>

        <div class="grid-2" style="margin-top: 10px;">
          
          <div class="calc-container">
            <div class="form-group">
              <label class="form-label">
                <span>معدل کارشناسی در سیستم ایران (از ۲۰.۰۰):</span>
                <span class="en" id="currentGpaDisplay" style="color: var(--primary); font-weight: 800; font-size: 16px;">15.67</span>
              </label>
              <input type="number" id="iranianGpaInput" class="form-input" value="15.67" min="10.0" max="20.0" step="0.01" oninput="calculateBavarianLive()">
              <input type="range" id="iranianGpaSlider" min="10.0" max="20.0" value="15.67" step="0.05" style="margin-top: 14px;" oninput="syncSliderToInput()">
            </div>

            <div style="display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px;">
              <button class="btn-action btn-sm" onclick="setQuickGpa(15.67)">معدل شما (۱۵.۶۷)</button>
              <button class="btn-action btn-sm" onclick="setQuickGpa(16.50)">معدل ۱۶.۵۰</button>
              <button class="btn-action btn-sm" onclick="setQuickGpa(17.00)">معدل ۱۷.۰۰</button>
              <button class="btn-action btn-sm" onclick="setQuickGpa(14.50)">معدل ۱۴.۵۰</button>
            </div>

            <div style="margin-top: 20px; padding: 14px; background: var(--bg-surface); border-radius: 12px; border: 1px solid var(--border-subtle); font-size: 13px; line-height: 1.7; color: var(--text-muted);">
              <strong>فرمول رسمی آموزش عالی آلمان:</strong><br>
              <span class="mono" style="color: var(--primary);">N = 1 + 3 × (20.00 - معدل شما) / (20.00 - 10.00)</span><br>
              در آلمان نمره <strong>۱.۰</strong> بالاترین نمره (بسیار عالی) و نمره <strong>۴.۰</strong> نمره قبولی است.
            </div>
          </div>

          <div style="background: var(--bg-card); border-radius: 16px; padding: 28px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; border: 1px solid var(--border-bright);">
            <div style="font-size: 13.5px; color: var(--text-muted); margin-bottom: 6px;">معدل معادل رسمی آلمان (German Equivalent GPA):</div>
            
            <div style="font-size: 52px; font-weight: 900; color: var(--primary); letter-spacing: -1.5px; margin-bottom: 10px; line-height: 1;" id="germanGpaResult">
              2.30
            </div>
            
            <div style="margin-bottom: 16px;">
              <span class="badge badge-success" id="gradeClassificationBadge" style="font-size: 14px; padding: 6px 18px; font-weight: 700;">
                Gut (خوب / 1.6 - 2.5)
              </span>
            </div>

            <div style="width: 100%; max-width: 380px; margin-bottom: 16px;">
              <div style="display: flex; justify-content: space-between; font-size: 11px; color: var(--text-dim); margin-bottom: 4px;">
                <span>1.0 (Sehr Gut)</span>
                <span>2.5 (NC Cutoff)</span>
                <span>4.0 (Pass)</span>
              </div>
              <div style="width: 100%; height: 10px; background: linear-gradient(90deg, #34d399 0%, #38bdf8 35%, #fbbf24 75%, #f87171 100%); border-radius: 10px; position: relative;">
                <div id="scaleMarker" style="position: absolute; top: -4px; width: 4px; height: 18px; background: #fff; border-radius: 2px; box-shadow: 0 0 8px #fff; left: 43%;"></div>
              </div>
            </div>

            <div id="eligibilityNotice" style="font-size: 13.5px; color: var(--text-muted); line-height: 1.7; padding: 12px; background: rgba(52, 211, 153, 0.08); border-radius: 10px; border: 1px solid rgba(52, 211, 153, 0.25);">
              ✅ <strong>ارزیابی شانس قبولی:</strong> معدل <strong>۲.۳۰</strong> شما شرط ورود اکثر دانشگاه‌های دولتی آلمان برای دوره‌های دارای شرط معدل (NC ≤ 2.5) را احراز می‌کند.
            </div>
          </div>

        </div>
      </div>

      <!-- SCRIPT SOURCE VIEWERS -->
      <div class="grid-2">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">🐍 اسکریپت پایتون محاسبه‌گر باواریا (tools/gpa_bavarian_calc.py)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_tools_gpa_bavarian_calc_py_content')">📋 کپی کد</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content is-code" id="doc_tools_gpa_bavarian_calc_py_content">در حال بارگذاری...</div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">🐍 اسکریپت بازرسی گیت‌هاب (tools/github_inspector.py)</h3>
            <button class="btn-action btn-sm" onclick="copyContentById('doc_tools_github_inspector_py_content')">📋 کپی کد</button>
          </div>
          <div class="in-tab-doc-box">
            <div class="in-tab-doc-content is-code" id="doc_tools_github_inspector_py_content">در حال بارگذاری...</div>
          </div>
        </div>
      </div>

    </section>

    <!-- =================================================================== -->
    <!-- TAB 11: MASTER CENTRAL ARCHIVE & DOCUMENT HUB (ALL 21 FILES) -->
    <!-- =================================================================== -->
    <section class="tab-content" id="tab-doc-hub">
      
      <div class="card highlight-gold" style="margin-bottom: 24px;">
        <div class="card-header">
          <h2 class="card-title">
            <svg viewBox="0 0 24 24"><path d="M18 2H6c-1.1 0-2 .9-2 2v16c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zM6 4h5v8l-2.5-1.5L6 12V4z"/></svg>
            بایگانی مرکزی و مرکز پایش کل مستندات پروژه ({total_docs} فایل کامل)
          </h2>
          <div style="display: flex; gap: 8px;">
            <button class="btn-action btn-sm" onclick="markAllDocumentsRead()">✓ علامت‌گذاری همه به عنوان خوانده‌شده</button>
            <button class="btn-action btn-sm" onclick="resetAllDocumentReadStatus()">🔄 بازنشانی وضعیت مطالعه</button>
          </div>
        </div>

        <div class="grid-3" style="margin-top: 10px; margin-bottom: 14px;">
          <div>
            <div style="font-size: 13px; color: var(--text-muted); margin-bottom: 4px;">پیشرفت مطالعه کل مستندات:</div>
            <div style="font-size: 26px; font-weight: 800; color: var(--warning); display: flex; align-items: baseline; gap: 8px;">
              <span id="readingProgressPercent">0%</span>
              <span class="sub" style="font-size: 13px; font-weight: 500; color: var(--text-muted);">
                (<span id="readCountNum">0</span> از {total_docs} فایل خوانده شده)
              </span>
            </div>
            <div class="progress-bar-container">
              <div class="progress-fill gold" id="readingProgressBar" style="width: 0%;"></div>
            </div>
          </div>

          <div>
            <div style="font-size: 13px; color: var(--text-muted); margin-bottom: 4px;">فایل‌های باقی‌مانده برای بررسی:</div>
            <div style="font-size: 26px; font-weight: 800; color: var(--text-main);" id="unreadCountNum">
              {total_docs} فایل
            </div>
            <div style="font-size: 12px; color: var(--text-dim); margin-top: 8px;">
              شامل تمام فایل‌های md، json، tex و پایتون موجود در مخزن
            </div>
          </div>

          <div>
            <div style="font-size: 13px; color: var(--text-muted); margin-bottom: 4px;">وضعیت ذخیره‌سازی:</div>
            <div style="font-size: 13.5px; font-weight: 700; color: var(--success); display: flex; align-items: center; gap: 6px; margin-top: 4px;">
              <span>✓ پایدار در مرورگر (LocalStorage)</span>
            </div>
            <div style="font-size: 12px; color: var(--text-dim); margin-top: 8px;">
              وضعیت مطالعه اسناد پس از بستن و باز کردن مجدد صفحه باقی می‌ماند.
            </div>
          </div>
        </div>
      </div>

      <div class="doc-hub-layout">
        
        <aside class="doc-sidebar">
          <div class="doc-filter-header">
            <input type="text" id="docSearchInput" class="doc-search-input" placeholder="🔍 فیلتر و جستجو بین تمام {total_docs} سند...">
            <div class="category-pills-row" id="docCatPills">
              <button class="cat-pill active" onclick="filterDocsCategory('all', this)">همه ({total_docs})</button>
              <button class="cat-pill" onclick="filterDocsCategory('unread', this)">خوانده‌نشده‌ها</button>
              <button class="cat-pill" onclick="filterDocsCategory('cat_mentorship', this)">ویزا و خانواده</button>
              <button class="cat-pill" onclick="filterDocsCategory('cat_apps', this)">پرونده‌های اپلای</button>
              <button class="cat-pill" onclick="filterDocsCategory('cat_uni', this)">دانشگاه‌ها</button>
              <button class="cat-pill" onclick="filterDocsCategory('cat_profile', this)">پروفایل و رزومه</button>
              <button class="cat-pill" onclick="filterDocsCategory('cat_tools', this)">ابزارها</button>
            </div>
          </div>

          <div class="doc-items-list" id="docItemsListContainer">
            <!-- Populated via JS -->
          </div>
        </aside>

        <main class="doc-reader-main" id="docReaderMain">
          <div class="reader-header">
            <div class="reader-titles">
              <h2 id="currentDocTitle">عنوان سند</h2>
              <div class="reader-path-row">
                <span class="badge badge-primary" id="currentDocCategory">دسته‌بندی</span>
                <span class="badge badge-warning" id="currentDocStatusBadge">خوانده نشده</span>
                <span class="mono" id="currentDocPath" style="color: var(--text-dim);">path/to/file</span>
              </div>
            </div>

            <div class="reader-actions">
              <button class="btn-action" id="toggleReadBtn" onclick="toggleCurrentDocRead()">
                <span>✓ علامت‌گذاری به عنوان خوانده‌شده</span>
              </button>
              <button class="btn-action" onclick="copyCurrentDocContent()">
                <span>📋 کپی متن سند</span>
              </button>
            </div>
          </div>

          <div class="doc-summary-callout" id="currentDocSummaryBox">
            <strong>خلاصه و اهمیت این سند:</strong> <span id="currentDocSummaryText">...</span>
          </div>

          <div class="reader-content-body" id="currentDocContentBody">
            در حال بارگذاری محتوا...
          </div>

          <div class="reader-footer">
            <button class="btn-action" id="prevDocBtn" onclick="navigateDoc(-1)">
              <span>◀ سند قبلی</span>
            </button>
            <div style="font-size: 12.5px; color: var(--text-dim);" id="docNavCounterText">
              سند ۱ از {total_docs}
            </div>
            <button class="btn-action" id="nextDocBtn" onclick="navigateDoc(1)">
              <span>سند بعدی ▶</span>
            </button>
          </div>
        </main>

      </div>

    </section>

  </div>

  <div id="toast-notification">
    <svg width="20" height="20" viewBox="0 0 24 24" fill="var(--success)"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z"/></svg>
    <span id="toastMessage">متن با موفقیت کپی شد!</span>
  </div>

  <script>
    const ALL_DOCUMENTS = {docs_json_str};
    const DOCS_STORAGE_KEY = 'arian_farnia_read_docs_v1';
    let currentDocIndex = 0;
    let activeFilterCategory = 'all';

    // Populate In-Tab embedded documents
    function populateInTabDocuments() {{
      ALL_DOCUMENTS.forEach(doc => {{
        const targetId = doc.id + "_content";
        const targetElem = document.getElementById(targetId);
        if (targetElem) {{
          targetElem.innerText = doc.content;
        }}
      }});
    }}

    function fallbackCopy(text) {{
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      try {{
        document.execCommand('copy');
        showToast("متن سند با موفقیت در کلیپ‌بورد کپی شد!");
      }} catch (e) {{
        showToast("خطا در کپی متن سند");
      }}
      document.body.removeChild(ta);
    }}

    function copyContentById(elemId) {{
      const elem = document.getElementById(elemId);
      if (!elem) return;
      const text = elem.innerText || elem.textContent;
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text).then(() => {{
          showToast("متن سند با موفقیت در کلیپ‌بورد کپی شد!");
        }}).catch(() => fallbackCopy(text));
      }} else {{
        fallbackCopy(text);
      }}
    }}

    function selectDossierDirect(uni) {{
      const ulmBox = document.getElementById('dossier-direct-ulm');
      const hnuBox = document.getElementById('dossier-direct-hnu');
      const btnUlm = document.getElementById('btnDossierUlmTab');
      const btnHnu = document.getElementById('btnDossierHnuTab');

      if (uni === 'ulm') {{
        if (ulmBox) ulmBox.style.display = 'block';
        if (hnuBox) hnuBox.style.display = 'none';
        if (btnUlm) btnUlm.classList.add('active');
        if (btnHnu) btnHnu.classList.remove('active');
      }} else {{
        if (ulmBox) ulmBox.style.display = 'none';
        if (hnuBox) hnuBox.style.display = 'block';
        if (btnHnu) btnHnu.classList.add('active');
        if (btnUlm) btnUlm.classList.remove('active');
      }}
    }}

    function getReadDocumentsMap() {{
      try {{ return JSON.parse(localStorage.getItem(DOCS_STORAGE_KEY)) || {{}}; }} catch (e) {{ return {{}}; }}
    }}
    function saveReadDocumentsMap(map) {{
      try {{ localStorage.setItem(DOCS_STORAGE_KEY, JSON.stringify(map)); }} catch (e) {{}}
    }}

    function renderDocSidebar() {{
      const container = document.getElementById('docItemsListContainer');
      if (!container) return;
      const searchInput = document.getElementById('docSearchInput');
      const searchQuery = searchInput ? (searchInput.value || '').toLowerCase().trim() : '';
      const readMap = getReadDocumentsMap();
      container.innerHTML = '';

      let visibleCount = 0;
      ALL_DOCUMENTS.forEach((doc, idx) => {{
        const isRead = !!readMap[doc.id];
        if (activeFilterCategory === 'unread' && isRead) return;
        if (activeFilterCategory !== 'all' && activeFilterCategory !== 'unread' && doc.category_id !== activeFilterCategory) return;

        if (searchQuery) {{
          const matchTitle = doc.title.toLowerCase().includes(searchQuery);
          const matchPath = doc.filePath.toLowerCase().includes(searchQuery);
          const matchContent = doc.content.toLowerCase().includes(searchQuery);
          if (!matchTitle && !matchPath && !matchContent) return;
        }}

        visibleCount++;
        const itemEl = document.createElement('div');
        itemEl.className = 'doc-card-nav' + (idx === currentDocIndex ? ' active' : '');
        itemEl.onclick = () => selectDocumentByIndex(idx);
        itemEl.innerHTML = `
          <div class="doc-card-top">
            <span class="badge badge-primary" style="font-size: 10px;">${{doc.badge}}</span>
            <span class="read-status-badge ${{isRead ? 'read' : 'unread'}}">
              ${{isRead ? '✓ خوانده شده' : '○ خوانده نشده'}}
            </span>
          </div>
          <div class="doc-card-title">${{doc.title}}</div>
          <div class="doc-card-meta">
            <span>⏱️ ${{doc.readTime}}</span>
            <span>•</span>
            <span class="mono">${{doc.filePath}}</span>
          </div>
        `;
        container.appendChild(itemEl);
      }});

      if (visibleCount === 0) {{
        container.innerHTML = '<div style="padding: 20px; text-align: center; color: var(--text-dim); font-size: 13px;">هیچ سندی با این فیلتر یافت نشد.</div>';
      }}
      updateReadingStats();
    }}

    function selectDocumentByIndex(index) {{
      if (index < 0 || index >= ALL_DOCUMENTS.length) return;
      currentDocIndex = index;
      const doc = ALL_DOCUMENTS[index];
      const readMap = getReadDocumentsMap();
      const isRead = !!readMap[doc.id];

      const elTitle = document.getElementById('currentDocTitle');
      if (elTitle) elTitle.innerText = doc.title;
      const elCat = document.getElementById('currentDocCategory');
      if (elCat) elCat.innerText = doc.category;
      const elPath = document.getElementById('currentDocPath');
      if (elPath) elPath.innerText = doc.filePath;
      const elSum = document.getElementById('currentDocSummaryText');
      if (elSum) elSum.innerText = doc.summary;
      
      const statusBadge = document.getElementById('currentDocStatusBadge');
      if (statusBadge) {{
        statusBadge.className = isRead ? 'badge badge-success' : 'badge badge-warning';
        statusBadge.innerText = isRead ? '✓ خوانده شده' : '○ خوانده نشده';
      }}

      const toggleBtn = document.getElementById('toggleReadBtn');
      if (toggleBtn) {{
        toggleBtn.innerHTML = isRead ? 
          '<span>✕ علامت‌گذاری به عنوان خوانده‌نشده</span>' : 
          '<span>✓ علامت‌گذاری به عنوان خوانده‌شده</span>';
      }}

      const contentEl = document.getElementById('currentDocContentBody');
      if (contentEl) {{
        contentEl.innerText = doc.content;
        contentEl.className = 'reader-content-body';
        if (doc.filePath.endsWith('.py') || doc.filePath.endsWith('.json') || doc.filePath.endsWith('.tex') || doc.filePath.endsWith('.example')) {{
          contentEl.classList.add('is-code');
        }} else if (doc.filePath.includes('motivation_letter') || doc.filePath.includes('cv_customized') || doc.filePath.includes('master_cv')) {{
          contentEl.classList.add('is-english');
        }}
      }}

      const counterText = document.getElementById('docNavCounterText');
      if (counterText) counterText.innerText = `سند ${{index + 1}} از ${{ALL_DOCUMENTS.length}}`;
      renderDocSidebar();
    }}

    function navigateDoc(dir) {{
      const nextIdx = currentDocIndex + dir;
      if (nextIdx >= 0 && nextIdx < ALL_DOCUMENTS.length) {{
        selectDocumentByIndex(nextIdx);
        const reader = document.getElementById('docReaderMain');
        if (reader) reader.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
      }}
    }}

    function toggleCurrentDocRead() {{
      const doc = ALL_DOCUMENTS[currentDocIndex];
      const readMap = getReadDocumentsMap();
      const currentlyRead = !!readMap[doc.id];
      readMap[doc.id] = !currentlyRead;
      saveReadDocumentsMap(readMap);
      showToast(!currentlyRead ? `سند به عنوان خوانده‌شده ثبت شد.` : `سند به عنوان خوانده‌نشده علامت خورد.`);
      selectDocumentByIndex(currentDocIndex);
    }}

    function markAllDocumentsRead() {{
      const readMap = {{}};
      ALL_DOCUMENTS.forEach(d => readMap[d.id] = true);
      saveReadDocumentsMap(readMap);
      showToast("تمامی اسناد به عنوان خوانده‌شده علامت خوردند!");
      selectDocumentByIndex(currentDocIndex);
    }}

    function resetAllDocumentReadStatus() {{
      if (confirm("آیا از بازنشانی وضعیت مطالعه فایل‌ها اطمینان دارید؟")) {{
        try {{ localStorage.removeItem(DOCS_STORAGE_KEY); }} catch(e) {{}}
        showToast("وضعیت مطالعه اسناد بازنشانی شد.");
        selectDocumentByIndex(currentDocIndex);
      }}
    }}

    function updateReadingStats() {{
      const readMap = getReadDocumentsMap();
      let readCount = 0;
      ALL_DOCUMENTS.forEach(d => {{ if (readMap[d.id]) readCount++; }});
      const total = ALL_DOCUMENTS.length;
      const unread = total - readCount;
      const percent = Math.round((readCount / total) * 100);

      const percentEl = document.getElementById('readingProgressPercent');
      if (percentEl) percentEl.innerText = percent + "%";
      const readNum = document.getElementById('readCountNum');
      if (readNum) readNum.innerText = readCount;
      const unreadNum = document.getElementById('unreadCountNum');
      if (unreadNum) unreadNum.innerText = unread + " فایل";
      const bar = document.getElementById('readingProgressBar');
      if (bar) bar.style.width = percent + "%";

      const sumEl = document.getElementById('headerDocsReadSummary');
      if (sumEl) sumEl.innerText = `${{readCount}} از ${{total}} سند خوانده شده`;
      const navBadge = document.getElementById('navDocsBadge');
      if (navBadge) navBadge.innerText = `${{readCount}}/${{total}} خوانده شده`;
      
      const overviewStat = document.getElementById('overviewReadStat');
      if (overviewStat) overviewStat.innerText = readCount;
      const overviewProg = document.getElementById('overviewDocsProgress');
      if (overviewProg) overviewProg.style.width = percent + "%";
    }}

    function filterDocsCategory(catId, btnElem) {{
      activeFilterCategory = catId;
      document.querySelectorAll('#docCatPills .cat-pill').forEach(b => b.classList.remove('active'));
      if (btnElem) btnElem.classList.add('active');
      renderDocSidebar();
    }}

    function copyCurrentDocContent() {{
      const text = ALL_DOCUMENTS[currentDocIndex].content;
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text).then(() => {{
          showToast("متن کامل سند کپی شد!");
        }}).catch(() => fallbackCopy(text));
      }} else {{
        fallbackCopy(text);
      }}
    }}

    // Tab Navigation
    function switchTab(targetTabId) {{
      const tabButtons = document.querySelectorAll('.tab-btn');
      const tabContents = document.querySelectorAll('.tab-content');
      tabButtons.forEach(btn => {{
        if (btn.getAttribute('data-tab') === targetTabId) btn.classList.add('active');
        else btn.classList.remove('active');
      }});
      tabContents.forEach(content => {{
        if (content.id === targetTabId) content.classList.add('active');
        else content.classList.remove('active');
      }});
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }}

    // Bavarian Calculator in Tab-Tools
    function calculateBavarianLive() {{
      const input = document.getElementById('iranianGpaInput');
      const slider = document.getElementById('iranianGpaSlider');
      if (!input || !slider) return;
      let val = parseFloat(input.value);
      if (isNaN(val)) val = 15.67;
      if (val < 10) val = 10;
      if (val > 20) val = 20;

      slider.value = val;
      const gpaDisp = document.getElementById('currentGpaDisplay');
      if (gpaDisp) gpaDisp.innerText = val.toFixed(2);

      const nMax = 20.0;
      const nMin = 10.0;
      const germanGrade = 1.0 + 3.0 * ((nMax - val) / (nMax - nMin));
      const rounded = germanGrade.toFixed(2);

      const resEl = document.getElementById('germanGpaResult');
      if (resEl) resEl.innerText = rounded;
      const badge = document.getElementById('gradeClassificationBadge');
      const notice = document.getElementById('eligibilityNotice');
      const scaleMarker = document.getElementById('scaleMarker');

      if (scaleMarker) {{
        let markerPosPercent = ((germanGrade - 1.0) / 3.0) * 100;
        if (markerPosPercent < 0) markerPosPercent = 0;
        if (markerPosPercent > 100) markerPosPercent = 100;
        scaleMarker.style.left = markerPosPercent + "%";
      }}

      if (badge && notice) {{
        if (germanGrade <= 1.5) {{
          badge.innerText = "Sehr Gut (بسیار عالی / 1.0 - 1.5)";
          badge.className = "badge badge-success";
          notice.innerHTML = `🌟 <strong>وضعیت فوق‌العاده:</strong> نمره آلمانی <strong>${{rounded}}</strong> شما در بالاترین رده رقابتی پذیرش قرار دارد.`;
        }} else if (germanGrade <= 2.5) {{
          badge.innerText = "Gut (خوب / 1.6 - 2.5)";
          badge.className = "badge badge-success";
          notice.innerHTML = `✅ <strong>احراز کامل شرط معدل:</strong> نمره آلمانی <strong>${{rounded}}</strong> شرط استاندارد اکثر دانشگاه‌های دولتی آلمان (NC ≤ 2.5) را احراز می‌کند.`;
        }} else if (germanGrade <= 3.5) {{
          badge.innerText = "Befriedigend (رضایت‌بخش / 2.6 - 3.5)";
          badge.className = "badge badge-warning";
          notice.innerHTML = `⚠️ <strong>حاشیه رقابتی متوسط:</strong> نمره آلمانی <strong>${{rounded}}</strong> بهتر است برای دوره‌های NC-Frei هدف‌گذاری شود.`;
        }} else {{
          badge.innerText = "Ausreichend (3.6 - 4.0)";
          badge.className = "badge badge-danger";
          notice.innerHTML = `❌ <strong>نمره لب‌مرز:</strong> نمره آلمانی <strong>${{rounded}}</strong> ممکن است نیاز به بررسی تکمیلی داشته باشد.`;
        }}
      }}
    }}

    function syncSliderToInput() {{
      const input = document.getElementById('iranianGpaInput');
      const slider = document.getElementById('iranianGpaSlider');
      if (input && slider) {{
        input.value = slider.value;
        calculateBavarianLive();
      }}
    }}

    function setQuickGpa(val) {{
      const input = document.getElementById('iranianGpaInput');
      if (input) {{
        input.value = val;
        calculateBavarianLive();
      }}
    }}

    function filterUniversities(filterType, btnElem) {{
      document.querySelectorAll('#tab-universities .btn-action').forEach(b => b.classList.remove('active'));
      if (btnElem) btnElem.classList.add('active');
      document.querySelectorAll('.uni-row').forEach(row => {{
        const rowType = row.getAttribute('data-type') || '';
        if (filterType === 'all') row.style.display = '';
        else if (filterType === 'free') row.style.display = rowType.includes('free') ? '' : 'none';
        else if (filterType === 'top') row.style.display = rowType.includes('top') ? '' : 'none';
      }});
    }}

    function showToast(msg) {{
      const toast = document.getElementById('toast-notification');
      if (!toast) return;
      const toastMsg = document.getElementById('toastMessage');
      if (toastMsg) toastMsg.innerText = msg;
      toast.classList.add('show');
      setTimeout(() => toast.classList.remove('show'), 2600);
    }}

    // Expose all functions to window for global button access
    window.switchTab = switchTab;
    window.copyContentById = copyContentById;
    window.selectDossierDirect = selectDossierDirect;
    window.selectDocumentByIndex = selectDocumentByIndex;
    window.navigateDoc = navigateDoc;
    window.toggleCurrentDocRead = toggleCurrentDocRead;
    window.markAllDocumentsRead = markAllDocumentsRead;
    window.resetAllDocumentReadStatus = resetAllDocumentReadStatus;
    window.filterDocsCategory = filterDocsCategory;
    window.copyCurrentDocContent = copyCurrentDocContent;
    window.filterUniversities = filterUniversities;
    window.setQuickGpa = setQuickGpa;
    window.calculateBavarianLive = calculateBavarianLive;
    window.syncSliderToInput = syncSliderToInput;

    function setupEventListeners() {{
      const tabButtons = document.querySelectorAll('.tab-btn');
      tabButtons.forEach(btn => {{
        btn.addEventListener('click', (e) => {{
          e.preventDefault();
          switchTab(btn.getAttribute('data-tab'));
        }});
      }});

      const docSearch = document.getElementById('docSearchInput');
      if (docSearch) docSearch.addEventListener('input', () => renderDocSidebar());

      const globalSearch = document.getElementById('globalSearchInput');
      if (globalSearch) {{
        globalSearch.addEventListener('input', function(e) {{
          const q = e.target.value.toLowerCase().trim();
          if (!q) return;
          switchTab('tab-doc-hub');
          if (docSearch) {{
            docSearch.value = q;
            renderDocSidebar();
          }}
        }});
      }}

      const themeBtn = document.getElementById('themeToggleBtn');
      let isDark = true;
      if (themeBtn) {{
        themeBtn.addEventListener('click', () => {{
          isDark = !isDark;
          if (isDark) document.documentElement.removeAttribute('data-theme');
          else document.documentElement.setAttribute('data-theme', 'light');
          showToast(isDark ? "حالت دارک فعال شد" : "حالت لایت فعال شد");
        }});
      }}
    }}

    function initDashboard() {{
      setupEventListeners();
      populateInTabDocuments();
      renderDocSidebar();
      selectDocumentByIndex(0);
      calculateBavarianLive();
    }}

    if (document.readyState === 'loading') {{
      document.addEventListener('DOMContentLoaded', initDashboard);
    }} else {{
      initDashboard();
    }}
  </script>
</body>
</html>
"""
    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Successfully generated clean dashboard: {OUTPUT_HTML} with {len(documents)} documents.")

def main():
    docs = scan_all_files()
    print(f"Scanned {len(docs)} project files.")
    generate_dashboard_html(docs)

if __name__ == "__main__":
    main()
