from datetime import timedelta

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User

from app.config import ACCESS_TOKEN_EXPIRE_MINUTES
from app.dependencies import get_current_user
from app.security import create_access_token
from app.services.users import authenticate_user
from app.templating import templates

router = APIRouter()


@router.get("/account", response_class=HTMLResponse)
def account_page(request: Request, user: User | None = Depends(get_current_user)):
    return templates.TemplateResponse(
        name="account.html",
        request=request,
        context={"user": user, "error": None},
    )


@router.post("/account", response_class=HTMLResponse)
def account_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse(
            name="account.html",
            request=request,
            context={"user": None, "error": "Неверный логин или пароль"},
        )
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    response = RedirectResponse(url="/account", status_code=303)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        samesite="lax",
    )
    return response


@router.get("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("access_token")
    return response
