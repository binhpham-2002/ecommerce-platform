from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user_id
from app.database.session import get_db
from app.schemas.product import (
    CategoryCreateRequest,
    CategoryResponse,
    ProductCreateRequest,
    ProductListResponse,
    ProductResponse,
    ProductUpdateRequest,
)
from app.services.product_service import (
    create_category,
    create_product,
    delete_product,
    get_product,
    list_categories,
    list_products,
    update_product,
)

router = APIRouter()


# ── Category endpoints ────────────────────────────────────


@router.post("/categories", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category_endpoint(
    body: CategoryCreateRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return create_category(body, db)


@router.get("/categories", response_model=list[CategoryResponse])
def list_categories_endpoint(db: Session = Depends(get_db)):
    return list_categories(db)


# ── Product endpoints ─────────────────────────────────────


@router.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product_endpoint(
    body: ProductCreateRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return create_product(body, db)


@router.get("/products", response_model=ProductListResponse)
def list_products_endpoint(
    category_id: int | None = None,
    search: str | None = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    products, total = list_products(db, category_id, search, skip, limit)
    return ProductListResponse(products=products, total=total)


@router.get("/products/{product_id}", response_model=ProductResponse)
def get_product_endpoint(product_id: int, db: Session = Depends(get_db)):
    return get_product(product_id, db)


@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product_endpoint(
    product_id: int,
    body: ProductUpdateRequest,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    return update_product(product_id, body, db)


@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product_endpoint(
    product_id: int,
    db: Session = Depends(get_db),
    user_id: int = Depends(get_current_user_id),
):
    delete_product(product_id, db)
