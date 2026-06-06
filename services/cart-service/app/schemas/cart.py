from datetime import datetime

from pydantic import BaseModel


class AddItemRequest(BaseModel):
    product_id: int
    product_name: str
    price: float
    quantity: int = 1


class UpdateQuantityRequest(BaseModel):
    quantity: int


class CartItemResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    product_name: str
    price: float
    quantity: int
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}


class CartResponse(BaseModel):
    items: list[CartItemResponse]
    total_items: int
    total_price: float
