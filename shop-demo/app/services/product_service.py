from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate


class ProductNotFoundError(Exception):
    pass


def get_products(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    category: str | None = None,
) -> tuple[list[Product], int]:
    query = select(Product).where(Product.is_active == True)
    count_query = select(func.count()).select_from(Product).where(Product.is_active == True)

    if category:
        query = query.where(Product.category == category)
        count_query = count_query.where(Product.category == category)

    total = db.execute(count_query).scalar_one()
    products = db.execute(query.offset(skip).limit(limit)).scalars().all()
    return list(products), total


def get_product_by_id(db: Session, product_id: int) -> Product:
    product = db.execute(select(Product).where(Product.id == product_id)).scalar_one_or_none()
    if not product:
        raise ProductNotFoundError(product_id)
    return product


def create_product(db: Session, data: ProductCreate) -> Product:
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: int, data: ProductUpdate) -> Product:
    product = get_product_by_id(db, product_id)
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: int) -> None:
    product = get_product_by_id(db, product_id)
    product.is_active = False
    db.commit()
