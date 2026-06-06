from datetime import datetime

from pydantic import BaseModel


class OrderItemRequest(BaseModel):
    product_id: int
    product_name: str
    price: float
    quantity: int


class CreateOrderRequest(BaseModel):
    items: list[OrderItemRequest]
    shipping_address: str


class UpdateStatusRequest(BaseModel):
    status: str


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: float
    quantity: int

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    user_id: int
    status: str
    total_amount: float
    shipping_address: str
    items: list[OrderItemResponse]
    created_at: datetime
    updated_at: datetime | None

    model_config = {"from_attributes": True}
