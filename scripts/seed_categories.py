from openpyxl import load_workbook

from app.config import PRODUCTS_FILE
from app.db import SessionLocal
from app.models import Category, Subcategory

# Картинки, которые уже лежат в app/static. Для остальных категорий картинку можно добавить позже в админке.
IMAGES = {
    "keyboards": "keyboards.webp",
    "mice": "mice.webp",
    "headphones": "headsets.webp",
    "laptops": "laptop.png",
    "components": "hardware.png",
    "cameras": "webcams.webp",
}


def main():
    with SessionLocal() as db:
        if db.query(Category).first() is not None:
            print("Категории уже есть в базе, заполнение пропущено.")
            return

        sheet = load_workbook(PRODUCTS_FILE, read_only=True)["Категории"]

        categories: dict[str, Category] = {}
        sub_count = 0
        for slug, name, sub_slug, sub_name, *_ in sheet.iter_rows(min_row=2, values_only=True):
            if not name:  # служебные строки внизу листа («Итого…») пропускаем
                continue

            if slug not in categories:
                categories[slug] = Category(
                    slug=slug, name=name, image=IMAGES.get(slug), position=len(categories) + 1
                )
                db.add(categories[slug])

            if sub_slug:
                sub_count += 1
                db.add(
                    Subcategory(
                        category_slug=slug, slug=sub_slug, name=sub_name, position=sub_count
                    )
                )

        db.commit()
        print(f"Категорий: {len(categories)}, подкатегорий: {sub_count}")


main()