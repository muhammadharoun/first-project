from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List


# User Schemas
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=2)
    phone: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    phone: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Payment Method Schemas
class PaymentMethodCreate(BaseModel):
    card_number: str = Field(..., min_length=16, max_length=16)
    card_holder_name: str
    expiry_month: int = Field(..., ge=1, le=12)
    expiry_year: int = Field(..., ge=2024)
    card_type: str  # visa, mastercard, etc.
    is_default: bool = False


class PaymentMethodResponse(BaseModel):
    id: int
    card_last4: str
    card_type: str
    card_holder_name: str
    expiry_month: int
    expiry_year: int
    is_default: bool
    created_at: datetime

    class Config:
        from_attributes = True


class PaymentMethodList(BaseModel):
    payment_methods: List[PaymentMethodResponse]
