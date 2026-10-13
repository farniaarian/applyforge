# Graph Report - joyful-bohr  (2026-10-14)

## Corpus Check
- 60 files · ~109,499 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .tex 4, (none) 2, .example 1)

## Summary
- 523 nodes · 879 edges · 44 communities (42 shown, 2 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 79 edges (avg confidence: 0.94)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8a169f49`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- دانشنامه نکات کلیدی و تجربیات منتورینگ اپلای آلمان (Mentor Insights & Expert Tips)
- تقویم زمانی دو مسیره مهاجرت تحصیلی (Dual-Track Master Timeline)
- Academic & Professional Curriculum Vitae (Lebenslauf)
- Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)
- راهنمای به‌روز ویزای دانشجویی آلمان، حساب مسدود و گزینه‌های سفارت (تهران و مسقط)
- تحلیل آکادمیک ریزنمرات و تطبیق شرایط تحصیلی (Academic Transcript & ECTS Analysis)
- اعتبارسنجی دانشگاه‌های آلمان در وزارت علوم ایران (MSRT) و تسهیلات نظام وظیفه
- تحلیل تفصیلی گزینه‌های اول و دوم
- راهنمای جامع معافیت تحصیلی خارج از کشور و فرآیند سامانه سجاد
- راهنمای اختصاصی اقدام ویزای تحصیلی آلمان از سفارت آلمان در مسقط (عمان)
- gpa_bavarian_calc.py
- چک‌لیست و راهنمای اپلای دانشگاه نوی‌اولم (HNU Application Checklist)
- Letter of Motivation (Motivationsschreiben)
- Letter of Motivation (Motivationsschreiben)
- چک‌لیست و راهنمای اپلای دانشگاه اولم (Uni Ulm Application Checklist)
- SELECTED TECHNICAL PROJECTS
- تحلیل جامع و استراتژیک استقرار خانواده در شهر اولم (Ulm)
- dashboard_sync.py
- time
- فهرست رویدادها و تصمیمات کلیدی (Chronological Decision Log)
- SELECTED TECHNICAL PROJECTS
- پایگاه دانش و سیستم پرونده اپلای تحصیلی آلمان (Germany Study Application Suite)
- SELECTED TECHNICAL PROJECTS
- CURRICULUM VITAE (Lebenslauf)
- Academic & Professional Curriculum Vitae (Lebenslauf)
- Academic & Professional Curriculum Vitae (Lebenslauf)
- Academic & Professional Curriculum Vitae (Lebenslauf)
- Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)
- Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)
- Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)
- Letter of Motivation (Motivationsschreiben)
- Letter of Motivation (Motivationsschreiben)
- Letter of Motivation (Motivationsschreiben)
- Letter of Motivation (Motivationsschreiben)
- Letter of Motivation (Motivationsschreiben)
- Letter of Motivation (Motivationsschreiben)
- سامانه کنترل نسخه و بایگانی اسناد (Version Control & Document Snapshots)
- api_routes.py
- orchestrator.py
- test_applyforge.py
- Dossier
- app/__init__.py
- calculate_destination_gpa
- get_current_user

## God Nodes (most connected - your core abstractions)
1. `User` - 41 edges
2. `AIService` - 23 edges
3. `SystemSettings` - 20 edges
4. `ImmigrationUpdate` - 17 edges
5. `seed_default_regulations_if_empty()` - 17 edges
6. `Dossier` - 16 edges
7. `run_sentinel_scan()` - 16 edges
8. `process_dossier_pipeline()` - 16 edges
9. `calculate_destination_gpa()` - 13 edges
10. `hash_password()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `setup_test_db()` --uses--> `User`  [INFERRED]
  tests/test_applyforge.py → app/models.py
- `test_full_dossier_pipeline_end_to_end()` --uses--> `User`  [INFERRED]
  tests/test_applyforge.py → app/models.py
- `setup_test_db()` --uses--> `User`  [INFERRED]
  tests/test_sentinel_agent.py → app/models.py
- `test_geolegal_agent_with_sentinel_intel()` --uses--> `AIService`  [INFERRED]
  tests/test_sentinel_agent.py → app/services/ai_service.py
- `test_run_sentinel_scan_mock()` --uses--> `AIService`  [INFERRED]
  tests/test_sentinel_agent.py → app/services/ai_service.py

## Import Cycles
- None detected.

## Communities (44 total, 2 thin omitted)

### Community 0 - "دانشنامه نکات کلیدی و تجربیات منتورینگ اپلای آلمان (Mentor Insights & Expert Tips)"
Cohesion: 0.09
Nodes (21): دانشنامه نکات کلیدی و تجربیات منتورینگ اپلای آلمان (Mentor Insights & Expert Tips), ۱. نکات طلایی سفارت و ویزا (Embassy & Visa Insights), ۱.۱. برگ برنده سفارت مسقط در برابر تهران, ۱.۲. جزئیات فرم ملی VIDEX و مصاحبه, ۲. نکات طلایی تمکن مالی و حساب مسدود (Financial & Sperrkonto Tips), ۲.۱. معجزه تعهدنامه رسمی مالی (Verpflichtungserklärung), ۲.۲. افزایش مبلغ به ۱۱,۹۰۴ یورو, ۳. نکات طلایی شهریه و قوانین ایالت‌های بایرن و بادن-وورتمبرگ (+13 more)

### Community 1 - "تقویم زمانی دو مسیره مهاجرت تحصیلی (Dual-Track Master Timeline)"
Cohesion: 0.33
Nodes (5): تقویم زمانی دو مسیره مهاجرت تحصیلی (Dual-Track Master Timeline), ۱. مقایسه جامع دو پلن اجرایی, ۲. تقویم اجرایی پلن اصلی (Plan A: مسیر فوق‌سریع ۵ الی ۶ ماهه), ۳. تقویم اجرایی پلن پشتیبان (Plan B: مسیر جامع ۱۰ ماهه), ۴. استراتژی هم‌پوشانی و انتقالی (Smart Transition Strategy)

### Community 2 - "Academic & Professional Curriculum Vitae (Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic & Professional Curriculum Vitae (Lebenslauf), EDUCATION, LANGUAGE PROFICIENCY, PERSONAL PROFILE, PROFESSIONAL EXPERIENCE, SELECTED TECHNICAL PROJECTS, TECHNICAL SKILLS

### Community 3 - "Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf), ACADEMIC PROFILE, EDUCATION, LANGUAGE PROFICIENCY, PROFESSIONAL SOFTWARE EXPERIENCE, RESEARCH & ADVANCED TECHNICAL PROJECTS, TECHNICAL & RESEARCH SKILLS

### Community 4 - "راهنمای به‌روز ویزای دانشجویی آلمان، حساب مسدود و گزینه‌های سفارت (تهران و مسقط)"
Cohesion: 0.25
Nodes (7): راهنمای به‌روز ویزای دانشجویی آلمان، حساب مسدود و گزینه‌های سفارت (تهران و مسقط), مسیر ۱: اقدام از سفارت آلمان در مسقط (مسیر پیشنهادی و طلایی), مسیر ۲: اقدام از کارگزار TLScontact در تهران, ۱. آخرین رقم تمکن مالی و حساب مسدود (Sperrkonto Amount), ۲. مقایسه دو مسیر اقدام برای ویزا: مسقط (عمان) در برابر تهران (ایران), ۳. بیمه درمانی دانشجویی (Krankenversicherung), ۴. اشتغال دانشجویی بر اساس آخرین قانون مهاجرت (Fachkräfteeinwanderungsgesetz)

### Community 5 - "تحلیل آکادمیک ریزنمرات و تطبیق شرایط تحصیلی (Academic Transcript & ECTS Analysis)"
Cohesion: 0.25
Nodes (7): تحلیل آکادمیک ریزنمرات و تطبیق شرایط تحصیلی (Academic Transcript & ECTS Analysis), طبقه‌بندی رسمی مقیاس نمرات در آلمان:, محاسبه گام‌به‌گام:, ۱. محاسبه معدل در مقیاس آلمانی (فرمول اصلاح‌شده باواریا - Bavarian Formula), ۲. وضعیت اعتبار دانشگاه در سامانه رسمی Anabin (آلمان), ۳. ماتریس تطبیق درسی (Fachbindung & ECTS Breakdown), ۴. استراتژی تقویت نقاط قوت و جبران کسری‌ها

### Community 6 - "اعتبارسنجی دانشگاه‌های آلمان در وزارت علوم ایران (MSRT) و تسهیلات نظام وظیفه"
Cohesion: 0.29
Nodes (6): اعتبارسنجی دانشگاه‌های آلمان در وزارت علوم ایران (MSRT) و تسهیلات نظام وظیفه, وضعیت دانشگاه‌های انتخابی ما:, ۱. دسته‌بندی دانشگاه‌های هدف در اداره کل امور دانش‌آموختگان, ۲. گردش کار اخذ معافیت تحصیلی خارج از کشور (سامانه سجاد), ۳. مبلغ و نوع وثیقه نظام وظیفه برای ادامه تحصیل در خارج, ۴. مزیت استراتژیک قبولی ارشد در ایران (چتر نجات)

### Community 7 - "تحلیل تفصیلی گزینه‌های اول و دوم"
Cohesion: 0.29
Nodes (6): تحلیل تفصیلی گزینه‌های اول و دوم, جدول مقایسه‌ای دوره‌های منتخب (Shortlist Overview), سبد دوره‌های کارشناسی ارشد انگلیسی‌زبان (منطقه اولم و دانشگاه‌های همجوار), ۱. اولویت اول: دانشگاه نوی‌اولم (Hochschule Neu-Ulm - HNU), ۲. اولویت دوم: دانشگاه اولم (Universität Ulm - Uni Ulm), ۳. اولویت سوم: دانشگاه آوکسبورگ (Universität Augsburg)

### Community 8 - "راهنمای جامع معافیت تحصیلی خارج از کشور و فرآیند سامانه سجاد"
Cohesion: 0.29
Nodes (6): راهنمای جامع معافیت تحصیلی خارج از کشور و فرآیند سامانه سجاد, مدارک لازم برای آپلود در سامانه سجاد:, ۱. شرایط اولیه قانونی برای صدور معافیت تحصیلی خارج از کشور, ۲. مراحل گام‌به‌گام در سامانه سجاد (portal.saorg.ir), ۳. نحوه تودیع وثیقه نظام وظیفه, ۴. اهرم نجات کنکور ارشد داخل کشور (استراتژی ایمن‌سازی فرجه)

### Community 9 - "راهنمای اختصاصی اقدام ویزای تحصیلی آلمان از سفارت آلمان در مسقط (عمان)"
Cohesion: 0.29
Nodes (6): راهنمای اختصاصی اقدام ویزای تحصیلی آلمان از سفارت آلمان در مسقط (عمان), ۱. مبنای حقوقی صلاحیت سفارت آلمان در مسقط (Jurisdiction), ۲. مقایسه استراتژیک: سفارت آلمان در مسقط در برابر تهران, ۳. مدارک اختصاصی مورد نیاز برای روز مصاحبه در مسقط, ۴. مراحل گام‌به‌گام اقدام در مسقط, ۵. نشانی و اطلاعات تماس سفارت آلمان در مسقط

### Community 10 - "gpa_bavarian_calc.py"
Cohesion: 0.47
Nodes (5): sys, calculate_bavarian_gpa(), classify_german_grade(), main(), Bavarian Formula GPA Calculator for German University Admissions Calculates…

### Community 11 - "چک‌لیست و راهنمای اپلای دانشگاه نوی‌اولم (HNU Application Checklist)"
Cohesion: 0.40
Nodes (4): چک‌لیست و راهنمای اپلای دانشگاه نوی‌اولم (HNU Application Checklist), ۱. مدارک مورد نیاز (Application Dossier), ۲. زمان‌بندی و پورتال ثبت‌نام, ۳. هزینه‌ها و مزایای اقتصادی

### Community 12 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Foundation & Practical Engineering Mindset, Letter of Motivation (Motivationsschreiben), Professional Goals & Integration, Why Hochschule Neu-Ulm?

### Community 13 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Preparation & Applied Computer Vision Research, Career Vision & Integration, Letter of Motivation (Motivationsschreiben), Why Cognitive Systems at Universität Ulm?

### Community 14 - "چک‌لیست و راهنمای اپلای دانشگاه اولم (Uni Ulm Application Checklist)"
Cohesion: 0.50
Nodes (3): چک‌لیست و راهنمای اپلای دانشگاه اولم (Uni Ulm Application Checklist), ۱. مدارک مورد نیاز (Application Dossier), ۲. ددلاین‌ها و نکات تقویمی

### Community 15 - "SELECTED TECHNICAL PROJECTS"
Cohesion: 0.10
Nodes (20): Academic Machine Learning & Predictive Modeling Suite, Algorithmic Problem Solving & Competitive Programming, Bachelor of Science in Computer Science (B.Sc.), CURRICULUM VITAE (Lebenslauf), Database & Information Management Systems, EDUCATION, Hakim-Sono: Real-Time Medical Ultrasound Kinematics & Motion Tracking Pipeline, LANGUAGE PROFICIENCY (+12 more)

### Community 16 - "تحلیل جامع و استراتژیک استقرار خانواده در شهر اولم (Ulm)"
Cohesion: 0.22
Nodes (8): الف) نقطه قوت بزرگ در منطق اپلای (Plausibility):, ب) نکته باریک مصاحبه ویزا (جلوگیری از شائبه الحاق به خانواده):, تحلیل جامع و استراتژیک استقرار خانواده در شهر اولم (Ulm), ۱. تاثیر مالی فوق‌العاده: حذف احتمالی حساب مسدود (Verpflichtungserklärung), ۲. معافیت از شهریه ۱۵۰۰ یورویی دانشگاه‌های بادن-وورتمبرگ (LHGebG), ۳. حل بزرگ‌ترین بحران دانشجویان خارجی: بحران مسکن و ثبت آدرس (Wohnungsnot & Anmeldung), ۴. تاثیر بر پرونده ویزا و انگیزه‌نامه (Visa Justification & Strategy), ۵. چک‌لیست اقدامات بر اساس شرایط خانواده

