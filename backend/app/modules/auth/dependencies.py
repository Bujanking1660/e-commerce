from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.core.security import decode_access_token
from app.db.session import get_session
from app.modules.users import repository as users_repo
from app.modules.users.models import Role, User

bearer = HTTPBearer(auto_error=False)

_unauthorized = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Not authenticated",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    session: Session = Depends(get_session),
) -> User:
    if creds is None:
        raise _unauthorized
    payload = decode_access_token(creds.credentials)
    if payload is None:
        raise _unauthorized
    try:
        user_id = int(payload["sub"])
    except (KeyError, ValueError):
        raise _unauthorized
    user = users_repo.get_by_id(session, user_id)
    if user is None or not user.is_active:
        raise _unauthorized
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != Role.admin:
        raise HTTPException(status_code=403, detail="Forbidden")
    return user