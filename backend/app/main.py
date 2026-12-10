from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlmodel import Session

from app.db.session import get_session

from app.modules.auth.router import router as auth_router

from app.modules.catalog.categories.router import admin_router as categories_admin_router
from app.modules.catalog.categories.router import public_router as categories_public_router

app = FastAPI(title="Ecommerce API")

app.include_router(auth_router)

app.include_router(categories_public_router)
app.include_router(categories_admin_router)

@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Ecommerce API", "docs": "/docs"}

@app.get("/health")
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}

