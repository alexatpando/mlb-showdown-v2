"""
Team Builder API endpoints.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from mlb_showdown.auth.dependencies import CurrentUser
from mlb_showdown.core.schemas import (
    PlayerCardSummary,
    ShowdownTeam,
    ShowdownTeamCreate,
    ShowdownTeamWithRoster,
    TeamExport,
    TeamImport,
    TeamPlayerCreate,
    TeamPlayerUpdate,
    TeamPlayerWithCard,
    TeamValidation,
)
from mlb_showdown.database.connection import get_db
from mlb_showdown.database.repositories import (
    PlayerCardRepository,
    ShowdownTeamRepository,
    TeamPlayerRepository,
)

router = APIRouter()


@router.get("/", response_model=List[ShowdownTeam])
async def list_user_teams(
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Get all teams for the current user.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of user's teams
    """
    team_repo = ShowdownTeamRepository(db)
    teams = team_repo.get_user_teams(current_user.id)
    return [ShowdownTeam.model_validate(team) for team in teams]


@router.post("/", response_model=ShowdownTeam, status_code=status.HTTP_201_CREATED)
async def create_team(
    team_data: ShowdownTeamCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Create a new team for the current user.
    
    Args:
        team_data: Team creation data (name, description)
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created team
    """
    team_repo = ShowdownTeamRepository(db)
    db_team = team_repo.create(
        user_id=current_user.id,
        name=team_data.name,
        description=team_data.description,
    )
    return ShowdownTeam.model_validate(db_team)


@router.get("/{team_id}", response_model=ShowdownTeamWithRoster)
async def get_team(
    team_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Get team with full roster by ID.
    
    Args:
        team_id: Team ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Team with full roster
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team = team_repo.get_with_roster(team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    # Check ownership
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this team",
        )
    
    # Build response with card details
    response_data = ShowdownTeam.model_validate(team).model_dump()
    response_data["team_players"] = []
    
    for tp in team.team_players:
        player_data = {
            "id": tp.id,
            "showdown_team_id": tp.showdown_team_id,
            "player_card_id": tp.player_card_id,
            "batting_order": tp.batting_order,
            "position": tp.position,
            "is_starter": tp.is_starter,
            "created_at": tp.created_at,
            "player_card": {
                "id": tp.player_card.id,
                "player_name": tp.player_card.universal_player.name,
                "season": tp.player_card.season,
                "player_type": tp.player_card.player_type,
                "set_name": tp.player_card.card_set.name,
                "command": tp.player_card.command,
                "outs": tp.player_card.outs,
                "points": tp.player_card.points,
                "speed": tp.player_card.speed,
                "positions": tp.player_card.positions,
                "icons": tp.player_card.icons,
                "image_url": tp.player_card.image_url,
            }
        }
        response_data["team_players"].append(player_data)
    
    return ShowdownTeamWithRoster(**response_data)


@router.put("/{team_id}", response_model=ShowdownTeam)
async def update_team(
    team_id: int,
    team_data: ShowdownTeamCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Update team name and description.
    
    Args:
        team_id: Team ID
        team_data: Updated team data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated team
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team = team_repo.get(team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this team",
        )
    
    updated_team = team_repo.update(
        team_id,
        name=team_data.name,
        description=team_data.description,
    )
    
    return ShowdownTeam.model_validate(updated_team)


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team(
    team_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Delete a team.
    
    Args:
        team_id: Team ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team = team_repo.get(team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this team",
        )
    
    team_repo.delete(team_id)


@router.post("/{team_id}/players", response_model=TeamPlayerWithCard, status_code=status.HTTP_201_CREATED)
async def add_player_to_team(
    team_id: int,
    player_data: TeamPlayerCreate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Add a player card to team roster.
    
    Args:
        team_id: Team ID
        player_data: Player to add (card_id, optional position/batting order)
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Added team player
        
    Raises:
        HTTPException: If team not found, user doesn't own it, roster is full, or over budget
    """
    team_repo = ShowdownTeamRepository(db)
    team_player_repo = TeamPlayerRepository(db)
    card_repo = PlayerCardRepository(db)
    
    # Verify team ownership
    team = team_repo.get(team_id)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this team",
        )
    
    # Check roster limit
    if team.player_count >= 25:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Roster is full (max 25 players)",
        )
    
    # Get card and check points
    card = card_repo.get_by_id(player_data.player_card_id)
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player card not found",
        )
    
    if team.total_points + card.points > 5000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Adding this player would exceed point limit (current: {team.total_points}, card: {card.points})",
        )
    
    # Add player
    team_player = team_player_repo.add_player(
        team_id,
        player_data.player_card_id,
        batting_order=player_data.batting_order,
        position=player_data.position,
        is_starter=player_data.is_starter,
    )
    
    if not team_player:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Player already on roster",
        )
    
    # Recalculate team stats
    team_repo.recalculate_stats(team_id)
    
    # Return with card details
    card = card_repo.get_by_id(team_player.player_card_id)
    response_data = {
        "id": team_player.id,
        "showdown_team_id": team_player.showdown_team_id,
        "player_card_id": team_player.player_card_id,
        "batting_order": team_player.batting_order,
        "position": team_player.position,
        "is_starter": team_player.is_starter,
        "created_at": team_player.created_at,
        "player_card": {
            "id": card.id,
            "player_name": card.universal_player.name,
            "season": card.season,
            "player_type": card.player_type,
            "set_name": card.card_set.name,
            "command": card.command,
            "outs": card.outs,
            "points": card.points,
            "speed": card.speed,
            "positions": card.positions,
            "icons": card.icons,
            "image_url": card.image_url,
        }
    }
    
    return TeamPlayerWithCard(**response_data)


