from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# A schema defines the structure and type of data required when making a request to the API
# or when receiving a response from it.

# For example, when the UI calls the create_groupbuy endpoint, the backend expects data like
# product_id, user_id, and product_quantity in a specific format (e.g., strings or integers).

# or when the UI calls the join_groupbuy endpoint, the backend expects data like group_id,
# product_id, user_id and product_quantity


class GroupCreate(BaseModel):
    product_id: str
    user_id: int
    product_quantity: int
    max_participants: int = Field(
        ..., description="Number of participants required to finalise the group"
    )


class GroupJoin(BaseModel):
    group_id: int
    user_id: int
    product_id: str
    product_quantity: int


class GroupLeave(BaseModel):
    user_id: int
    group_id: int


class ParticipantOut(BaseModel):
    id: int
    user_id: int
    deposit_paid: bool
    balance_paid: bool


class GroupOut(BaseModel):
    id: int
    product_id: str
    start_time: datetime
    expiry_time: datetime
    status: str
    max_participants: int
    current_participants: int
    participants: List[ParticipantOut] = Field(default_factory=list)
    shipping_fee: float
    seller_email: str


class PaymentLinkOut(BaseModel):
    group_id: int
    group_name: str
    group_status: str
    payment_status: str
    payment_link: Optional[str] = None
    amount_due: float


class UserPaymentsOut(BaseModel):
    user_id: int
    payments: List[PaymentLinkOut]
