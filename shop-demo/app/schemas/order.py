from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.schemas.product import ProductResponse


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    product: ProductResponse


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: str
    total_amount: Decimal
    items: list[OrderItemResponse]


class OrderStatusUpdate(BaseModel):
    status: str

    def validate_status(self) -> None:
        allowed = {"pending", "paid", "shipped", "delivered", "cancelled"}
        if self.status not in allowed:
            raise ValueError(f"状态必须是 {allowed} 之一")


class OrderListResponse(BaseModel):
    items: list[OrderResponse]
    total: int
