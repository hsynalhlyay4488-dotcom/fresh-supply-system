from pydantic import BaseModel, Field
from datetime import datetime


class ProductCreate(BaseModel):
    sku: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    quantity: int = Field(ge=0)
    max_temperature: float = Field(gt=-100)
    expiry_date: datetime


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    category: str
    quantity: int
    max_temperature: float
    expiry_date: datetime

    class Config:
        from_attributes = True
