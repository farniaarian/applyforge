import secrets
import string
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from app.models import LicenseKey, User

def generate_license_code() -> str:
    alphabet = string.ascii_uppercase + string.digits
    # حذف کاراکترهای مشابه و مبهم مثل O و 0 و I و 1
    safe_chars = [c for c in alphabet if c not in ("O", "0", "I", "1")]
    part1 = "".join(secrets.choice(safe_chars) for _ in range(4))
    part2 = "".join(secrets.choice(safe_chars) for _ in range(4))
    part3 = "".join(secrets.choice(safe_chars) for _ in range(4))
    return f"FORGE-{part1}-{part2}-{part3}"

def create_license_keys(db: Session, count: int = 1, credits_per_key: int = 1) -> List[LicenseKey]:
    keys = []
    for _ in range(count):
        code = generate_license_code()
        # اطمینان از یکتا بودن کد
        while db.query(LicenseKey).filter(LicenseKey.key_code == code).first() is not None:
            code = generate_license_code()
        
        license_obj = LicenseKey(
            key_code=code,
            credits_granted=credits_per_key,
            is_redeemed=False
        )
        db.add(license_obj)
        keys.append(license_obj)
    db.commit()
    for k in keys:
        db.refresh(k)
    return keys

def redeem_license(db: Session, user: User, key_code: str) -> dict:
    key_code_clean = key_code.strip().upper()
    license_obj = db.query(LicenseKey).filter(LicenseKey.key_code == key_code_clean).first()
    
    if not license_obj:
        return {"success": False, "message": "کد لایسنس وارد شده وجود ندارد و نامعتبر است."}
    
    if license_obj.is_redeemed:
        return {"success": False, "message": "این کد لایسنس قبلاً استفاده شده و منقضی است."}
    
    # اعمال اعتبار به حساب کاربر
    credits_added = license_obj.credits_granted
    user.credits += credits_added
    license_obj.is_redeemed = True
    license_obj.redeemed_by_user_id = user.id
    license_obj.redeemed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(user)
    
    return {
        "success": True,
        "message": f"کد لایسنس با موفقیت فعال شد! {credits_added} اعتبار پرونده به حساب شما افزوده شد.",
        "new_balance": user.credits
    }
