from fastapi import FastAPI
from core.database import engine, Base
from core.config import APP_NAME, APP_VERSION
from routers import auth, inventory, shipments
from models import user, product, shipment

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=APP_NAME,
    description="نظام هندسي متكامل لإدارة سلاسل الإمداد والتخزين الذكي",
    version=APP_VERSION,
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication & RBAC"])
app.include_router(inventory.router, prefix="/api/inventory", tags=["Inventory Workflow"])
app.include_router(shipments.router, prefix="/api/shipments", tags=["Logistics & Tracking"])


@app.get("/")
def read_root():
    return {"message": "مرحبًا بك في نظام هندسة البرمجيات التطبيقي - FreshSupply Core"}
