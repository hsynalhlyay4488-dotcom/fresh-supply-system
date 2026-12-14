from sqlalchemy import Column, Integer, String, DateTime
from core.database import Base
import datetime


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="worker")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
