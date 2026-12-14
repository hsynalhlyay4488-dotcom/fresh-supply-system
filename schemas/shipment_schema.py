from pydantic import BaseModel, Field


class ShipmentCreate(BaseModel):
    tracking_number: str = Field(min_length=1, max_length=100)
    product_id: int = Field(gt=0)
    origin: str = Field(min_length=1, max_length=200)
    destination: str = Field(min_length=1, max_length=200)
    quantity: int = Field(gt=0)
    temperature: float | None = None


class ShipmentStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=50)
    temperature: float | None = None


class ShipmentResponse(BaseModel):
    id: int
    tracking_number: str
    product_id: int
    origin: str
    destination: str
    quantity: int
    status: str
    temperature: float | None = None

    class Config:
        from_attributes = True
