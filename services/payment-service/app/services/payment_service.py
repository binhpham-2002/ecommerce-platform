import stripe
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import STRIPE_SECRET_KEY
from app.models.payment import Payment
from app.schemas.payment import CreatePaymentRequest, PaymentIntentResponse

stripe.api_key = STRIPE_SECRET_KEY


def create_payment(user_id: int, body: CreatePaymentRequest, db: Session) -> PaymentIntentResponse:
    payment = Payment(
        order_id=body.order_id,
        user_id=user_id,
        amount=body.amount,
        currency=body.currency,
        status="pending",
    )
    db.add(payment)
    db.flush()

    try:
        intent = stripe.PaymentIntent.create(
            amount=int(body.amount * 100),  # Stripe uses cents
            currency=body.currency,
            metadata={"order_id": str(body.order_id), "payment_id": str(payment.id)},
        )
    except stripe.StripeError as e:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"Stripe error: {str(e)}")

    payment.stripe_payment_intent_id = intent.id
    db.commit()
    db.refresh(payment)

    return PaymentIntentResponse(
        payment_id=payment.id,
        client_secret=intent.client_secret,
        stripe_payment_intent_id=intent.id,
    )


def get_payment(user_id: int, payment_id: int, db: Session) -> Payment:
    payment = db.query(Payment).filter(Payment.id == payment_id, Payment.user_id == user_id).first()
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return payment


def list_payments(user_id: int, db: Session) -> list[Payment]:
    return db.query(Payment).filter(Payment.user_id == user_id).all()


def handle_webhook(payload: dict, db: Session) -> None:
    """Process Stripe webhook events to update payment status."""
    event_type = payload.get("type", "")
    data = payload.get("data", {}).get("object", {})
    intent_id = data.get("id")

    if not intent_id:
        return

    payment = db.query(Payment).filter(Payment.stripe_payment_intent_id == intent_id).first()
    if not payment:
        return

    status_map = {
        "payment_intent.succeeded": "completed",
        "payment_intent.payment_failed": "failed",
        "payment_intent.canceled": "cancelled",
    }

    new_status = status_map.get(event_type)
    if new_status:
        payment.status = new_status
        db.commit()
