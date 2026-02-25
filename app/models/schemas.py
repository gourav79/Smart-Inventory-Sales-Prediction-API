from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProductCreate(BaseModel):
    name: str
    sku: str
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    low_stock_threshold: int = Field(ge=0, default=5)


class ProductUpdate(BaseModel):
    name: str | None = None
    sku: str | None = None
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    low_stock_threshold: int | None = Field(default=None, ge=0)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sku: str
    price: float
    stock: int
    low_stock_threshold: int
    created_at: datetime
    updated_at: datetime | None = None


class SaleCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class SaleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    user_id: int
    quantity: int
    total_price: float
    sold_at: datetime


class LowStockItem(BaseModel):
    product_id: int
    name: str
    sku: str
    stock: int
    low_stock_threshold: int


class MonthlySalesItem(BaseModel):
    product_id: int
    product_name: str
    month: str
    total_quantity: int
    total_revenue: float


class PredictionItem(BaseModel):
    product_id: int
    product_name: str
    avg_last_3_months: float
    predicted_next_month_stock: int


class MonthlySalesResponse(BaseModel):
    items: List[MonthlySalesItem]


class LowStockResponse(BaseModel):
    items: List[LowStockItem]


class PredictionResponse(BaseModel):
    items: List[PredictionItem]
