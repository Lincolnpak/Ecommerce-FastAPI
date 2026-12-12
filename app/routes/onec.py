from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import require_1c_token
from app.schemas import CatalogRequest, CatalogResult, StockRequest, StockResult
from app.services import sync as sync_service

# dependencies=[...] на весь роутер: токен проверяется до обработки любого запроса
router = APIRouter(prefix="/api/1c", tags=["1c"], dependencies=[Depends(require_1c_token)])


@router.post("/catalog", response_model=CatalogResult, summary="Каталог: артикул, название, бренд, категория")
def update_catalog(payload: CatalogRequest, dry_run: bool = False, db: Session = Depends(get_db)):
    """Создаёт новые товары и обновляет названия, бренды и категории.

    Новый товар скрыт, пока 1С не пришлёт ему остаток больше нуля.
    `dry_run=true`: только посчитать, что изменится, ничего не записывая.
    """
    return sync_service.sync_catalog(db, payload.items, dry_run=dry_run)


@router.post("/stock", response_model=StockResult, summary="Цена и наличие")
def update_stock(payload: StockRequest, dry_run: bool = False, db: Session = Depends(get_db)):
    """Обновляет остаток и цену по артикулу. Остаток 0 скрывает товар на сайте.

    Неизвестные артикулы не считаются ошибкой, они возвращаются в `unknown_skus`.
    `dry_run=true`: только посчитать, ничего не записывая.
    """
    return sync_service.sync_stock(db, payload.items, dry_run=dry_run)
