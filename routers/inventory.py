from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db
from schemas.product_schema import ProductCreate, ProductResponse
from services.inventory_service import InventoryService

router = APIRouter()


def require_role(role: str | None = Header(default=None, alias="X-User-Role")):
    if role not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail="غير مصرح. مطلوب دور admin أو manager.")


@router.post("/products", response_model=ProductResponse)
def register_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    _role: None = Depends(require_role),
):
    return InventoryService.register_product(db, product_data)


@router.get("/temperature-audit/{product_id}")
def audit_temperature(product_id: int, current_temp: float, db: Session = Depends(get_db)):
    return InventoryService.audit_storage_conditions(db, product_id, current_temp)


@router.get("/spoilage-report")
def spoilage_report(db: Session = Depends(get_db)):
    return InventoryService.generate_spoilage_report(db)
