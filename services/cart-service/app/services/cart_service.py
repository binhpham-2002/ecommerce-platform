from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.cart import CartItem
from app.schemas.cart import AddItemRequest, CartResponse, UpdateQuantityRequest


def get_cart(user_id: int, db: Session) -> CartResponse:
    items = db.query(CartItem).filter(CartItem.user_id == user_id).all()
    total_items = sum(item.quantity for item in items)
    total_price = sum(float(item.price) * item.quantity for item in items)
    return CartResponse(items=items, total_items=total_items, total_price=round(total_price, 2))


def add_item(user_id: int, body: AddItemRequest, db: Session) -> CartItem:
    # If the same product is already in the cart, increase quantity
    existing = (
        db.query(CartItem)
        .filter(CartItem.user_id == user_id, CartItem.product_id == body.product_id)
        .first()
    )
    if existing:
        existing.quantity += body.quantity
        db.commit()
        db.refresh(existing)
        return existing

    item = CartItem(
        user_id=user_id,
        product_id=body.product_id,
        product_name=body.product_name,
        price=body.price,
        quantity=body.quantity,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_item_quantity(user_id: int, item_id: int, body: UpdateQuantityRequest, db: Session) -> CartItem:
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == user_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")

    if body.quantity <= 0:
        db.delete(item)
        db.commit()
        raise HTTPException(status_code=status.HTTP_204_NO_CONTENT)

    item.quantity = body.quantity
    db.commit()
    db.refresh(item)
    return item


def remove_item(user_id: int, item_id: int, db: Session) -> None:
    item = db.query(CartItem).filter(CartItem.id == item_id, CartItem.user_id == user_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found")
    db.delete(item)
    db.commit()


def clear_cart(user_id: int, db: Session) -> None:
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.commit()
