from typing import Dict, Optional
from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class CartAddRequest(BaseModel):
    product_id: int
    quantity: int = Field(1, ge=1, le=50)


class CartUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=0, le=50)


class CheckoutRequest(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=120)
    customer_email: str = Field(..., min_length=5, max_length=255)
    phone: str = Field(..., min_length=7, max_length=30)
    shipping_address: str = Field(..., min_length=8, max_length=500)
    billing_address: Optional[str] = None
    payment_method: str = Field(..., pattern="^(CARD|UPI|NETBANKING)$")
    card_last4: Optional[str] = None


class ReviewCreateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    title: str = Field(..., min_length=3, max_length=140)
    comment: str = Field(..., min_length=5, max_length=1000)


class ProductCreateRequest(BaseModel):
    sku: str = Field(..., min_length=3, max_length=64)
    name: str = Field(..., min_length=3, max_length=200)
    brand: str = Field(..., min_length=2, max_length=100)
    category: str = Field(..., min_length=2, max_length=80)
    car_make: str = Field(..., min_length=2, max_length=80)
    car_model: str = Field(..., min_length=1, max_length=80)
    year_range: str = Field("2018-2025", max_length=40)
    price: float = Field(..., gt=0)
    compare_at_price: Optional[float] = None
    stock: int = Field(..., ge=0)
    short_desc: str = Field(..., min_length=5)
    specs: Dict[str, str] = Field(default_factory=dict)
    image_url: str = Field("/static/images/parts/alternator.jpg")
    is_featured: bool = False
    is_new_arrival: bool = False


class ProductUpdateRequest(BaseModel):
    name: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    car_make: Optional[str] = None
    car_model: Optional[str] = None
    year_range: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    compare_at_price: Optional[float] = None
    stock: Optional[int] = Field(None, ge=0)
    short_desc: Optional[str] = None
    specs: Optional[Dict[str, str]] = None
    image_url: Optional[str] = None
    is_featured: Optional[bool] = None
    is_new_arrival: Optional[bool] = None


class OrderStatusUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(PAID|PROCESSING|SHIPPED|DELIVERED|CANCELLED)$")
