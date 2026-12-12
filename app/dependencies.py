import secrets

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app import config
from app.db import get_db
from app.models import User
from app.security import decode_token
from app.services.users import get_user


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User | None:
    token = request.cookies.get("access_token")
    if not token:
        return None
    username = decode_token(token)
    if username is None:
        return None
    return get_user(db, username)


bearer_scheme = HTTPBearer(auto_error=False)  # auto_error=False: ошибку 401 формируем сами


def require_1c_token(creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> None:
    """Пропускает только запросы с правильным токеном 1С в заголовке Authorization: Bearer ..."""
    if not config.ONEC_API_TOKEN:
        raise HTTPException(status_code=503, detail="Обмен с 1С не настроен")
    # compare_digest сравнивает за одинаковое время, чтобы токен нельзя было подобрать по скорости ответа
    if creds is None or not secrets.compare_digest(
        creds.credentials.encode(), config.ONEC_API_TOKEN.encode()
    ):
        raise HTTPException(status_code=401, detail="Неверный токен", headers={"WWW-Authenticate": "Bearer"})
