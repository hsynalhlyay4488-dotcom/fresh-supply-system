import datetime
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.database import Base, get_db
from main import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def create_product(sku="SHIP-001", quantity=20):
    return client.post(
        "/api/inventory/products",
        headers={"X-User-Role": "manager"},
        json={
            "sku": sku,
            "name": "Test Product",
            "category": "Fresh",
            "quantity": quantity,
            "max_temperature": 6,
            "expiry_date": (datetime.datetime.utcnow() + datetime.timedelta(days=30)).isoformat(),
        },
    ).json()


def test_create_shipment_success():
    product = create_product()
    response = client.post(
        "/api/shipments/",
        headers={"X-User-Role": "worker"},
        json={
            "tracking_number": "TRACK-001",
            "product_id": product["id"],
            "origin": "Warehouse A",
            "destination": "Store B",
            "quantity": 5,
            "temperature": 4,
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "RECEIVED"


def test_shipment_quantity_cannot_exceed_stock():
    product = create_product(sku="SHIP-002", quantity=2)
    response = client.post(
        "/api/shipments/",
        headers={"X-User-Role": "worker"},
        json={
            "tracking_number": "TRACK-002",
            "product_id": product["id"],
            "origin": "Warehouse A",
            "destination": "Store B",
            "quantity": 3,
        },
    )
    assert response.status_code == 400
    assert "المخزون" in response.json()["detail"]


def test_update_shipment_status():
    product = create_product(sku="SHIP-003", quantity=10)
    shipment = client.post(
        "/api/shipments/",
        headers={"X-User-Role": "worker"},
        json={
            "tracking_number": "TRACK-003",
            "product_id": product["id"],
            "origin": "Warehouse A",
            "destination": "Store B",
            "quantity": 2,
        },
    ).json()
    response = client.patch(
        f"/api/shipments/{shipment['id']}/status",
        headers={"X-User-Role": "manager"},
        json={"status": "IN_TRANSIT", "temperature": 5},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "IN_TRANSIT"
