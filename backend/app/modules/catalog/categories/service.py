from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.core.text import slugify
from app.modules.catalog.categories import repository as repo
from app.modules.catalog.categories.schemas import CategoryCreate, CategoryUpdate
from app.modules.catalog.models import Category


class CategoryNotFound(Exception):
    pass


class SlugTaken(Exception):
    pass


class InvalidCategory(Exception):
    def __init__(self, message: str):
        self.message = message


class CategoryInUse(Exception):
    pass


def _validate_parent(session: Session, parent_id: int | None, self_id: int | None) -> None:
    if parent_id is None:
        return
    if parent_id == self_id:
        raise InvalidCategory("Kategori tidak boleh menjadi induk dirinya sendiri")
    parent = repo.get(session, parent_id)
    if parent is None:
        raise InvalidCategory("Kategori induk tidak ditemukan")
    if parent.parent_id is not None:
        raise InvalidCategory("Sub-kategori hanya boleh satu tingkat")
    if self_id is not None and repo.has_children(session, self_id):
        raise InvalidCategory("Kategori yang punya sub-kategori tidak bisa dijadikan sub-kategori")


def create_category(session: Session, data: CategoryCreate) -> Category:
    name = data.name.strip()
    slug = slugify(name)
    if not slug:
        raise InvalidCategory("Nama kategori tidak valid")
    if repo.get_by_slug(session, slug):
        raise SlugTaken()
    _validate_parent(session, data.parent_id, None)
    try:
        return repo.save(session, Category(name=name, slug=slug, parent_id=data.parent_id))
    except IntegrityError:
        session.rollback()
        raise SlugTaken()


def update_category(session: Session, category_id: int, data: CategoryUpdate) -> Category:
    category = repo.get(session, category_id)
    if category is None:
        raise CategoryNotFound()

    changes = data.model_dump(exclude_unset=True)
    if "parent_id" in changes:
        _validate_parent(session, changes["parent_id"], category.id)
        category.parent_id = changes["parent_id"]
    if changes.get("name"):
        category.name = changes["name"].strip()  # slug sengaja tidak berubah (URL stabil)
    return repo.save(session, category)


def delete_category(session: Session, category_id: int) -> None:
    category = repo.get(session, category_id)
    if category is None:
        raise CategoryNotFound()
    if repo.has_children(session, category_id) or repo.has_products(session, category_id):
        raise CategoryInUse()
    repo.delete(session, category)