from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user_id
from app.database.session import get_db
from app.schemas.order import CreateOrderRequest, OrderResponse, UpdateStatusRequest
from app.services.order_service import create_order, get_order, list_orders, update_order_status

router = APIRouter()


@router.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order_endpoint(
    body: CreateOrderRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return create_order(user_id, body, db)


@router.get("/orders", response_model=list[OrderResponse])
def list_orders_endpoint(
    skip: int = 0,
    limit: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return list_orders(user_id, db, skip, limit)


@router.get("/orders/{order_id}", response_model=OrderResponse)
def get_order_endpoint(
    order_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return get_order(user_id, order_id, db)


@router.put("/orders/{order_id}/status", response_model=OrderResponse)
def update_status_endpoint(
    order_id: int,
    body: UpdateStatusRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return update_order_status(user_id, order_id, body, db)
