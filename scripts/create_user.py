import getpass

from app.db import SessionLocal
from app.services.users import create_user, get_user


def main():
    username = input("Логин: ").strip()
    password = getpass.getpass("Пароль (от 8 до 72 символов, при вводе не виден): ")
    role = input("Роль (customer или admin) [customer]: ").strip() or "customer"

    if role not in ("customer", "admin"):
        raise SystemExit("Роль должна быть customer или admin.")
    if not 8 <= len(password.encode()) <= 72:
        raise SystemExit("Пароль должен быть от 8 до 72 символов.")

    with SessionLocal() as db:
        if get_user(db, username):
            raise SystemExit(f"Пользователь {username} уже существует.")
        create_user(db, username, password, role)

    print(f"Пользователь {username} ({role}) создан.")


main()