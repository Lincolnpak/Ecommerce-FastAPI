import os

from dotenv import load_dotenv

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///data/shop.db")
# Neon, Render и др. выдают адрес вида postgresql://... — SQLAlchemy нужен драйвер psycopg
if DATABASE_URL.startswith(("postgres://", "postgresql://")):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL.split("://", 1)[1]

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)
if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def _unicode_lower(dbapi_connection, connection_record):
        # Встроенный lower() в SQLite понимает только латиницу («Ноутбук» не станет «ноутбук»).
        # Подменяем его версией из Python, которая понимает и кириллицу.
        dbapi_connection.create_function("lower", 1, lambda s: s.lower() if s is not None else None)

class Base(DeclarativeBase):
    pass
def get_db():
    with SessionLocal() as db:
        yield db
    