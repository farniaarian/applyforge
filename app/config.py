import os
from pathlib import Path
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی از فایل .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# مسیرهای ذخیره‌سازی داده‌ها
STORAGE_DIR = BASE_DIR / "storage"
DOSSIERS_DIR = STORAGE_DIR / "dossiers"
DB_PATH = STORAGE_DIR / "app.db"

STORAGE_DIR.mkdir(parents=True, exist_ok=True)
DOSSIERS_DIR.mkdir(parents=True, exist_ok=True)

# تنظیمات امنیتی و نشست
SECRET_KEY = os.getenv("SECRET_KEY", "applyforge-super-secret-production-key-2026-xyz-change-in-prod")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 14  # ۱۴ روز اعتبار نشست

# پایگاه داده
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

# تنظیمات پیش‌فرض هوش مصنوعی (۹router / opencode / openrouter)
DEFAULT_AI_BASE_URL = os.getenv("DEFAULT_AI_BASE_URL", "https://api.9router.com/v1")
DEFAULT_AI_API_KEY = os.getenv("DEFAULT_AI_API_KEY", "")
DEFAULT_AI_MODEL = os.getenv("DEFAULT_AI_MODEL", "google/gemini-2.0-flash-exp:free")

# حساب کاربری پیش‌فرض مدیر (Admin)
ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@applyforge.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "AdminPass@2026")
