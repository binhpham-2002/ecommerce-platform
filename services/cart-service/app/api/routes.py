from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user_id
from app.database.session import get_db
from app.schemas.cart import AddItemRequest, CartItemResponse, CartResponse, UpdateQuantityRequest
from app.services.cart_service import add_item, clear_cart, get_cart, remove_item, update_item_quantity

router = APIRouter()


@router.get("/cart", response_model=CartResponse)
def get_cart_endpoint(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return get_cart(user_id, db)


@router.post("/cart/items", response_model=CartItemResponse, status_code=status.HTTP_201_CREATED)
def add_item_endpoint(
    body: AddItemRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return add_item(user_id, body, db)


@router.put("/cart/items/{item_id}", response_model=CartItemResponse)
def update_item_endpoint(
    item_id: int,
    body: UpdateQuantityRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return update_item_quantity(user_id, item_id, body, db)


@router.delete("/cart/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_item_endpoint(
    item_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    remove_item(user_id, item_id, db)


@router.delete("/cart", status_code=status.HTTP_204_NO_CONTENT)
def clear_cart_endpoint(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    clear_cart(user_id, db)
