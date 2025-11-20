"""
Card set API routes.
"""
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from mlb_showdown.core.schemas import CardSet
from mlb_showdown.database.connection import get_db
from mlb_showdown.database.repositories import CardSetRepository

router = APIRouter()


@router.get("/", response_model=List[CardSet])
def list_card_sets(db: Session = Depends(get_db)):
    """
    List all available card sets.
    
    Returns card sets ordered by year.
    """
    repo = CardSetRepository(db)
    return repo.get_all()


@router.get("/{set_id}", response_model=CardSet)
def get_card_set(
    set_id: int,
    db: Session = Depends(get_db),
):
    """
    Get details for a specific card set.
    """
    repo = CardSetRepository(db)
    card_set = repo.get_by_id(set_id)
    
    if not card_set:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Card set not found")
    
    return card_set

