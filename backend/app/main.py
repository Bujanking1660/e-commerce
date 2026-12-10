from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlmodel import Session

from app.db.session import get_session

from app.modules.auth.router import router as auth_router

app = FastAPI(title="Ecommerce API")
app.include_router(auth_router)

@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Ecommerce API", "docs": "/docs"}

@app.get("/health")
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}