# سامانه کنترل نسخه و بایگانی اسناد (Version Control & Document Snapshots)

این سند راهنمای رسمی سیستم نگهداری و نسخه‌بندی کلیه رزومه‌ها، انگیزه‌نامه‌ها و مدارک تولیدشده برای اپلای آرین فرنیا است. طبق اصل تضمین یکپارچگی داده‌ها، هیچ نسخه‌ای بازنویسی یا حذف نمی‌شود و تمامی نسخه‌ها برای مقایسه یا بازیابی سریع در دسترس هستند.

---

## ۱. ساختار دایرکتوری‌های نسخه‌بندی (Archive Directory Tree)

```
joyful-bohr/
├── profile/
│   ├── master_cv_general.md                  # نسخه فعال و نهایی (Active Latest - V3)
│   ├── master_cv_general.tex                 # نسخه فعال و نهایی LaTeX (Active Latest - V3)
│   └── versions/                             # آرشیو نسخه‌های رزومه جامع
│       ├── v1_initial_hakim_sono/            # نسخه ۱: پایه اولیه با تمرکز بر حاکم-سونو و دروس آکادمیک
│       │   ├── master_cv_general.md
│       │   └── master_cv_general.tex
│       ├── v2_trading_network/               # نسخه ۲: ادغام پروژه‌های ترید، شبکه و اصلاح زبان آلمانی
│       │   ├── master_cv_general.md
│       │   └── master_cv_general.tex
│       └── v3_systems_devops_current/        # نسخه ۳: ارتقای زیرساخت سرور، لینوکس، داکر و ۴ ستون مهندسی
│           ├── master_cv_general.md
│           └── master_cv_general.tex
│
├── applications/
│   ├── hnu-neu-ulm/
│   │   ├── cv_customized.md                  # نسخه فعال HNU (Active Latest - V3)
│   │   ├── motivation_letter.md              # نسخه فعال انگیزه‌نامه HNU (Active Latest - V3)
│   │   └── versions/                         # آرشیو نسخه‌های HNU
│   │       ├── v1_initial/
│   │       ├── v2_trading_network/
│   │       └── v3_systems_devops_current/
│   │
│   └── uni-ulm-cognitive-systems/
│       ├── cv_customized.md                  # نسخه فعال Uni Ulm (Active Latest - V3)
│       ├── motivation_letter.md              # نسخه فعال انگیزه‌نامه Uni Ulm (Active Latest - V3)
│       └── versions/                         # آرشیو نسخه‌های Uni Ulm
│           ├── v1_initial/
│           ├── v2_trading_network/
│           └── v3_systems_devops_current/
```

---

## ۲. مشخصات و تفاوت‌های نسخه‌ها (Version Comparison & Timeline)

### نسخه ۱ (V1 - Initial Hakim-Sono Focus)
* **تاریخ ایجاد:** ۲۰۲۶-۱۰-۰۹
* **محتوا و ویژگی‌ها:**
  * تمرکز اولیه بر پروژه پردازش تصویر پزشکی سونوگرافی (**Hakim-Sono** با لوکاس-کاناده و SVD).
  * پروژه‌های عمومی دانشگاهی (پروژه ماشین لرنینگ، حل مسائل الگوریتمی کوئرا، پایگاه داده).
  * پروتکل پایه تانلینگ MasterDnsVPN.
  * وضعیت زبان آلمانی: برچسب اولیه A1 در حال پیشرفت.
* **فایل‌ها در آرشیو:**
  * رزومه مادر: [profile/versions/v1_initial_hakim_sono/master_cv_general.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/profile/versions/v1_initial_hakim_sono/master_cv_general.md)
  * نسخه لاتک: [profile/versions/v1_initial_hakim_sono/master_cv_general.tex](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/profile/versions/v1_initial_hakim_sono/master_cv_general.tex)
  * رزومه HNU: [applications/hnu-neu-ulm/versions/v1_initial/cv_customized.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/hnu-neu-ulm/versions/v1_initial/cv_customized.md)
  * انگیزه‌نامه HNU: [applications/hnu-neu-ulm/versions/v1_initial/motivation_letter.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/hnu-neu-ulm/versions/v1_initial/motivation_letter.md)
  * رزومه دانشگاه اولم: [applications/uni-ulm-cognitive-systems/versions/v1_initial/cv_customized.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/uni-ulm-cognitive-systems/versions/v1_initial/cv_customized.md)
  * انگیزه‌نامه دانشگاه اولم: [applications/uni-ulm-cognitive-systems/versions/v1_initial/motivation_letter.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/uni-ulm-cognitive-systems/motivation_letter.md)

---

