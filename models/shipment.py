from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from core.database import Base
import datetime


class ShipmentModel(Base):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String, unique=True, index=True, nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    origin = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    status = Column(String, nullable=False, default="RECEIVED")
    temperature = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
