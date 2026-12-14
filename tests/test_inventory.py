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


def test_register_product_success():
    response = client.post(
        "/api/inventory/products",
        headers={"X-User-Role": "manager"},
        json={
            "sku": "MILK-001",
            "name": "Fresh Milk",
            "category": "Dairy",
            "quantity": 20,
            "max_temperature": 5,
            "expiry_date": (datetime.datetime.utcnow() + datetime.timedelta(days=30)).isoformat(),
        },
    )
    assert response.status_code == 200
    assert response.json()["sku"] == "MILK-001"


def test_duplicate_sku_is_rejected():
    response = client.post(
        "/api/inventory/products",
        headers={"X-User-Role": "admin"},
        json={
            "sku": "MILK-001",
            "name": "Duplicate Milk",
            "category": "Dairy",
            "quantity": 10,
            "max_temperature": 5,
            "expiry_date": (datetime.datetime.utcnow() + datetime.timedelta(days=30)).isoformat(),
        },
    )
    assert response.status_code == 400
    assert "مسجل" in response.json()["detail"]


def test_temperature_audit_alert():
    product = client.post(
        "/api/inventory/products",
        headers={"X-User-Role": "manager"},
        json={
            "sku": "MEAT-001",
            "name": "Fresh Meat",
            "category": "Meat",
            "quantity": 10,
            "max_temperature": 4,
            "expiry_date": (datetime.datetime.utcnow() + datetime.timedelta(days=10)).isoformat(),
        },
    ).json()
    response = client.get(
        f"/api/inventory/temperature-audit/{product['id']}",
        params={"current_temp": 8},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "ALERT"


def test_negative_quantity_is_invalid():
    response = client.post(
        "/api/inventory/products",
        headers={"X-User-Role": "admin"},
        json={
            "sku": "BAD-001",
            "name": "Invalid Product",
            "category": "Other",
            "quantity": -1,
            "max_temperature": 5,
            "expiry_date": datetime.datetime.utcnow().isoformat(),
        },
    )
    assert response.status_code == 422