### Community 17 - "dashboard_sync.py"
Cohesion: 0.15
Nodes (15): dotenv, os, re, extract_title_and_summary(), generate_dashboard_html(), get_file_category(), main(), Dynamic Dashboard Auto-Synchronizer for Arian Farnia's Master's Dossier… (+7 more)

### Community 19 - "فهرست رویدادها و تصمیمات کلیدی (Chronological Decision Log)"
Cohesion: 0.15
Nodes (12): [2026-10-10] — تصمیم استراتژیک ۱: انتخاب معماری دو مسیره (Dual-Track Architecture), [2026-10-10] — تصمیم استراتژیک ۱۰: استقرار سامانه دائمی کنترل نسخه و بایگانی اسناد قبلی (Snapshot Versioning System), [2026-10-10] — تصمیم استراتژیک ۲: بهره‌برداری از اقامت عمان و سفارت آلمان در مسقط, [2026-10-10] — تصمیم استراتژیک ۳: به‌روزرسانی ضوابط ویزا در تهران و سقف حساب مسدود, [2026-10-10] — تصمیم استراتژیک ۴: تلفیق امتیاز استقرار خانواده در شهر اولم (Ulm), [2026-10-10] — تصمیم استراتژیک ۵: استخراج پروژه فنی Hakim-Sono و تدوین رزومه جنرال, [2026-10-10] — تصمیم استراتژیک ۶: اولویت‌بندی دانشگاه HNU نوی‌اولم به دلیل شهریه رایگان, [2026-10-10] — تصمیم استراتژیک ۷: اکتشاف عمیق گیت‌هاب و ادغام پروژه‌های کمی، مالی، ترید و شبکه‌های پیشرفته (+4 more)

