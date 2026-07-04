from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.schemas.cart import CartItemCreate, CartItemUpdate


class CartItemNotFoundError(Exception):
    pass


class ProductNotFoundError(Exception):
    pass


def get_or_create_cart(db: Session, user_id: int) -> Cart:
    cart = db.execute(
        select(Cart).where(Cart.user_id == user_id).options(
            joinedload(Cart.items).joinedload(CartItem.product)
        )
    ).unique().scalar_one_or_none()

    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def add_item_to_cart(db: Session, user_id: int, data: CartItemCreate) -> Cart:
    product = db.execute(select(Product).where(Product.id == data.product_id)).scalar_one_or_none()
    if not product or not product.is_active:
        raise ProductNotFoundError(data.product_id)

    cart = get_or_create_cart(db, user_id)
    existing = db.execute(
        select(CartItem).where(CartItem.cart_id == cart.id, CartItem.product_id == data.product_id)
    ).scalar_one_or_none()

    if existing:
        existing.quantity += data.quantity
    else:
        db.add(CartItem(cart_id=cart.id, product_id=data.product_id, quantity=data.quantity))

    db.commit()
    return get_or_create_cart(db, user_id)


def update_cart_item(db: Session, user_id: int, item_id: int, data: CartItemUpdate) -> Cart:
    cart = get_or_create_cart(db, user_id)
    item = db.execute(
        select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id)
    ).scalar_one_or_none()

    if not item:
        raise CartItemNotFoundError(item_id)

    item.quantity = data.quantity
    db.commit()
    return get_or_create_cart(db, user_id)


def remove_cart_item(db: Session, user_id: int, item_id: int) -> Cart:
    cart = get_or_create_cart(db, user_id)
    item = db.execute(
        select(CartItem).where(CartItem.id == item_id, CartItem.cart_id == cart.id)
    ).scalar_one_or_none()

    if not item:
        raise CartItemNotFoundError(item_id)

    db.delete(item)
    db.commit()
    return get_or_create_cart(db, user_id)
