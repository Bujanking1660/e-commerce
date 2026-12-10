from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.security import hash_password
from app.modules.users import repository as users_repo
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate


class EmailAlreadyRegistered(Exception):
    pass


def register_user(session: Session, data: UserCreate) -> User:
    email = data.email.lower()
    if users_repo.get_by_email(session, email):
        raise EmailAlreadyRegistered()

    user = User(
        email=email,
        full_name=data.full_name.strip(),
        password_hash=hash_password(data.password),
    )
    try:
        return users_repo.create(session, user)
    except IntegrityError:  # dua request bersamaan dengan email sama
        session.rollback()
        raise EmailAlreadyRegistered()