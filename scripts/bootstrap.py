"""Подготовка пустой базы при запуске на сервере (идемпотентно, можно запускать при каждом старте).

1. alembic upgrade head       — создаёт/обновляет таблицы
2. категории и товары из data/products.xlsx + фото — только если товаров ещё нет
3. администратор из ADMIN_USERNAME / ADMIN_PASSWORD — только если такого пользователя нет
"""
import os
import subprocess
import sys

from app.db import SessionLocal
from app.models import Product
from app.services.users import create_user, get_user


def run(*args: str) -> None:
    subprocess.run([sys.executable, *args], check=True)


def main() -> None:
    run("-m", "alembic", "upgrade", "head")

    with SessionLocal() as db:
        empty = db.query(Product).first() is None
    if empty:
        run("-m", "scripts.seed_categories")
        run("-m", "scripts.import_products")
        run("-m", "scripts.link_photos")

    username = os.environ.get("ADMIN_USERNAME", "").strip()
    password = os.environ.get("ADMIN_PASSWORD", "")
    if username and password:
        if not 8 <= len(password.encode()) <= 72:
            raise SystemExit("ADMIN_PASSWORD должен быть от 8 до 72 символов.")
        with SessionLocal() as db:
            if get_user(db, username) is None:
                create_user(db, username, password, "admin")
                print(f"Администратор {username} создан.")


if __name__ == "__main__":
    main()
