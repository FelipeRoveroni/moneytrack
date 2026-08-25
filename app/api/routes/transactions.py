from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.category import Category
from app.models.transaction import Transaction, TransactionType
from app.schemas.transaction import TransactionCreate, TransactionResponse

router = APIRouter(prefix="/transactions", tags=["Transactions"])
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: DatabaseSession) -> Transaction:
    if payload.category_id is not None and db.get(Category, payload.category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoria não encontrada.",
        )

    transaction = Transaction(**payload.model_dump())
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


@router.get("", response_model=list[TransactionResponse])
def list_transactions(
    db: DatabaseSession,
    transaction_type: Annotated[TransactionType | None, Query(alias="type")] = None,
    category_id: Annotated[int | None, Query(gt=0)] = None,
) -> list[Transaction]:
    query = select(Transaction)

    if transaction_type is not None:
        query = query.where(Transaction.type == transaction_type)
    if category_id is not None:
        query = query.where(Transaction.category_id == category_id)

    query = query.order_by(Transaction.occurred_on.desc(), Transaction.id.desc())
    return list(db.scalars(query))
