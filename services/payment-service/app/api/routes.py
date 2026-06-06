from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user_id
from app.database.session import get_db
from app.schemas.payment import CreatePaymentRequest, PaymentIntentResponse, PaymentResponse
from app.services.payment_service import create_payment, get_payment, handle_webhook, list_payments

router = APIRouter()


@router.post("/payments", response_model=PaymentIntentResponse, status_code=status.HTTP_201_CREATED)
def create_payment_endpoint(
    body: CreatePaymentRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return create_payment(user_id, body, db)


@router.get("/payments", response_model=list[PaymentResponse])
def list_payments_endpoint(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return list_payments(user_id, db)


@router.get("/payments/{payment_id}", response_model=PaymentResponse)
def get_payment_endpoint(
    payment_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return get_payment(user_id, payment_id, db)


@router.post("/webhooks/stripe", status_code=status.HTTP_200_OK)
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.json()
    handle_webhook(payload, db)
    return {"status": "ok"}
