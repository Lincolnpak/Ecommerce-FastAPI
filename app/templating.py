from fastapi.templating import Jinja2Templates
from app.config import TEMPLATES_DIR

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

templates.env.globals["shop"] = {
    "name": "AksShop",
    "about": "Компьютерная техника и аксессуары.",
    "address": "Адресс",
    "phone": "+992000000",
    "hours": "9:00-18:00",
}
