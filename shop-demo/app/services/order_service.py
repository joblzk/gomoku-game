from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.cart import Cart, CartItem
from app.models.order import Order, OrderItem
from app.schemas.order import OrderStatusUpdate


class CartEmptyError(Exception):
    pass


class OrderNotFoundError(Exception):
    pass


class InvalidStatusTransitionError(Exception):
    pass


ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"paid", "cancelled"},
    "paid": {"shipped", "cancelled"},
    "shipped": {"delivered"},
    "delivered": set(),
    "cancelled": set(),
}


def create_order_from_cart(db: Session, user_id: int) -> Order:
    cart = db.execute(
        select(Cart).where(Cart.user_id == user_id).options(
            joinedload(Cart.items).joinedload(CartItem.product)
        )
    ).unique().scalar_one_or_none()

    if not cart or not cart.items:
        raise CartEmptyError()

    total = Decimal("0")
    order_items = []
    for item in cart.items:
        subtotal = item.product.price * item.quantity
        total += subtotal
        order_items.append(OrderItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.product.price,
        ))

    order = Order(user_id=user_id, total_amount=total)
    db.add(order)
    db.flush()

    for oi in order_items:
        oi.order_id = order.id
        db.add(oi)

    for item in list(cart.items):
        db.delete(item)

    db.commit()
    return get_order_by_id(db, user_id, order.id)


def get_orders(db: Session, user_id: int, skip: int = 0, limit: int = 20) -> tuple[list[Order], int]:
    count = db.execute(
        select(func.count()).select_from(Order).where(Order.user_id == user_id)
    ).scalar_one()
    orders = db.execute(
        select(Order).where(Order.user_id == user_id)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
        .offset(skip).limit(limit)
    ).unique().scalars().all()
    return list(orders), count


def get_order_by_id(db: Session, user_id: int, order_id: int) -> Order:
    order = db.execute(
        select(Order).where(Order.id == order_id, Order.user_id == user_id)
        .options(joinedload(Order.items).joinedload(OrderItem.product))
    ).unique().scalar_one_or_none()
    if not order:
        raise OrderNotFoundError(order_id)
    return order


def update_order_status(db: Session, user_id: int, order_id: int, data: OrderStatusUpdate) -> Order:
    order = get_order_by_id(db, user_id, order_id)
    if data.status not in ALLOWED_TRANSITIONS.get(order.status, set()):
        raise InvalidStatusTransitionError(f"{order.status} -> {data.status}")
    order.status = data.status
    db.commit()
    db.refresh(order)
    return order
