from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, contains_eager

from app.models import CartItem
from app.services.products import get_by_id, visible


def add_to_cart(db: Session, user_id: int, product_id: int) -> bool:
    if get_by_id(db, product_id) is None:  # нет такого товара или он скрыт
        return False
    item = db.scalar(
        select(CartItem).where(CartItem.user_id == user_id, CartItem.product_id == product_id)
    )
    if item:
        item.quantity += 1
    else:
        db.add(CartItem(user_id=user_id, product_id=product_id, quantity=1))
    db.commit()
    return True


def remove_from_cart(db: Session, user_id: int, product_id: int) -> None:
    db.execute(
        delete(CartItem).where(CartItem.user_id == user_id, CartItem.product_id == product_id)
    )
    db.commit()


def get_cart_items(db: Session, user_id: int) -> list[CartItem]:
    # Скрытые товары в корзине не показываем (строки остаются в базе: вернётся товар, вернётся и позиция).
    # contains_eager подгружает товар тем же запросом, без отдельного запроса на каждую позицию.
    stmt = (
        select(CartItem)
        .join(CartItem.product)
        .where(CartItem.user_id == user_id, visible())
        .options(contains_eager(CartItem.product))
        .order_by(CartItem.id)
    )
    return list(db.scalars(stmt))


def get_total(items: list[CartItem]) -> Decimal:
    return sum(((i.product.price or Decimal(0)) * i.quantity for i in items), Decimal(0))