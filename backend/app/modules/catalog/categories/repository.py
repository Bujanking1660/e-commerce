from sqlmodel import Session, select

from app.modules.catalog.models import Category, Product


def get(session: Session, category_id: int) -> Category | None:
    return session.get(Category, category_id)


def get_by_slug(session: Session, slug: str) -> Category | None:
    return session.exec(select(Category).where(Category.slug == slug)).first()


def list_all(session: Session) -> list[Category]:
    return list(session.exec(select(Category).order_by(Category.name)).all())


def has_children(session: Session, category_id: int) -> bool:
    stmt = select(Category.id).where(Category.parent_id == category_id)
    return session.exec(stmt).first() is not None


def has_products(session: Session, category_id: int) -> bool:
    stmt = select(Product.id).where(Product.category_id == category_id)
    return session.exec(stmt).first() is not None


def save(session: Session, category: Category) -> Category:
    session.add(category)
    session.commit()
    session.refresh(category)
    return category


def delete(session: Session, category: Category) -> None:
    session.delete(category)
    session.commit() 