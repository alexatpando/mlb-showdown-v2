"""
Team API routes.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from mlb_showdown.core.schemas import Team
from mlb_showdown.database.connection import get_db
from mlb_showdown.database.repositories import TeamRepository

router = APIRouter()


@router.get("/", response_model=List[Team])
def list_teams(db: Session = Depends(get_db)):
    """
    List all MLB teams.
    
    Returns teams ordered by name.
    """
    repo = TeamRepository(db)
    return repo.get_all()


@router.get("/{team_id}", response_model=Team)
def get_team(
    team_id: int,
    db: Session = Depends(get_db),
):
    """
    Get details for a specific team.
    """
    repo = TeamRepository(db)
    team = repo.get_by_id(team_id)
    
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    return team


@router.get("/by-abbreviation/{abbreviation}", response_model=Team)
def get_team_by_abbreviation(
    abbreviation: str,
    db: Session = Depends(get_db),
):
    """
    Get team by abbreviation (e.g., NYY, BOS, LAD).
    """
    repo = TeamRepository(db)
    team = repo.get_by_abbreviation(abbreviation)
    
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    
    return team

