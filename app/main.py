from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.routes import auth, cart, pages
from app.admin import setup_admin

app = FastAPI()
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
setup_admin(app)

app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(cart.router)
