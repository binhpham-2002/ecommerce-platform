from datetime import datetime

from pydantic import BaseModel


class CreatePaymentRequest(BaseModel):
    order_id: int
    amount: float
    currency: str = "usd"


class PaymentResponse(BaseModel):
    id: int
    order_id: int
    user_id: int
    amount: float
    currency: str
    status: str
    stripe_payment_intent_id: str | None
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class PaymentIntentResponse(BaseModel):
    payment_id: int
    client_secret: str
    stripe_payment_intent_id: str
