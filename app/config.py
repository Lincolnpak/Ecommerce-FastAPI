import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent      # .../shop/app
ROOT_DIR = BASE_DIR.parent                      # .../shop
DATA_DIR = ROOT_DIR / "data"

TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

PRODUCTS_FILE = DATA_DIR / "products.xlsx"

SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Токен, который 1С присылает в заголовке Authorization: Bearer <токен>.
# Пусто = обмен с 1С выключен (эндпоинты отвечают 503).
ONEC_API_TOKEN = os.environ.get("ONEC_API_TOKEN", "")
