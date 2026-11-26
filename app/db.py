from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

engine = create_engine("sqlite:///data/shop.db", connect_args={"check_same_thread": False})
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
    