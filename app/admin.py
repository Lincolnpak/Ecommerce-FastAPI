from markupsafe import Markup
from sqlalchemy import select
from sqladmin import Admin, ModelView
from sqladmin.filters import BooleanFilter
from sqladmin.authentication import AuthenticationBackend
from starlette.requests import Request
from wtforms import SelectField

from app.config import SECRET_KEY
from app.db import SessionLocal, engine
from app.models import Category, Product, Subcategory, User
from app.services.users import authenticate_user, get_user


class AdminAuth(AuthenticationBackend):

    async def login(self, request: Request) -> bool:
        form = await request.form()
        with SessionLocal() as db:
            user = authenticate_user(db, str(form["username"]), str(form["password"]))
            if user is None or user.role != "admin":
                return False
            request.session["admin_username"] = user.username
        return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        username = request.session.get("admin_username")
        if not username:
            return False
        with SessionLocal() as db:
            user = get_user(db, username)
            return user is not None and user.role == "admin"


def category_choices() -> list[tuple[str, str]]:
    with SessionLocal() as db:
        rows = db.scalars(select(Category).order_by(Category.position))
        return [(c.slug, f"{c.name} ({c.slug})") for c in rows]


def subcategory_choices() -> list[tuple[str, str]]:
    with SessionLocal() as db:
        rows = db.scalars(select(Subcategory).order_by(Subcategory.category_slug, Subcategory.position))
        return [("", "— нет —")] + [(s.slug, f"{s.name} ({s.category_slug})") for s in rows]


def photo_preview(model: Product, attribute: str) -> Markup | str:
    url = model.photo_url
    if not url:
        return "—"
    return Markup('<img src="{}" alt="" style="height:48px;width:48px;object-fit:contain">').format(url)


class ProductAdmin(ModelView, model=Product):
    name = "Товар"
    name_plural = "Товары"
    icon = "fa-solid fa-box"

    column_list = [
        Product.id, Product.photo_url, Product.sku, Product.name, Product.brand,
        Product.category, Product.price, Product.stock, Product.is_active,
    ]
    column_formatters = {Product.photo_url: photo_preview}
    column_formatters_detail = {Product.photo_url: photo_preview}
    column_searchable_list = [Product.name, Product.brand, Product.sku]
    column_sortable_list = [Product.id, Product.name, Product.category, Product.price, Product.stock]
    column_filters = [BooleanFilter(Product.is_active, "Показывается")]
    column_default_sort = [(Product.id, True)]
    page_size = 50

    form_columns = [
        Product.name, Product.brand, Product.category, Product.subcategory,
        Product.price, Product.photo_url, Product.description,
        Product.sku, Product.stock, Product.is_active,
    ]
    form_overrides = {"category": SelectField, "subcategory": SelectField}
    form_args = {
        "category": {"choices": category_choices},
        "subcategory": {"choices": subcategory_choices},
        "photo_url": {"description": "Путь к файлу, например /static/images/01_HP_Victus_15_FB3093DX.webp"},
        "sku": {"description": "Артикул из 1С. Нужен, чтобы 1С нашла этот товар"},
        "stock": {"description": "Остаток. Пусто = 1С не присылала (товар виден), 0 = скрыт"},
        "is_active": {"description": "Снимите галочку, чтобы скрыть товар с сайта вручную"},
    }
    column_labels = {
        Product.name: "Название", Product.brand: "Бренд", Product.category: "Категория",
        Product.subcategory: "Подкатегория", Product.price: "Цена",
        Product.photo_url: "Фото", Product.description: "Описание",
        Product.sku: "Артикул (1С)", Product.stock: "Остаток", Product.is_active: "Показывать на сайте",
        Product.synced_at: "Обновлено из 1С",
    }


class CategoryAdmin(ModelView, model=Category):
    name = "Категория"
    name_plural = "Категории"
    icon = "fa-solid fa-folder"

    column_list = [Category.position, Category.slug, Category.name, Category.image]
    column_default_sort = [(Category.position, False)]
    column_labels = {
        Category.slug: "Код (латиницей)", Category.name: "Название",
        Category.image: "Картинка (файл в static)", Category.position: "Порядок",
    }
    form_include_pk = True
    form_create_rules = ["slug", "name", "image", "position"]
    form_edit_rules = ["name", "image", "position"] 
    can_delete = False


class SubcategoryAdmin(ModelView, model=Subcategory):
    name = "Подкатегория"
    name_plural = "Подкатегории"
    icon = "fa-solid fa-folder-tree"

    column_list = [Subcategory.category_slug, Subcategory.position, Subcategory.slug, Subcategory.name]
    column_default_sort = [(Subcategory.category_slug, False), (Subcategory.position, False)]
    column_searchable_list = [Subcategory.name]
    column_labels = {
        Subcategory.category_slug: "Категория", Subcategory.slug: "Код (латиницей)",
        Subcategory.name: "Название", Subcategory.position: "Порядок",
    }
    form_columns = [Subcategory.category, Subcategory.slug, Subcategory.name, Subcategory.position]
    can_delete = False


class UserAdmin(ModelView, model=User):
    name = "Пользователь"
    name_plural = "Пользователи"
    icon = "fa-solid fa-user"

    column_list = [User.id, User.username, User.role]
    column_searchable_list = [User.username]
    form_columns = [User.role] 
    form_overrides = {"role": SelectField}
    form_args = {"role": {"choices": [("customer", "customer"), ("admin", "admin")]}}
    can_create = False
    can_delete = False


def setup_admin(app) -> None:
    admin = Admin(app, engine, authentication_backend=AdminAuth(secret_key=SECRET_KEY), title="AksShop")
    admin.add_view(ProductAdmin)
    admin.add_view(CategoryAdmin)
    admin.add_view(SubcategoryAdmin)
    admin.add_view(UserAdmin)