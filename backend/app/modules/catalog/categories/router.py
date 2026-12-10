from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlmodel import Session

from app.db.session import get_session
from app.modules.auth.dependencies import require_admin
from app.modules.catalog.categories import repository as repo
from app.modules.catalog.categories import service
from app.modules.catalog.categories.schemas import (
    CategoryCreate,
    CategoryRead,
    CategoryUpdate,
)

public_router = APIRouter(prefix="/categories", tags=["categories"])
admin_router = APIRouter(
    prefix="/admin/categories",
    tags=["admin: categories"],
    dependencies=[Depends(require_admin)],
)
@public_router.get("/{slug}", response_model=CategoryRead)
def get_category(slug: str, session: Session = Depends(get_session)):
    category = repo.get_by_slug(session, slug)
    if category is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    return category

@public_router.get("", response_model=list[CategoryRead])
def list_categories(session: Session = Depends(get_session)):
    return repo.list_all(session)


@admin_router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(data: CategoryCreate, session: Session = Depends(get_session)):
    try:
        return service.create_category(session, data)
    except service.SlugTaken:
        raise HTTPException(status_code=409, detail="Kategori dengan nama itu sudah ada")
    except service.InvalidCategory as e:
        raise HTTPException(status_code=422, detail=e.message)


@admin_router.patch("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: int, data: CategoryUpdate, session: Session = Depends(get_session)
):
    try:
        return service.update_category(session, category_id, data)
    except service.CategoryNotFound:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    except service.InvalidCategory as e:
        raise HTTPException(status_code=422, detail=e.message)


@admin_router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, session: Session = Depends(get_session)):
    try:
        service.delete_category(session, category_id)
    except service.CategoryNotFound:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    except service.CategoryInUse:
        raise HTTPException(
            status_code=409, detail="Kategori masih punya sub-kategori atau produk"
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)