# app/schemas.py
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel
from app.models import (
    DeliveryStatus,
    RecipientDeliveryStatus,
    RecipientConfirmStatus,
)


class RecipientCreate(BaseModel):
    user_id: int
    address_line1: str
    city: str
    state: str
    country: str
    postal_code: str
    quantity: int = 1


class RecipientOut(BaseModel):
    id: int
    groupbuy_id: int
    user_id: int
    address_line1: str
    city: str
    state: str
    country: str
    postal_code: str
    quantity: int

    delivery_status: RecipientDeliveryStatus
    confirm_status: Optional[RecipientConfirmStatus]  # null before delivered

    delivered_at: Optional[datetime]
    decided_at: Optional[datetime]
    ts: datetime

    class Config:
        from_attributes = True


class DeliveryCreate(BaseModel):
    groupbuy_id: int
    product_id: str
    product_name: str
    recipients: List[RecipientCreate]


class DeliveryOut(BaseModel):
    groupbuy_id: int
    product_id: str
    product_name: str
    total_recipients: int
    status: DeliveryStatus
    created_at: datetime
    confirmed_at: Optional[datetime]
    failed_at: Optional[datetime]
    confirm_deadline: Optional[datetime]
    recipients: List[RecipientOut]

    class Config:
        from_attributes = True


class FailureReport(BaseModel):
    reason: str


# Specific updates for each phase
class RecipientDeliveredUpdate(BaseModel):
    delivered: bool = True  # just a marker; could be omitted


class RecipientDecisionUpdate(BaseModel):
    decision: RecipientConfirmStatus  # "confirm" or "fail"
    note: Optional[str] = None


# UI
class BuyerDeliveryView(BaseModel):
    groupbuy_id: int
    product_name: str
    recipient_delivery_status: str  # RecipientDeliveryStatus as string
    recipient_confirm_status: Optional[
        str
    ]  # None | pending | confirm | fail | auto_confirm | auto_fail
    confirm_deadline: Optional[datetime]
