"""Обмен с 1С: обновление каталога, цен и остатков."""
import logging
import re
from collections import defaultdict
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Category, Product, Subcategory
from app.schemas import CatalogItem, CatalogResult, StockItem, StockResult

log = logging.getLogger("onec")

FALLBACK_CATEGORY = "other"  # куда попадает товар, если его категорию не удалось определить
FALLBACK_SUBCATEGORY = "misc"


def _norm(text: str) -> str:
    """'  Мыши  ' и 'мыши' считаем одним и тем же: убираем лишние пробелы и регистр."""
    return re.sub(r"\s+", " ", text).strip().casefold()


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)  # время UTC без часового пояса, как хранит база


class CategoryResolver:
    """Находит категорию и подкатегорию сайта по названию или коду, присланным из 1С."""

    def __init__(self, db: Session):
        self.categories: dict[str, str] = {}  # нормализованное название или код -> код категории
        for c in db.scalars(select(Category)):
            self.categories[_norm(c.slug)] = c.slug
            self.categories[_norm(c.name)] = c.slug

        self.subs_by_category: dict[str, dict[str, str]] = defaultdict(dict)  # код категории -> {ключ -> код подкатегории}
        self.subs_anywhere: dict[str, set[tuple[str, str]]] = defaultdict(set)  # ключ -> {(категория, подкатегория)}
        for s in db.scalars(select(Subcategory)):
            for key in (_norm(s.slug), _norm(s.name)):
                self.subs_by_category[s.category_slug][key] = s.slug
                self.subs_anywhere[key].add((s.category_slug, s.slug))

    def resolve(self, category: str | None, subcategory: str | None) -> tuple[str, str | None, bool]:
        """Возвращает (категория, подкатегория, найдено_ли_всё)."""
        cat = self.categories.get(_norm(category)) if category else None
        sub_key = _norm(subcategory) if subcategory else None

        if cat is None and sub_key:
            # категории нет, но подкатегория может однозначно указать на неё
            found = self.subs_anywhere.get(sub_key, set())
            if len(found) == 1:
                cat, sub = next(iter(found))
                return cat, sub, True

        if cat is None:
            return FALLBACK_CATEGORY, FALLBACK_SUBCATEGORY, False

        if not sub_key:
            return cat, None, True
        sub = self.subs_by_category[cat].get(sub_key)
        return cat, sub, sub is not None


def sync_catalog(db: Session, items: list[CatalogItem], dry_run: bool = False) -> CatalogResult:
    """Создаёт новые товары и обновляет названия, бренды и категории существующих.

    Новый товар создаётся с остатком 0, то есть скрытым: он появится на сайте,
    когда 1С пришлёт цену и остаток.
    """
    products = db.scalars(select(Product)).all()
    by_sku = {p.sku: p for p in products if p.sku}
    unlinked: dict[str, list[Product]] = defaultdict(list)  # старые товары без артикула, по названию
    for p in products:
        if not p.sku:
            unlinked[_norm(p.name)].append(p)

    resolver = CategoryResolver(db)
    now = _now()
    created = updated = linked = 0
    unmapped: list[str] = []

    for item in items:
        product = by_sku.get(item.sku)

        if product is None:
            # Не нашли по артикулу: может, это старый товар, которому ещё не проставили артикул.
            # Привязываем только при единственном совпадении названия, иначе есть риск перепутать.
            candidates = unlinked.get(_norm(item.name), [])
            if len(candidates) == 1:
                product = candidates[0]
                product.sku = item.sku
                by_sku[item.sku] = product
                unlinked[_norm(item.name)] = []
                linked += 1

        category, subcategory, found = resolver.resolve(item.category, item.subcategory)
        if not found:
            label = " / ".join(x for x in (item.category, item.subcategory) if x) or "(без категории)"
            if label not in unmapped:
                unmapped.append(label)

        if product is None:
            product = Product(sku=item.sku, name=item.name, brand=item.brand,
                              category=category, subcategory=subcategory, stock=0)
            db.add(product)
            by_sku[item.sku] = product
            created += 1
        else:
            product.name = item.name
            if item.brand is not None:
                product.brand = item.brand
            if found:  # категорию меняем, только если смогли её определить
                product.category, product.subcategory = category, subcategory
            updated += 1
        product.synced_at = now

    if dry_run:
        db.rollback()
    else:
        db.commit()
    log.info("1С каталог: получено=%d создано=%d обновлено=%d привязано по названию=%d без категории=%d dry_run=%s",
             len(items), created, updated, linked, len(unmapped), dry_run)
    return CatalogResult(dry_run=dry_run, received=len(items), created=created, updated=updated,
                         linked_by_name=linked, unmapped=unmapped)


def sync_stock(db: Session, items: list[StockItem], dry_run: bool = False) -> StockResult:
    """Обновляет остаток и цену. Остаток 0 скрывает товар на сайте (см. visible())."""
    by_sku = {p.sku: p for p in db.scalars(select(Product).where(Product.sku.is_not(None)))}
    now = _now()
    updated = 0
    unknown: list[str] = []

    for item in items:
        product = by_sku.get(item.sku)
        if product is None:
            unknown.append(item.sku)  # не ошибка: товар мог прийти раньше каталога
            continue
        product.stock = item.stock
        if item.price is not None:
            product.price = item.price
        product.synced_at = now
        updated += 1

    if dry_run:
        db.rollback()
    else:
        db.commit()
    log.info("1С остатки: получено=%d обновлено=%d неизвестных=%d dry_run=%s", len(items), updated, len(unknown), dry_run)
    return StockResult(dry_run=dry_run, received=len(items), updated=updated, unknown_skus=unknown)