### Community 20 - "SELECTED TECHNICAL PROJECTS"
Cohesion: 0.10
Nodes (20): Academic Machine Learning & Predictive Modeling Suite, Algorithmic Problem Solving & Competitive Programming, Bachelor of Science in Computer Science (B.Sc.), CURRICULUM VITAE (Lebenslauf), Database & Information Management Systems, EDUCATION, Hakim-Sono: Real-Time Medical Ultrasound Kinematics & Motion Tracking Pipeline, LANGUAGE PROFICIENCY (+12 more)

### Community 21 - "پایگاه دانش و سیستم پرونده اپلای تحصیلی آلمان (Germany Study Application Suite)"
Cohesion: 0.40
Nodes (4): 💡 برگ‌های برنده تثبیت‌شده در پرونده, 🧭 نقشه جامع پرونده و مستندات (Master System Navigation), پایگاه دانش و سیستم پرونده اپلای تحصیلی آلمان (Germany Study Application Suite), ⚡ چکیده استراتژی دو مسیره (Dual-Track Summary)

### Community 22 - "SELECTED TECHNICAL PROJECTS"
Cohesion: 0.10
Nodes (19): Academic Machine Learning & Predictive Modeling Suite, Algorithmic Problem Solving & Competitive Programming, Bachelor of Science in Computer Science (B.Sc.), CURRICULUM VITAE (Lebenslauf), Database & Information Management Systems, EDUCATION, Hakim-Sono: Real-Time Medical Ultrasound Kinematics & Motion Tracking Pipeline, LANGUAGE PROFICIENCY (+11 more)