@router.delete("/{team_id}/players/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_player_from_team(
    team_id: int,
    card_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Remove a player from team roster.
    
    Args:
        team_id: Team ID
        card_id: Player card ID to remove
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team_player_repo = TeamPlayerRepository(db)
    
    # Verify team ownership
    team = team_repo.get(team_id)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this team",
        )
    
    # Remove player
    success = team_player_repo.remove_player(team_id, card_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not on roster",
        )
    
    # Recalculate team stats
    team_repo.recalculate_stats(team_id)


@router.put("/{team_id}/players/{card_id}", response_model=TeamPlayerWithCard)
async def update_player_lineup(
    team_id: int,
    card_id: int,
    player_update: TeamPlayerUpdate,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Update player's lineup position, batting order, or starter status.
    
    Args:
        team_id: Team ID
        card_id: Player card ID
        player_update: Updated lineup information
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated team player
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team_player_repo = TeamPlayerRepository(db)
    card_repo = PlayerCardRepository(db)
    
    # Verify team ownership
    team = team_repo.get(team_id)
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this team",
        )
    
    # Update player
    team_player = team_player_repo.update_lineup(
        team_id,
        card_id,
        batting_order=player_update.batting_order,
        position=player_update.position,
        is_starter=player_update.is_starter,
    )
    
    if not team_player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Player not on roster",
        )
    
    # Return with card details
    card = card_repo.get_by_id(team_player.player_card_id)
    response_data = {
        "id": team_player.id,
        "showdown_team_id": team_player.showdown_team_id,
        "player_card_id": team_player.player_card_id,
        "batting_order": team_player.batting_order,
        "position": team_player.position,
        "is_starter": team_player.is_starter,
        "created_at": team_player.created_at,
        "player_card": {
            "id": card.id,
            "player_name": card.universal_player.name,
            "season": card.season,
            "player_type": card.player_type,
            "set_name": card.card_set.name,
            "command": card.command,
            "outs": card.outs,
            "points": card.points,
            "speed": card.speed,
            "positions": card.positions,
            "icons": card.icons,
            "image_url": card.image_url,
        }
    }
    
    return TeamPlayerWithCard(**response_data)


@router.get("/{team_id}/validate", response_model=TeamValidation)
async def validate_team(
    team_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Validate team roster against game rules.
    
    Args:
        team_id: Team ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Validation result with errors and warnings
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team = team_repo.get_with_roster(team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this team",
        )
    
    errors = []
    warnings = []
    
    # Check roster size
    if team.player_count > 25:
        errors.append(f"Roster has {team.player_count} players (max 25)")
    
    # Check point limit
    if team.total_points > 5000:
        errors.append(f"Team has {team.total_points} points (max 5000)")
    
    # Check for minimum pitchers
    pitchers = [tp for tp in team.team_players if tp.player_card.player_type == "PITCHER"]
    if len(pitchers) < 4:
        warnings.append(f"Team has only {len(pitchers)} pitchers (recommended: at least 4)")
    
    # Check for starting pitchers
    starters = [tp for tp in team.team_players if tp.is_starter]
    if len(starters) < 4:
        warnings.append(f"Team has only {len(starters)} starting pitchers (need 4 for full rotation)")
    
    is_valid = len(errors) == 0
    
    return TeamValidation(
        is_valid=is_valid,
        errors=errors,
        warnings=warnings,
        total_points=team.total_points,
        player_count=team.player_count,
    )


@router.get("/{team_id}/export", response_model=TeamExport)
async def export_team(
    team_id: int,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Export team as JSON for sharing.
    
    Args:
        team_id: Team ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Exported team data
        
    Raises:
        HTTPException: If team not found or user doesn't own it
    """
    team_repo = ShowdownTeamRepository(db)
    team = team_repo.get_with_roster(team_id)
    
    if not team:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Team not found",
        )
    
    if team.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this team",
        )
    
    # Build roster data
    roster = []
    for tp in team.team_players:
        roster.append({
            "player_card_id": tp.player_card_id,
            "player_name": tp.player_card.universal_player.name,
            "batting_order": tp.batting_order,
            "position": tp.position,
            "is_starter": tp.is_starter,
        })
    
    return TeamExport(
        team=ShowdownTeam.model_validate(team),
        roster=roster,
    )


@router.post("/import", response_model=ShowdownTeam, status_code=status.HTTP_201_CREATED)
async def import_team(
    team_data: TeamImport,
    current_user: CurrentUser,
    db: Session = Depends(get_db),
):
    """
    Import a team from exported data.
    
    Args:
        team_data: Imported team data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created team
        
    Raises:
        HTTPException: If import data is invalid
    """
    team_repo = ShowdownTeamRepository(db)
    team_player_repo = TeamPlayerRepository(db)
    card_repo = PlayerCardRepository(db)
    
    # Create team
    db_team = team_repo.create(
        user_id=current_user.id,
        name=team_data.team_name,
        description=team_data.description,
    )
    
    # Add players
    for card_id in team_data.player_card_ids:
        # Verify card exists
        card = card_repo.get_by_id(card_id)
        if not card:
            # Rollback and error
            team_repo.delete(db_team.id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Player card {card_id} not found",
            )
        
        # Get lineup data if provided
        lineup_info = {}
        if team_data.lineup_data and str(card_id) in team_data.lineup_data:
            lineup_info = team_data.lineup_data[str(card_id)]
        
        team_player_repo.add_player(
            db_team.id,
            card_id,
            batting_order=lineup_info.get("batting_order"),
            position=lineup_info.get("position"),
            is_starter=lineup_info.get("is_starter", False),
        )
    
    # Recalculate stats
    team_repo.recalculate_stats(db_team.id)
    
    # Return updated team
    updated_team = team_repo.get(db_team.id)
    return ShowdownTeam.model_validate(updated_team)

