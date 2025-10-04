from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.user import User, PaymentMethod
from schemas.user import UserResponse, UserUpdate, PaymentMethodCreate, PaymentMethodResponse, PaymentMethodList
from auth import get_current_user

router = APIRouter(prefix="/account", tags=["Account Management"])


@router.get("/profile", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    """Get user profile"""
    return UserResponse.model_validate(current_user)


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile"""
    if user_update.full_name is not None:
        current_user.full_name = user_update.full_name
    if user_update.phone is not None:
        current_user.phone = user_update.phone

    db.commit()
    db.refresh(current_user)

    return UserResponse.model_validate(current_user)


@router.post("/payment-methods", response_model=PaymentMethodResponse, status_code=status.HTTP_201_CREATED)
async def add_payment_method(
    payment_data: PaymentMethodCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new payment method"""
    # If this is set as default, unset others
    if payment_data.is_default:
        db.query(PaymentMethod).filter(
            PaymentMethod.user_id == current_user.id
        ).update({"is_default": False})

    # Extract last 4 digits of card
    card_last4 = payment_data.card_number[-4:]

    payment_method = PaymentMethod(
        user_id=current_user.id,
        card_last4=card_last4,
        card_type=payment_data.card_type,
        card_holder_name=payment_data.card_holder_name,
        expiry_month=payment_data.expiry_month,
        expiry_year=payment_data.expiry_year,
        is_default=payment_data.is_default
    )

    db.add(payment_method)
    db.commit()
    db.refresh(payment_method)

    return PaymentMethodResponse.model_validate(payment_method)


@router.get("/payment-methods", response_model=PaymentMethodList)
async def get_payment_methods(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all payment methods for the user"""
    payment_methods = db.query(PaymentMethod).filter(
        PaymentMethod.user_id == current_user.id
    ).all()

    return PaymentMethodList(
        payment_methods=[PaymentMethodResponse.model_validate(pm) for pm in payment_methods]
    )


@router.delete("/payment-methods/{payment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_payment_method(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a payment method"""
    payment_method = db.query(PaymentMethod).filter(
        PaymentMethod.id == payment_id,
        PaymentMethod.user_id == current_user.id
    ).first()

    if not payment_method:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment method not found"
        )

    db.delete(payment_method)
    db.commit()

    return None