### Community 23 - "CURRICULUM VITAE (Lebenslauf)"
Cohesion: 0.12
Nodes (15): Academic Machine Learning & Predictive Modeling Suite, Algorithmic Problem Solving & Competitive Programming, Bachelor of Science in Computer Science (B.Sc.), CURRICULUM VITAE (Lebenslauf), Database & Information Management Systems, EDUCATION, Hakim-Sono: Real-Time Medical Ultrasound Kinematics & Motion Tracking Pipeline, LANGUAGE PROFICIENCY (+7 more)

### Community 24 - "Academic & Professional Curriculum Vitae (Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic & Professional Curriculum Vitae (Lebenslauf), EDUCATION, LANGUAGE PROFICIENCY, PERSONAL PROFILE, PROFESSIONAL EXPERIENCE, SELECTED TECHNICAL PROJECTS, TECHNICAL SKILLS

### Community 25 - "Academic & Professional Curriculum Vitae (Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic & Professional Curriculum Vitae (Lebenslauf), EDUCATION, LANGUAGE PROFICIENCY, PERSONAL PROFILE, PROFESSIONAL EXPERIENCE, SELECTED TECHNICAL PROJECTS, TECHNICAL SKILLS

### Community 26 - "Academic & Professional Curriculum Vitae (Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic & Professional Curriculum Vitae (Lebenslauf), EDUCATION, LANGUAGE PROFICIENCY, PERSONAL PROFILE, PROFESSIONAL EXPERIENCE, SELECTED TECHNICAL PROJECTS, TECHNICAL SKILLS

