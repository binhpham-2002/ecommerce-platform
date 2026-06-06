from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status

from app.api.dependencies import get_current_user_id
from app.schemas.notification import (
    NotificationResponse,
    OrderConfirmationRequest,
    SendEmailRequest,
    ShippingUpdateRequest,
)
from app.services.email_service import send_email, send_order_confirmation, send_shipping_update

router = APIRouter()


@router.post("/notifications/email", response_model=NotificationResponse)
def send_email_endpoint(
    body: SendEmailRequest,
    user_id: int = Depends(get_current_user_id),
):
    success = send_email(body.to, body.subject, body.body)
    return NotificationResponse(
        status="sent" if success else "failed",
        message=f"Email to {body.to}" + (" sent" if success else " failed"),
        timestamp=datetime.now(timezone.utc),
    )


@router.post("/notifications/order-confirmation", response_model=NotificationResponse)
def order_confirmation_endpoint(
    body: OrderConfirmationRequest,
    user_id: int = Depends(get_current_user_id),
):
    success = send_order_confirmation(body.to, body.order_id, body.total_amount)
    return NotificationResponse(
        status="sent" if success else "failed",
        message=f"Order confirmation for #{body.order_id}" + (" sent" if success else " failed"),
        timestamp=datetime.now(timezone.utc),
    )


@router.post("/notifications/shipping-update", response_model=NotificationResponse)
def shipping_update_endpoint(
    body: ShippingUpdateRequest,
    user_id: int = Depends(get_current_user_id),
):
    success = send_shipping_update(body.to, body.order_id, body.status)
    return NotificationResponse(
        status="sent" if success else "failed",
        message=f"Shipping update for #{body.order_id}" + (" sent" if success else " failed"),
        timestamp=datetime.now(timezone.utc),
    )
