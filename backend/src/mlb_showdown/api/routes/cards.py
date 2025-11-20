"""
Card browsing API routes.
"""
import math
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from mlb_showdown.core.schemas import (
    CardFilters,
    PaginatedPlayerCards,
    PlayerCard,
    PlayerCardSummary,
    PlayerCardWithDetails,
)
from mlb_showdown.database.connection import get_db
from mlb_showdown.database.repositories import PlayerCardRepository
from mlb_showdown.cards.renderer import CardRenderer
from mlb_showdown.cards.cache import ImageCache

router = APIRouter()


@router.get("/", response_model=PaginatedPlayerCards)
def list_cards(
    search: str = Query(None, description="Search player names"),
    set_id: int = Query(None, description="Filter by card set ID"),
    season: int = Query(None, description="Filter by season year"),
    player_type: str = Query(None, description="Filter by player type (HITTER/PITCHER)"),
    team_abbreviation: str = Query(None, description="Filter by team abbreviation"),
    min_points: int = Query(None, description="Minimum point value"),
    max_points: int = Query(None, description="Maximum point value"),
    min_command: int = Query(None, description="Minimum command/on-base"),
    max_command: int = Query(None, description="Maximum command/on-base"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db),
):
    """
    List player cards with filtering and pagination.
    
    Supports filtering by:
    - Search term (player name)
    - Card set
    - Season year
    - Player type (hitter/pitcher)
    - Team
    - Point range
    - Command range
    """
    filters = CardFilters(
        search=search,
        set_id=set_id,
        season=season,
        player_type=player_type,
        team_abbreviation=team_abbreviation,
        min_points=min_points,
        max_points=max_points,
        min_command=min_command,
        max_command=max_command,
        page=page,
        page_size=page_size,
    )
    
    repo = PlayerCardRepository(db)
    cards, total = repo.get_all_with_filters(filters)
    
    # Convert to summary format
    summaries = []
    for card in cards:
        summary = PlayerCardSummary(
            id=card.id,
            player_name=card.universal_player.name,
            season=card.season,
            player_type=card.player_type,
            set_name=card.card_set.name,
            command=card.command,
            outs=card.outs,
            points=card.points,
            speed=card.speed,
            positions=card.positions,
            icons=card.icons,
            image_url=card.image_url,
        )
        summaries.append(summary)
    
    pages = math.ceil(total / page_size)
    
    return PaginatedPlayerCards(
        items=summaries,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{card_id}", response_model=PlayerCardWithDetails)
def get_card(
    card_id: int,
    db: Session = Depends(get_db),
):
    """
    Get detailed information for a specific card.
    """
    repo = PlayerCardRepository(db)
    card = repo.get_by_id(card_id)
    
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    
    return card


@router.get("/{card_id}/image")
async def get_card_image(
    card_id: int,
    db: Session = Depends(get_db),
):
    """
    Get the image for a specific card.
    
    Returns the card image as a PNG file. Images are cached for performance.
    """
    repo = PlayerCardRepository(db)
    card = repo.get_by_id(card_id)
    
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    
    # Initialize cache and renderer
    cache = ImageCache()
    
    # Check cache first
    cached_image = cache.get(card.id, card.card_set.name)
    if cached_image:
        return Response(content=cached_image, media_type="image/png")
    
    # Generate new image
    try:
        renderer = CardRenderer()
        image_bytes = renderer.render_card(
            card=card,
            card_set=card.card_set,
            player=card.universal_player,
            team=card.universal_player.team if card.universal_player else None
        )
        
        # Cache the generated image
        cache.set(card.id, card.card_set.name, image_bytes)
        
        return Response(content=image_bytes, media_type="image/png")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate card image: {str(e)}"
        )

