import uuid
import enum
import random
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Enum,
    ForeignKey,
    Boolean,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db import Base


class GroupStatus(str, enum.Enum):
    # when group is created, less than max_participants and before 7 days time limit
    OPEN = "OPEN"
    # when 10/10 is met
    FINALISED = "FINALISED"

    FINALISED_PAYMENT = "FINALISED_PAYMENT"

    # when fails 10/10 participant in 7 days
    CANCELLED = "CANCELLED"
    # when payment service tells us that all refund is made for the group
    REFUNDED = "REFUNDED"
    # when payment service tells us that all payment is made
    COMPLETED = "COMPLETED"


class Group(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, index=True)

    # --- Product information ---
    product_id = Column(String, nullable=False, index=True)
    product_name = Column(String, nullable=False)
    product_description = Column(String, nullable=True)
    product_price = Column(Float, nullable=False)
    # Remaining quantity of stock (updated as users join)
    product_remaining = Column(Integer, nullable=False)

    seller_email = Column(String, nullable=False)

    # hard coded value of shipping fee to be $20
    shipping_fee = Column(Float, default=20.0, nullable=False, server_default="20")

    # required number of participants for finalisation
    max_participants = Column(Integer, nullable=False, default=10, index=True)
    current_participants = Column(Integer, default=1)

    pending_group_id = Column(
        Integer,
        nullable=True,
        index=True,
        unique=True,
        comment="stores the temp_id of the PendingGroup",
    )

    # --- Group lifecycle ---
    start_time = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    expiry_time = Column(DateTime(timezone=True), nullable=False)
    status = Column(
        Enum(GroupStatus), default=GroupStatus.OPEN, nullable=False, index=True
    )

    # --- Relationships ---
    participants = relationship(
        "Participant", back_populates="group", cascade="all, delete-orphan"
    )


class Participant(Base):
    __tablename__ = "participants"

    id = Column(Integer, primary_key=True, index=True)

    # --- Foreign keys / references ---
    group_id = Column(Integer, ForeignKey("groups.id"), nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)

    # --- Quantity reserved by this participant ---
    quantity_held = Column(Integer, nullable=False)

    # --- Payment status flags ---
    deposit_paid = Column(Boolean, default=False, nullable=False)
    balance_paid = Column(Boolean, default=False, nullable=False)

    # --- Amounts paid ---
    deposit_amount = Column(Float, nullable=True)
    balance_amount = Column(Float, nullable=True)

    # --- Payment timestamps ---
    deposit_time = Column(DateTime(timezone=True), nullable=True)
    balance_time = Column(DateTime(timezone=True), nullable=True)

    # --- Payment Links ---
    payment_link_deposit = Column(String, nullable=True)
    payment_link_full = Column(String, nullable=True)

    # --- Refund Pending ---
    pending_refund = Column(Boolean, default=False, nullable=False)

    # --- Participant joined timestamp ---
    joined_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    pending_temp_id = Column(Integer, nullable=True)

    # --- Relationships ---
    group = relationship("Group", back_populates="participants")


def generate_temp_id():
    return random.randint(1000, 999999)  # 4–6 digit random int


class PendingGroup(Base):
    __tablename__ = "pending_groups"

    id = Column(Integer, primary_key=True, index=True)
    temp_id = Column(Integer, unique=True, index=True, default=generate_temp_id)
    user_id = Column(Integer, nullable=False)
    product_id = Column(String, nullable=False)
    product_quantity = Column(Integer, nullable=False)
    max_participants = Column(Integer, nullable=False)
    deposit_amount = Column(Float, nullable=False)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    payment_link_deposit = Column(String, nullable=True)


class PendingJoinGroup(Base):
    __tablename__ = "pending_join_groups"

    id = Column(Integer, primary_key=True, index=True)
    temp_id = Column(Integer, unique=True, index=True, default=generate_temp_id)
    user_id = Column(Integer, nullable=False)
    group_id = Column(Integer, nullable=False)
    product_id = Column(String, nullable=False)
    product_quantity = Column(Integer, nullable=False)
    max_participants = Column(Integer, nullable=False)
    deposit_amount = Column(Float, nullable=False)
    created_at = Column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    payment_link_deposit = Column(String, nullable=True)
