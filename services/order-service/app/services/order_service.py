from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.order import Order, OrderItem
from app.schemas.order import CreateOrderRequest, OrderResponse, OrderItemResponse, UpdateStatusRequest

VALID_STATUSES = {"pending", "confirmed", "shipped", "delivered", "cancelled"}


def create_order(user_id: int, body: CreateOrderRequest, db: Session) -> OrderResponse:
    if not body.items:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order must have at least one item")

    total_amount = sum(item.price * item.quantity for item in body.items)

    order = Order(
        user_id=user_id,
        total_amount=round(total_amount, 2),
        shipping_address=body.shipping_address,
        status="pending",
    )
    db.add(order)
    db.flush()

    order_items = []
    for item in body.items:
        oi = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            product_name=item.product_name,
            price=item.price,
            quantity=item.quantity,
        )
        db.add(oi)
        order_items.append(oi)

    db.commit()
    db.refresh(order)
    for oi in order_items:
        db.refresh(oi)

    return _build_response(order, order_items)


def get_order(user_id: int, order_id: int, db: Session) -> OrderResponse:
    order = db.query(Order).filter(Order.id == order_id, Order.user_id == user_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    return _build_response(order, items)


def list_orders(user_id: int, db: Session, skip: int = 0, limit: int = 20) -> list[OrderResponse]:
    orders = db.query(Order).filter(Order.user_id == user_id).offset(skip).limit(limit).all()
    result = []
    for order in orders:
        items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
        result.append(_build_response(order, items))
    return result


def update_order_status(user_id: int, order_id: int, body: UpdateStatusRequest, db: Session) -> OrderResponse:
    if body.status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(sorted(VALID_STATUSES))}",
        )

    order = db.query(Order).filter(Order.id == order_id, Order.user_id == user_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    order.status = body.status
    db.commit()
    db.refresh(order)

    items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
    return _build_response(order, items)


def _build_response(order: Order, items: list[OrderItem]) -> OrderResponse:
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total_amount=float(order.total_amount),
        shipping_address=order.shipping_address,
        items=[OrderItemResponse.model_validate(i) for i in items],
        created_at=order.created_at,
        updated_at=order.updated_at,
    )