### Community 27 - "Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf), ACADEMIC PROFILE, EDUCATION, LANGUAGE PROFICIENCY, PROFESSIONAL SOFTWARE EXPERIENCE, RESEARCH & ADVANCED TECHNICAL PROJECTS, TECHNICAL & RESEARCH SKILLS

### Community 28 - "Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf), ACADEMIC PROFILE, EDUCATION, LANGUAGE PROFICIENCY, PROFESSIONAL SOFTWARE EXPERIENCE, RESEARCH & ADVANCED TECHNICAL PROJECTS, TECHNICAL & RESEARCH SKILLS

### Community 29 - "Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf)"
Cohesion: 0.25
Nodes (7): Academic Curriculum Vitae (Wissenschaftlicher Lebenslauf), ACADEMIC PROFILE, EDUCATION, LANGUAGE PROFICIENCY, PROFESSIONAL SOFTWARE EXPERIENCE, RESEARCH & ADVANCED TECHNICAL PROJECTS, TECHNICAL & RESEARCH SKILLS

### Community 30 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Foundation & Practical Engineering Mindset, Letter of Motivation (Motivationsschreiben), Professional Goals & Integration, Why Hochschule Neu-Ulm?

### Community 31 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Foundation & Practical Engineering Mindset, Letter of Motivation (Motivationsschreiben), Professional Goals & Integration, Why Hochschule Neu-Ulm?

### Community 32 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Foundation & Practical Engineering Mindset, Letter of Motivation (Motivationsschreiben), Professional Goals & Integration, Why Hochschule Neu-Ulm?

### Community 33 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Preparation & Applied Computer Vision Research, Career Vision & Integration, Letter of Motivation (Motivationsschreiben), Why Cognitive Systems at Universität Ulm?

### Community 34 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Preparation & Applied Computer Vision Research, Career Vision & Integration, Letter of Motivation (Motivationsschreiben), Why Cognitive Systems at Universität Ulm?

### Community 35 - "Letter of Motivation (Motivationsschreiben)"
Cohesion: 0.40
Nodes (4): Academic Preparation & Applied Computer Vision Research, Career Vision & Integration, Letter of Motivation (Motivationsschreiben), Why Cognitive Systems at Universität Ulm?

