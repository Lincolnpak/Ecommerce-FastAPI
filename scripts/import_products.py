from decimal import Decimal

from openpyxl import load_workbook

from app.config import PRODUCTS_FILE
from app.db import SessionLocal
from app.models import Product


def main():

    with SessionLocal() as db:
        if db.query(Product).first() is not None:
            print("Товары уже есть в базе, импорт пропущен.")
            return

        sheet = load_workbook(PRODUCTS_FILE, read_only=True)["Прайс"]

        count = 0
        for id_, name, brand, category, subcategory, price, photo in sheet.iter_rows(
            min_row=2, values_only=True
        ):
            if category is None:
                raise ValueError(f"У товара с ID={id_} ({name}) не указана категория")

            product = Product(
                name=name,
                brand=brand,
                category=category,
                subcategory=subcategory,
                price=Decimal(str(price)),
                photo_url=photo,
            )
            db.add(product)
            count += 1

        db.commit()
        print(f"Импортировано товаров: {count}")


main()