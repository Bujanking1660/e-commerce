from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlmodel import Session

from app.db.session import get_session

app = FastAPI(title="Ecommerce API")

@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Ecommerce API", "docs": "/docs"}

@app.get("/health")
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}