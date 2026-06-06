from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.product import Category, Product
from app.schemas.product import CategoryCreateRequest, ProductCreateRequest, ProductUpdateRequest


# ── Category ──────────────────────────────────────────────


def create_category(body: CategoryCreateRequest, db: Session) -> Category:
    if db.query(Category).filter(Category.name == body.name).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category already exists")

    category = Category(name=body.name, description=body.description)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


def list_categories(db: Session) -> list[Category]:
    return db.query(Category).all()


# ── Product ───────────────────────────────────────────────


def create_product(body: ProductCreateRequest, db: Session) -> Product:
    if not db.get(Category, body.category_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    product = Product(
        name=body.name,
        description=body.description,
        price=body.price,
        stock=body.stock,
        category_id=body.category_id,
        image_url=body.image_url,
        is_active=body.is_active,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def get_product(product_id: int, db: Session) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


def list_products(
    db: Session,
    category_id: int | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 20,
) -> tuple[list[Product], int]:
    query = db.query(Product)

    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    if search:
        query = query.filter(Product.name.ilike(f"%{search}%"))

    total = query.count()
    products = query.offset(skip).limit(limit).all()
    return products, total


def update_product(product_id: int, body: ProductUpdateRequest, db: Session) -> Product:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if body.category_id is not None and not db.get(Category, body.category_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


def delete_product(product_id: int, db: Session) -> None:
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    db.delete(product)
    db.commit()
