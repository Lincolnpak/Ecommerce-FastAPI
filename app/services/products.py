from dataclasses import dataclass
from decimal import Decimal
from math import ceil

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.models import Product


@dataclass
class ProductPage:
    items: list[Product]
    total: int  
    page: int  
    pages: int


def visible():
    """Условие "товар показывается на сайте".

    Виден, если его не скрыли вручную (is_active) и остаток не равен нулю.
    stock = None значит "1С ещё не присылала остаток": такой товар остаётся виден.
    """
    return and_(Product.is_active.is_(True), or_(Product.stock.is_(None), Product.stock > 0))


def search_products(
    db: Session,
    *,
    category: str | None = None,
    subcategory: str | None = None,
    q: str = "",
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    page: int = 1,
    per_page: int = 24,
) -> ProductPage:
    stmt = select(Product).where(visible())

    if category:
        stmt = stmt.where(Product.category == category)
    if subcategory:
        stmt = stmt.where(Product.subcategory == subcategory)
    for word in q.lower().split():
        stmt = stmt.where(
            or_(
                func.lower(Product.name).contains(word, autoescape=True),
                func.lower(Product.brand).contains(word, autoescape=True),
            )
        )

    if min_price is not None:
        stmt = stmt.where(Product.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Product.price <= max_price)

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    pages = max(1, ceil(total / per_page))
    page = min(max(page, 1), pages)

    stmt = stmt.order_by(Product.id).offset((page - 1) * per_page).limit(per_page)
    return ProductPage(list(db.scalars(stmt)), total, page, pages)


def get_by_id(db: Session, product_id: int) -> Product | None:
    return db.scalar(select(Product).where(Product.id == product_id, visible()))