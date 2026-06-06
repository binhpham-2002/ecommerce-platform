from datetime import datetime

from pydantic import BaseModel, EmailStr


class SendEmailRequest(BaseModel):
    to: EmailStr
    subject: str
    body: str


class OrderConfirmationRequest(BaseModel):
    to: EmailStr
    order_id: int
    total_amount: float


class ShippingUpdateRequest(BaseModel):
    to: EmailStr
    order_id: int
    status: str


class NotificationResponse(BaseModel):
    status: str
    message: str
    timestamp: datetime
