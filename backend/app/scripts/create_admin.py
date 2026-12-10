import getpass
import sys

from sqlmodel import Session

from app.core.security import hash_password
from app.db.session import engine
from app.modules.users import repository as users_repo
from app.modules.users.models import Role, User


def main() -> None:
    email = input("Admin email: ").strip().lower()
    full_name = input("Full name: ").strip()
    password = getpass.getpass("Password (min 5 karakter): ")

    if not email or not full_name:
        sys.exit("Email dan nama wajib diisi.")
    if len(password) < 5:
        sys.exit("Password minimal 12 karakter.")

    with Session(engine) as session:
        if users_repo.get_by_email(session, email):
            sys.exit("Email sudah terdaftar.")
        users_repo.create(
            session,
            User(
                email=email,
                full_name=full_name,
                password_hash=hash_password(password),
                role=Role.admin,
            ),
        )
    print(f"Admin {email} dibuat.")


if __name__ == "__main__":
    main()