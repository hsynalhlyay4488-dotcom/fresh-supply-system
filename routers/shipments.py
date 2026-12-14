from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db
from schemas.shipment_schema import ShipmentCreate, ShipmentStatusUpdate, ShipmentResponse
from services.logistic_service import LogisticService

router = APIRouter()


def require_role(role: str | None = Header(default=None, alias="X-User-Role")):
    if role not in {"admin", "manager", "worker"}:
        raise HTTPException(status_code=403, detail="غير مصرح بهذه العملية.")


@router.post("/", response_model=ShipmentResponse)
def create_shipment(
    data: ShipmentCreate,
    db: Session = Depends(get_db),
    _role: None = Depends(require_role),
):
    return LogisticService.create_shipment(db, data)


@router.get("/{shipment_id}", response_model=ShipmentResponse)
def get_shipment(shipment_id: int, db: Session = Depends(get_db)):
    return LogisticService.get_shipment(db, shipment_id)


@router.patch("/{shipment_id}/status", response_model=ShipmentResponse)
def update_status(
    shipment_id: int,
    data: ShipmentStatusUpdate,
    db: Session = Depends(get_db),
    _role: None = Depends(require_role),
):
    return LogisticService.update_status(db, shipment_id, data)
