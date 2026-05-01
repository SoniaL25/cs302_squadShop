# app/models.py
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text, DateTime, ForeignKey, Enum as SAEnum
from enum import Enum
from app.db import Base


# ===== Delivery (unchanged enums) =====
class DeliveryStatus(str, Enum):
    CREATED = "created"
    PENDING_WINDOW = "pending_window"
    SUCCESS = "success"
    FAILED = "failed"
    AUTO_CONFIRMED = "auto_confirmed"


# ===== NEW split recipient enums =====
class RecipientDeliveryStatus(str, Enum):
    ASSIGNED = "assigned"
    DELIVERED = "delivered"


class RecipientConfirmStatus(str, Enum):
    PENDING = "pending"  # after delivered, awaiting buyer action
    CONFIRM = "confirm"
    FAIL = "fail"
    AUTO_CONFIRM = "auto_confirm"  # system auto-confirmed
    AUTO_FAIL = "auto_fail"  # system auto-failed


class Delivery(Base):
    __tablename__ = "deliveries"

    groupbuy_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    product_id: Mapped[str] = mapped_column(String(64))
    product_name: Mapped[str] = mapped_column(String(255))
    total_recipients: Mapped[int] = mapped_column(Integer)

    status: Mapped[DeliveryStatus] = mapped_column(
        SAEnum(DeliveryStatus), default=DeliveryStatus.CREATED
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    confirmed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    failed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    confirm_deadline: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True)
    )

    recipients: Mapped[List["Recipient"]] = relationship(
        "Recipient",
        back_populates="delivery",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Recipient(Base):
    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    groupbuy_id: Mapped[int] = mapped_column(
        ForeignKey("deliveries.groupbuy_id", ondelete="CASCADE"), index=True
    )

    user_id: Mapped[int] = mapped_column(Integer)
    address_line1: Mapped[str] = mapped_column(Text)
    city: Mapped[str] = mapped_column(String(64))
    state: Mapped[str] = mapped_column(String(64))
    country: Mapped[str] = mapped_column(String(64))
    postal_code: Mapped[str] = mapped_column(String(16))
    quantity: Mapped[int] = mapped_column(Integer, default=1)

    delivery_status: Mapped[RecipientDeliveryStatus] = mapped_column(
        SAEnum(RecipientDeliveryStatus), default=RecipientDeliveryStatus.ASSIGNED
    )
    confirm_status: Mapped[Optional[RecipientConfirmStatus]] = mapped_column(
        SAEnum(RecipientConfirmStatus), nullable=True
    )

    # Helpful timestamps (optional):
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    ts: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    delivery: Mapped["Delivery"] = relationship("Delivery", back_populates="recipients")
