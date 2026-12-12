"""Схемы Pydantic: какие данные принимают и возвращают эндпоинты обмена с 1С.

Pydantic сам проверяет входящий JSON: типы, длины, неотрицательность.
Если что-то не так, FastAPI отвечает 422 и указывает, в какой позиции списка ошибка.
"""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

# Артикул: строка без пробелов по краям, от 1 до 50 символов (как колонка Product.sku)
Sku = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]

MAX_ITEMS = 5000  # сколько товаров можно прислать за один запрос


# ---------- каталог: артикул, название, бренд, категория ----------

class CatalogItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    sku: Sku
    name: str = Field(min_length=1, max_length=200)
    brand: str | None = Field(default=None, max_length=50)
    category: str | None = Field(default=None, max_length=100, description="Название или код категории сайта")
    subcategory: str | None = Field(default=None, max_length=100, description="Название или код подкатегории")


class CatalogRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "items": [
                        {
                            "sku": "00-0001234",
                            "name": "Мышь Logitech M185 беспроводная",
                            "brand": "Logitech",
                            "category": "Мыши",
                            "subcategory": "",
                        }
                    ]
                }
            ]
        }
    )

    items: list[CatalogItem] = Field(min_length=1, max_length=MAX_ITEMS)


class CatalogResult(BaseModel):
    dry_run: bool
    received: int
    created: int
    updated: int  # включая товары, привязанные по названию
    linked_by_name: int  # старые товары без артикула, которым артикул проставили по точному совпадению названия
    unmapped: list[str]  # категории из 1С, которые не нашлись на сайте (товары попали в "Прочее")


# ---------- цена и наличие: артикул, остаток, цена ----------

class StockItem(BaseModel):
    sku: Sku
    stock: int = Field(ge=0, description="Остаток на складе; 0 скрывает товар на сайте")
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2,
                                  description="Цена. Если не прислать, цена на сайте не меняется")


class StockRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={"examples": [{"items": [{"sku": "00-0001234", "stock": 12, "price": 19.99}]}]}
    )

    items: list[StockItem] = Field(min_length=1, max_length=MAX_ITEMS)


class StockResult(BaseModel):
    dry_run: bool
    received: int
    updated: int
    unknown_skus: list[str]  # артикулы, которых нет на сайте (сначала нужно прислать каталог)
