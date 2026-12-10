from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.security import hash_password
from app.modules.users import repository as users_repo
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate

from app.core.security import DUMMY_HASH, verify_password

class EmailAlreadyRegistered(Exception):
    pass

class InvalidCredentials(Exception):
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
    
def authenticate(session: Session, email: str, password: str) -> User:
    user = users_repo.get_by_email(session, email.lower())
    if user is None:
        verify_password(password, DUMMY_HASH)  # cegah tebak email lewat selisih waktu
        raise InvalidCredentials()
    if not verify_password(password, user.password_hash) or not user.is_active:
        raise InvalidCredentials()
    return user