### Community 36 - "سامانه کنترل نسخه و بایگانی اسناد (Version Control & Document Snapshots)"
Cohesion: 0.25
Nodes (7): سامانه کنترل نسخه و بایگانی اسناد (Version Control & Document Snapshots), نسخه ۱ (V1 - Initial Hakim-Sono Focus), نسخه ۲ (V2 - Quantitative Trading & Network Security Focus), نسخه ۳ (V3 - Systems, Linux, Virtualization & DevOps Architecture - CURRENT ACTIVE), ۱. ساختار دایرکتوری‌های نسخه‌بندی (Archive Directory Tree), ۲. مشخصات و تفاوت‌های نسخه‌ها (Version Comparison & Timeline), ۳. سیاست بازگشت به نسخه‌های قبلی (Rollback Policy)

### Community 37 - "api_routes.py"
Cohesion: 0.11
Nodes (44): create_access_token(), verify_password(), User, admin_create_or_edit_update(), admin_delete_update(), admin_generate_licenses(), admin_get_stats(), admin_list_licenses() (+36 more)

### Community 38 - "orchestrator.py"
Cohesion: 0.09
Nodes (34): Any, Academic & University Matchmaking Agent تطبیق هوشمند رشته و نمرات متقاضی با…, run_academic_agent(), Any, GeoLegal & Immigration Intelligence Agent تحلیل تخصصی قوانین شهریه، اقامت،…, run_geolegal_agent(), Multi-Agent Universal Architecture Package, Any (+26 more)

### Community 39 - "test_applyforge.py"
Cohesion: 0.07
Nodes (61): get_current_admin(), hash_password(), get_db(), daily_sentinel_scheduler(), lifespan(), ApplyForge SaaS - Main Application Entrypoint, برنامه‌ریزی خودکار اجرای روزانه رادار هوشمند قوانین راس ساعت ۰۹:۰۰ صبح (به وقت…, ImmigrationUpdate (+53 more)

### Community 40 - "Dossier"
Cohesion: 0.23
Nodes (15): Dossier, admin_panel(), create_wizard(), dossier_dashboard_view(), dossier_detail(), index(), login_page(), get (+7 more)

### Community 42 - "calculate_destination_gpa"
Cohesion: 0.13
Nodes (15): calculate_bavarian_gpa(), Backward Compatibility Wrapper for Grading Service, calculate_destination_gpa(), Any, تبدیل نمره متقاضی بر اساس کشور مقصد, تست نمره‌دهی برای مقصد آلمان, تست نمره‌دهی برای مقصد آمریکا و کانادا, تست نمره‌دهی برای مقصد بریتانیا (+7 more)

### Community 43 - "get_current_user"
Cohesion: 0.70
Nodes (5): get_current_user(), get_optional_user(), get_token_from_request(), Request, Session

## Knowledge Gaps
- **205 isolated node(s):** `🧭 نقشه جامع پرونده و مستندات (Master System Navigation)`, `⚡ چکیده استراتژی دو مسیره (Dual-Track Summary)`, `💡 برگ‌های برنده تثبیت‌شده در پرونده`, `۱. مدارک مورد نیاز (Application Dossier)`, `۲. زمان‌بندی و پورتال ثبت‌نام` (+200 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 315 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `User` connect `api_routes.py` to `Dossier`, `get_current_user`, `test_applyforge.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Why does `AIService` connect `orchestrator.py` to `api_routes.py`, `test_applyforge.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Why does `process_dossier_pipeline()` connect `orchestrator.py` to `Dossier`, `calculate_destination_gpa`, `api_routes.py`, `test_applyforge.py`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 31 inferred relationships involving `User` (e.g. with `get_current_admin()` and `get_current_user()`) actually correct?**
  _`User` has 31 INFERRED edges - model-reasoned connections that need verification._
- **Are the 8 inferred relationships involving `AIService` (e.g. with `admin_trigger_sentinel_scan()` and `run_academic_agent()`) actually correct?**
  _`AIService` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `SystemSettings` (e.g. with `daily_sentinel_scheduler()` and `lifespan()`) actually correct?**
  _`SystemSettings` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `ImmigrationUpdate` (e.g. with `admin_create_or_edit_update()` and `admin_delete_update()`) actually correct?**
  _`ImmigrationUpdate` has 9 INFERRED edges - model-reasoned connections that need verification._