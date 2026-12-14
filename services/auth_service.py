import hashlib
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from core.config import VALID_ROLES
from models.user import UserModel
from schemas.user_schema import UserCreate, UserLogin


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class AuthService:
    @staticmethod
    def register(db: Session, user_data: UserCreate):
        if user_data.role not in VALID_ROLES:
            raise HTTPException(status_code=400, detail="الدور غير صالح.")
        existing = db.query(UserModel).filter(UserModel.username == user_data.username).first()
        if existing:
            raise HTTPException(status_code=400, detail="اسم المستخدم مسجل مسبقًا.")
        user = UserModel(
            username=user_data.username,
            password_hash=hash_password(user_data.password),
            role=user_data.role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, login_data: UserLogin):
        user = db.query(UserModel).filter(UserModel.username == login_data.username).first()
        if not user or user.password_hash != hash_password(login_data.password):
            raise HTTPException(status_code=401, detail="اسم المستخدم أو كلمة المرور غير صحيحة.")
        return {"message": "تم تسجيل الدخول بنجاح.", "role": user.role, "username": user.username}
