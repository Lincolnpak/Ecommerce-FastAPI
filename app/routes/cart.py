from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.services import cart as cart_service
from app.templating import templates

router = APIRouter(prefix="/cart", tags=["cart"])


async def read_product_id(request: Request) -> int | None:
    """Достаёт product_id из JSON-тела запроса. None, если его нет или это не число."""
    try:
        body = await request.json()
        return int(body.get("product_id"))
    except (ValueError, TypeError, AttributeError):
        return None


@router.get("", response_class=HTMLResponse)
def cart_page(
    request: Request,
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not user:
        return RedirectResponse(url="/account", status_code=303)
    items = cart_service.get_cart_items(db, user.id)
    return templates.TemplateResponse(
        name="cart.html",
        request=request,
        context={"user": user, "items": items, "total": cart_service.get_total(items)},
    )


@router.post("/add")
async def cart_add(
    request: Request,
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not user:
        return JSONResponse(status_code=401, content={"detail": "Нужно войти в аккаунт"})
    product_id = await read_product_id(request)
    if product_id is None:
        return JSONResponse(status_code=400, content={"detail": "product_id обязателен"})
    if not cart_service.add_to_cart(db, user.id, product_id):
        return JSONResponse(status_code=404, content={"detail": "Товар не найден"})
    return {"status": "ok"}


@router.post("/remove")
async def cart_remove(
    request: Request,
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not user:
        return JSONResponse(status_code=401, content={"detail": "Нужно войти в аккаунт"})
    product_id = await read_product_id(request)
    if product_id is None:
        return JSONResponse(status_code=400, content={"detail": "product_id обязателен"})
    cart_service.remove_from_cart(db, user.id, product_id)
    return {"status": "ok"}