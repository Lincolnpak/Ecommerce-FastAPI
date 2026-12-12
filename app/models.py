from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, String, Numeric, UniqueConstraint, Text, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    brand: Mapped[str|None] = mapped_column(String(50), index=True)
    category: Mapped[str] = mapped_column(String(30), index=True)
    subcategory: Mapped[str|None] = mapped_column(String(30), index=True)
    price: Mapped[Decimal|None] = mapped_column(Numeric(10, 2))
    photo_url: Mapped[str|None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)

    # --- поля для обмена с 1С ---
    sku: Mapped[str | None] = mapped_column(String(50), unique=True, index=True)  # артикул из 1С
    stock: Mapped[int | None] = mapped_column()  # остаток; None = "1С ещё не присылала", товар виден
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())  # ручное скрытие
    synced_at: Mapped[datetime | None] = mapped_column(DateTime)  # когда последний раз обновлялся из 1С

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20), default="customer")

class CartItem(Base):
    __tablename__ = "cart_items"
    __table_args__ = (UniqueConstraint("user_id", "product_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"))
    quantity: Mapped[int] = mapped_column(default=1)

    product: Mapped[Product] = relationship()

class Category(Base):
    __tablename__ = "categories"

    slug: Mapped[str] = mapped_column(String(30), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    image: Mapped[str | None] = mapped_column(String(200)) 
    position: Mapped[int] = mapped_column(default=0) 

    subcategories: Mapped[list["Subcategory"]] = relationship(
        back_populates="category", order_by="Subcategory.position"
    )

    def __str__(self) -> str:
        return self.name


class Subcategory(Base):
    __tablename__ = "subcategories"
    __table_args__ = (UniqueConstraint("category_slug", "slug"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    category_slug: Mapped[str] = mapped_column(ForeignKey("categories.slug", ondelete="CASCADE"))
    slug: Mapped[str] = mapped_column(String(30))
    name: Mapped[str] = mapped_column(String(100))
    position: Mapped[int] = mapped_column(default=0)

    category: Mapped[Category] = relationship(back_populates="subcategories")

    def __str__(self) -> str:
        return self.name