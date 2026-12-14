import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.product import ProductModel
from schemas.product_schema import ProductCreate


class InventoryService:
    @staticmethod
    def register_product(db: Session, product_data: ProductCreate):
        existing = db.query(ProductModel).filter(ProductModel.sku == product_data.sku).first()
        if existing:
            raise HTTPException(status_code=400, detail="المنتج بهذا الرمز مسجل مسبقًا في النظام.")

        db_product = ProductModel(
            sku=product_data.sku,
            name=product_data.name,
            category=product_data.category,
            quantity=product_data.quantity,
            max_temperature=product_data.max_temperature,
            expiry_date=product_data.expiry_date,
        )
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        return db_product

    @staticmethod
    def audit_storage_conditions(db: Session, product_id: int, current_temp: float):
        product = db.query(ProductModel).filter(ProductModel.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="المنتج غير موجود.")
        if current_temp > product.max_temperature:
            return {
                "status": "ALERT",
                "message": f"تحذير هندسي: تجاوزت درجة الحرارة الحد المسموح للمنتج {product.name}! ",
                "current_temp": current_temp,
                "max_allowed": product.max_temperature,
            }
        return {
            "status": "NORMAL",
            "message": "حالة التخزين مطابقة للمعايير القياسية.",
            "current_temp": current_temp,
        }

    @staticmethod
    def generate_spoilage_report(db: Session):
        now = datetime.datetime.utcnow()
        expired = []
        for product in db.query(ProductModel).all():
            expiry = product.expiry_date
            if expiry.tzinfo is not None:
                expiry = expiry.replace(tzinfo=None)
            if expiry <= now:
                expired.append({
                    "product_id": product.id,
                    "sku": product.sku,
                    "name": product.name,
                    "reason": "انتهاء تاريخ الصلاحية",
                    "expiry_date": expiry.isoformat(),
                })
        return {"count": len(expired), "spoiled_products": expired}
