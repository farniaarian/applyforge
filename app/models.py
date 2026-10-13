from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="user")  # 'admin' یا 'user'
    credits = Column(Integer, default=1)  # ۱ اعتبار هدیه تست یا لایسنس
    created_at = Column(DateTime, default=datetime.utcnow)

    dossiers = relationship("Dossier", back_populates="owner", cascade="all, delete-orphan")
    redeemed_licenses = relationship("LicenseKey", back_populates="redeemed_by")


class LicenseKey(Base):
    __tablename__ = "license_keys"

    id = Column(Integer, primary_key=True, index=True)
    key_code = Column(String(100), unique=True, index=True, nullable=False)
    credits_granted = Column(Integer, default=1)
    is_redeemed = Column(Boolean, default=False)
    redeemed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    redeemed_at = Column(DateTime, nullable=True)

    redeemed_by = relationship("User", back_populates="redeemed_licenses")


class SystemSettings(Base):
    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    ai_base_url = Column(String(255), default="https://api.9router.com/v1")
    ai_api_key = Column(String(255), default="")
    ai_model = Column(String(100), default="google/gemini-2.0-flash-exp:free")
    site_title = Column(String(100), default="ApplyForge SaaS")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Dossier(Base):
    __tablename__ = "dossiers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), nullable=False)
    target_country = Column(String(100), nullable=False)
    target_city = Column(String(100), nullable=False)
    target_field = Column(String(150), nullable=False)
    degree_sought = Column(String(100), default="Master of Science (M.Sc.)")
    
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    step_progress = Column(String(255), default="در انتظار شروع تحلیل...")
    error_message = Column(Text, nullable=True)

    raw_input_json = Column(Text, nullable=False)
    result_json = Column(Text, nullable=True)
    storage_dir = Column(String(500), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="dossiers")