### نسخه ۲ (V2 - Quantitative Trading & Network Security Focus)
* **تاریخ ایجاد:** ۲۰۲۶-۱۰-۱۰
* **تغییرات نسبت به V1:**
  * **اکتشاف و ادغام پروژه‌های کمی و مالی:** اکسپرت ادوایزر متاتریدر ۵ (`SpeedRiskManager_MT5` با MQL5/C++) و ربات اسکنر فارکس (`Trade Observatory Bot` با AsyncIO پایتون و داکر).
  * **پروژه‌های سطح پایین امنیت و شبکه:** ابزار دستکاری پکت و دور زدن فیلترینگ عمیق (`SNI-Spoofing` با Scapy و WinDivert).
  * **اصلاح ۱۰۰٪ زبان آلمانی:** حذف هرگونه ادعای A1 و جایگزینی با وضعیت واقعی `German: None / Planned` جهت رعایت راستی‌آزمایی علمی.
* **فایل‌ها در آرشیو:**
  * رزومه مادر: [profile/versions/v2_trading_network/master_cv_general.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/profile/versions/v2_trading_network/master_cv_general.md)
  * نسخه لاتک: [profile/versions/v2_trading_network/master_cv_general.tex](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/profile/versions/v2_trading_network/master_cv_general.tex)
  * رزومه HNU: [applications/hnu-neu-ulm/versions/v2_trading_network/cv_customized.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/hnu-neu-ulm/versions/v2_trading_network/cv_customized.md)
  * انگیزه‌نامه HNU: [applications/hnu-neu-ulm/versions/v2_trading_network/motivation_letter.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/hnu-neu-ulm/versions/v2_trading_network/motivation_letter.md)
  * رزومه دانشگاه اولم: [applications/uni-ulm-cognitive-systems/versions/v2_trading_network/cv_customized.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/uni-ulm-cognitive-systems/versions/v2_trading_network/cv_customized.md)
  * انگیزه‌نامه دانشگاه اولم: [applications/uni-ulm-cognitive-systems/versions/v2_trading_network/motivation_letter.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/uni-ulm-cognitive-systems/versions/v2_trading_network/motivation_letter.md)

---

### نسخه ۳ (V3 - Systems, Linux, Virtualization & DevOps Architecture - CURRENT ACTIVE)
* **تاریخ ایجاد:** ۲۰۲۶-۱۰-۱۰
* **تغییرات نسبت به V2:**
  * **تمرکززدایی از پروژه سونوگرافی:** ارتقای مهارت‌های زیرساخت سرور و لینوکس به عنوان ستون اول مهندسی متقاضی.
  * **پروژه شاخص سیستم‌ها در صدر:** اضافه شدن پروژه `Production Server Infrastructure, Virtualization & Docker Orchestration` (پروویژنینگ چندمستاجره Bash در `/opt/stores/`، استک‌های Docker Compose، پروکسی Nginx، و تیونینگ شبکه در کرنل با BBR).
  * **بازنویسی عنوان شغلی و تجربیات:** تبدیل به **Systems & DevOps Engineer / Backend Developer**.
  * **تفکیک مهارت‌های فنی:** قرارگیری دسته‌بندی‌های اختصاصی `Linux & Server Administration` و `Virtualization & Containerization` در صدر مهارت‌ها.
  * **انگیزه‌نامه‌ها:** اتصال عمیق بین زیرساخت کانتینری و پردازش داده‌ها در پلتفرم‌های مدرن.
* **فایل‌ها در آرشیو:**
  * رزومه مادر: [profile/versions/v3_systems_devops_current/master_cv_general.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/profile/versions/v3_systems_devops_current/master_cv_general.md)
  * نسخه لاتک: [profile/versions/v3_systems_devops_current/master_cv_general.tex](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/profile/versions/v3_systems_devops_current/master_cv_general.tex)
  * رزومه HNU: [applications/hnu-neu-ulm/versions/v3_systems_devops_current/cv_customized.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/hnu-neu-ulm/versions/v3_systems_devops_current/cv_customized.md)
  * انگیزه‌نامه HNU: [applications/hnu-neu-ulm/versions/v3_systems_devops_current/motivation_letter.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/hnu-neu-ulm/versions/v3_systems_devops_current/motivation_letter.md)
  * رزومه دانشگاه اولم: [applications/uni-ulm-cognitive-systems/versions/v3_systems_devops_current/cv_customized.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/uni-ulm-cognitive-systems/versions/v3_systems_devops_current/cv_customized.md)
  * انگیزه‌نامه دانشگاه اولم: [applications/uni-ulm-cognitive-systems/versions/v3_systems_devops_current/motivation_letter.md](file:///Users/arianfarnia/Documents/antigravity/joyful-bohr/applications/uni-ulm-cognitive-systems/versions/v3_systems_devops_current/motivation_letter.md)

---

## ۳. سیاست بازگشت به نسخه‌های قبلی (Rollback Policy)

اگر در آینده برای موقعیت خاصی (مثلاً یک آزمایشگاه تحقیقاتی پزشکی) نیاز به رزومه‌ای با تمرکز صرف بر بینایی ماشین (مشابه V1 یا V2) داشتید، می‌توانید مستقیماً فایل نسخه مربوطه را از پوشه `versions/` کپی کرده یا با استفاده از ابزار نسخه‌بندی جایگزین نمایید بدون آنکه نسخه V3 دستخوش تغییر شود.
