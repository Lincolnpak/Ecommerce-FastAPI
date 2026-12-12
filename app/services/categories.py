from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models import Category, Product
from app.services.products import visible


def get_all(db: Session) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.position)))


def get_by_slug(db: Session, slug: str) -> Category | None:
    stmt = (
        select(Category)
        .where(Category.slug == slug)
        .options(selectinload(Category.subcategories))  # подкатегории подгружаем одним запросом
    )
    return db.scalar(stmt)


def count_by_subcategory(db: Session, category_slug: str) -> dict[str, int]:
    stmt = (
        select(Product.subcategory, func.count())
        .where(Product.category == category_slug, Product.subcategory.is_not(None), visible())
        .group_by(Product.subcategory)
    )
    return {sub: n for sub, n in db.execute(stmt)}