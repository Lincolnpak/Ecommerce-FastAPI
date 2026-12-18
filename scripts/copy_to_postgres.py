"""Одноразовый перенос ВСЕХ данных из локальной SQLite-базы в базу из DATABASE_URL (например, Neon).

Запуск (из папки проекта, где лежит data/shop.db):
    set DATABASE_URL=postgresql://...        (Windows cmd)
    python -m scripts.copy_to_postgres

Что делает: создаёт таблицы в целевой базе (alembic upgrade head) и копирует строки.
Если в целевой базе уже есть товары — ничего не трогает.
"""
import os
import subprocess
import sys

from sqlalchemy import create_engine, func, select, text

from app.db import Base, DATABASE_URL, engine as target
import app.models  # noqa: F401

SOURCE = os.environ.get("SOURCE_DB", "data/shop.db")


def main() -> None:
    if DATABASE_URL.startswith("sqlite") and "SOURCE_DB" not in os.environ:
        raise SystemExit("Не задана DATABASE_URL (адрес целевой PostgreSQL).")
    if not os.path.exists(SOURCE):
        raise SystemExit(f"Нет файла {SOURCE}")

    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)

    source = create_engine(f"sqlite:///{SOURCE}")
    products = Base.metadata.tables["products"]
    with target.connect() as t:
        if t.scalar(select(func.count()).select_from(products)):
            raise SystemExit("В целевой базе уже есть товары — перенос пропущен.")

    with source.connect() as s, target.begin() as t:
        for table in Base.metadata.sorted_tables:
            rows = [dict(r._mapping) for r in s.execute(select(table))]
            if rows:
                t.execute(table.insert(), rows)
            print(f"{table.name}: {len(rows)}")
            if target.dialect.name == "postgresql" and "id" in table.c and rows:
                t.execute(text(
                    f"SELECT setval(pg_get_serial_sequence('{table.name}', 'id'), "
                    f"(SELECT MAX(id) FROM {table.name}))"
                ))
    print("Готово.")


main()
