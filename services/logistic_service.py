from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.product import ProductModel
from models.shipment import ShipmentModel
from schemas.shipment_schema import ShipmentCreate, ShipmentStatusUpdate


VALID_STATUSES = {"RECEIVED", "IN_TRANSIT", "DELIVERED", "DAMAGED", "CANCELLED"}


class LogisticService:
    @staticmethod
    def create_shipment(db: Session, data: ShipmentCreate):
        product = db.query(ProductModel).filter(ProductModel.id == data.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="المنتج غير موجود.")
        if data.quantity > product.quantity:
            raise HTTPException(status_code=400, detail="الكمية المطلوبة أكبر من المخزون المتاح.")
        existing = db.query(ShipmentModel).filter(
            ShipmentModel.tracking_number == data.tracking_number
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="رقم تتبع الشحنة مسجل مسبقًا.")
        if data.temperature is not None and data.temperature > product.max_temperature:
            raise HTTPException(
                status_code=400,
                detail="درجة حرارة الشحنة تتجاوز الحد المسموح للمنتج.",
            )

        shipment_values = data.model_dump() if hasattr(data, "model_dump") else data.dict()
        shipment = ShipmentModel(**shipment_values, status="RECEIVED")
        product.quantity -= data.quantity
        db.add(shipment)
        db.commit()
        db.refresh(shipment)
        return shipment

    @staticmethod
    def get_shipment(db: Session, shipment_id: int):
        shipment = db.query(ShipmentModel).filter(ShipmentModel.id == shipment_id).first()
        if not shipment:
            raise HTTPException(status_code=404, detail="الشحنة غير موجودة.")
        return shipment

    @staticmethod
    def update_status(db: Session, shipment_id: int, data: ShipmentStatusUpdate):
        shipment = LogisticService.get_shipment(db, shipment_id)
        status_value = data.status.upper()
        if status_value not in VALID_STATUSES:
            raise HTTPException(status_code=400, detail="حالة الشحنة غير صالحة.")
        shipment.status = status_value
        if data.temperature is not None:
            shipment.temperature = data.temperature
        db.commit()
        db.refresh(shipment)
        return shipment
