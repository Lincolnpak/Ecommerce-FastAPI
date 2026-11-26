from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.dependencies import get_current_user
from app.models import User
from app.services import categories, products
from app.templating import templates

router = APIRouter()

PER_PAGE = 24


def parse_price(value: str) -> Decimal | None:
    try:
        price = Decimal(value.strip().replace(",", "."))
    except InvalidOperation:
        return None
    return price if price.is_finite() and price >= 0 else None


def page_window(page: int, pages: int, span: int = 2) -> list[int | None]:
    """Номера страниц для пагинации: 1 ... 4 5 [6] 7 8 ... 27 (None = многоточие)."""
    numbers = [n for n in range(1, pages + 1) if n in (1, pages) or abs(n - page) <= span]
    result: list[int | None] = []
    previous = 0
    for n in numbers:
        if n - previous > 1:
            result.append(None)
        result.append(n)
        previous = n
    return result


def chip_url(request: Request, sub: str) -> str:
    params = [(k, v) for k, v in request.query_params.multi_items() if k not in ("page", "sub")]
    if sub:
        params.append(("sub", sub))
    return "?" + urlencode(params) if params else request.url.path


def render_catalog(
    request: Request,
    db: Session,
    user: User | None,
    *,
    title: str,
    category: str | None,
    subcategory: str | None = None,
    chips: list[dict] | None = None,
    q: str,
    min_price: str,
    max_price: str,
    page: int,
):
    q = q.strip()[:100]
    result = products.search_products(
        db,
        category=category,
        subcategory=subcategory,
        q=q,
        min_price=parse_price(min_price),
        max_price=parse_price(max_price),
        page=page,
        per_page=PER_PAGE,
    )
    # Параметры текущего адреса без номера страницы: ссылки пагинации сохраняют поиск и фильтры
    query_string = urlencode([(k, v) for k, v in request.query_params.multi_items() if k != "page"])
    return templates.TemplateResponse(
        name="products.html",
        request=request,
        context={
            "user": user,
            "products": result.items,
            "Title": title,
            "chips": chips or [],
            "q": q,
            "min_price": min_price,
            "max_price": max_price,
            "total": result.total,
            "page": result.page,
            "pages": result.pages,
            "page_numbers": page_window(result.page, result.pages),
            "query_string": query_string,
        },
    )


@router.get("/", response_class=HTMLResponse)
def home(
    request: Request,
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return templates.TemplateResponse(
        name="index.html",
        request=request,
        context={"user": user, "categories": categories.get_all(db)},
    )


@router.get("/category/{category}", response_class=HTMLResponse)
def category_page(
    request: Request,
    category: str,
    sub: str = "",
    q: str = "",
    min_price: str = "",
    max_price: str = "",
    page: int = Query(1, ge=1),
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cat = categories.get_by_slug(db, category)
    if cat is None:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    known = {s.slug for s in cat.subcategories}
    if sub not in known:
        sub = ""  # неизвестную подкатегорию из адреса игнорируем

    counts = categories.count_by_subcategory(db, category)
    chips = [{"name": "Все", "count": sum(counts.values()), "url": chip_url(request, ""), "active": sub == ""}]
    for s in cat.subcategories:
        if s.slug in counts:
            chips.append(
                {"name": s.name, "count": counts[s.slug], "url": chip_url(request, s.slug), "active": sub == s.slug}
            )

    return render_catalog(
        request, db, user, title=cat.name, category=category, subcategory=sub or None,
        chips=chips if len(chips) > 2 else [],  # если подкатегорий нет или она одна — кнопки не нужны
        q=q, min_price=min_price, max_price=max_price, page=page,
    )


@router.get("/search", response_class=HTMLResponse)
def search_page(
    request: Request,
    q: str = "",
    min_price: str = "",
    max_price: str = "",
    page: int = Query(1, ge=1),
    user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return render_catalog(
        request, db, user, title="Поиск", category=None,
        q=q, min_price=min_price, max_price=max_price, page=page,
    )
