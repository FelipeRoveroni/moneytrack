from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryResponse

router = APIRouter(prefix="/categories", tags=["Categories"])
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreate, db: DatabaseSession) -> Category:
    category = Category(**payload.model_dump())
    db.add(category)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma categoria com este nome.",
        ) from exc

    db.refresh(category)
    return category


@router.get("", response_model=list[CategoryResponse])
def list_categories(db: DatabaseSession) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)))

