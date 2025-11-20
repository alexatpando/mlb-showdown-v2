"""
Seed the database with initial card sets, teams, and sample player cards.

This script populates the database with:
- MLB Showdown card sets (2000, 2001, 2004, 2005, Classic, Expanded)
- MLB teams with branding
- Sample player cards from the 2001 set

Run this script after creating the database and running migrations.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from datetime import datetime

from sqlalchemy.orm import Session

from mlb_showdown.database.connection import SessionLocal, engine
from mlb_showdown.database import models
from mlb_showdown.database.repositories import (
    UserRepository, 
    ShowdownTeamRepository, 
    TeamPlayerRepository,
    PlayerCardRepository
)
from mlb_showdown.cards.calculator import CardCalculator
from mlb_showdown.cards.models import PlayerStats
from mlb_showdown.cards.constants import PlayerType, SetYear
from mlb_showdown.auth.auth import get_password_hash
from player_data import get_player_data, get_set_distribution


def seed_card_sets(db: Session):
    """Seed MLB Showdown card sets."""
    print("Seeding card sets...")
    
    sets_data = [
        {
            "name": "2000",
            "year": 2000,
            "description": "Original MLB Showdown set from 2000",
            "is_expanded": False,
            "chart_max": 20,
        },
        {
            "name": "2001",
            "year": 2001,
            "description": "MLB Showdown 2001 Base Set",
            "is_expanded": False,
            "chart_max": 20,
        },
        {
            "name": "2004",
            "year": 2004,
            "description": "MLB Showdown 2004 Base Set",
            "is_expanded": False,
            "chart_max": 20,
        },
        {
            "name": "2005",
            "year": 2005,
            "description": "MLB Showdown 2005 Base Set",
            "is_expanded": True,
            "chart_max": 30,
        },
        {
            "name": "CLASSIC",
            "year": None,
            "description": "Classic style cards with traditional mechanics",
            "is_expanded": False,
            "chart_max": 20,
        },
        {
            "name": "EXPANDED",
            "year": None,
            "description": "Expanded format with charts up to 30",
            "is_expanded": True,
            "chart_max": 30,
        },
    ]
    
    for set_data in sets_data:
        existing = db.query(models.CardSet).filter(
            models.CardSet.name == set_data["name"]
        ).first()
        
        if not existing:
            card_set = models.CardSet(**set_data)
            db.add(card_set)
            print(f"  Added set: {set_data['name']}")
    
    db.commit()
    print("Card sets seeded successfully!")


def seed_teams(db: Session):
    """Seed MLB teams."""
    print("Seeding MLB teams...")
    
    teams_data = [
        # American League East
        {"name": "Baltimore Orioles", "abbreviation": "BAL", "city": "Baltimore",
         "primary_color": "#DF4601", "secondary_color": "#000000", "league": "AL", "division": "East",
         "logo_url": "/static/team_logos/BAL.png"},
        {"name": "Boston Red Sox", "abbreviation": "BOS", "city": "Boston",
         "primary_color": "#BD3039", "secondary_color": "#0C2340", "league": "AL", "division": "East",
         "logo_url": "/static/team_logos/BOS.png"},
        {"name": "New York Yankees", "abbreviation": "NYY", "city": "New York", 
         "primary_color": "#003087", "secondary_color": "#E4002B", "league": "AL", "division": "East",
         "logo_url": "/static/team_logos/NYY.png"},
        {"name": "Tampa Bay Rays", "abbreviation": "TB", "city": "Tampa Bay",
         "primary_color": "#092C5C", "secondary_color": "#8FBCE6", "league": "AL", "division": "East",
         "logo_url": "/static/team_logos/TB.png"},
        {"name": "Toronto Blue Jays", "abbreviation": "TOR", "city": "Toronto",
         "primary_color": "#134A8E", "secondary_color": "#1D2D5C", "league": "AL", "division": "East",
         "logo_url": "/static/team_logos/TOR.png"},
        
        # American League Central
        {"name": "Chicago White Sox", "abbreviation": "CHW", "city": "Chicago",
         "primary_color": "#27251F", "secondary_color": "#C4CED4", "league": "AL", "division": "Central",
         "logo_url": "/static/team_logos/CHW.png"},
        {"name": "Cleveland Guardians", "abbreviation": "CLE", "city": "Cleveland",
         "primary_color": "#00385D", "secondary_color": "#E50022", "league": "AL", "division": "Central",
         "logo_url": "/static/team_logos/CLE.png"},
        {"name": "Detroit Tigers", "abbreviation": "DET", "city": "Detroit",
         "primary_color": "#0C2340", "secondary_color": "#FA4616", "league": "AL", "division": "Central",
         "logo_url": "/static/team_logos/DET.png"},
        {"name": "Kansas City Royals", "abbreviation": "KC", "city": "Kansas City",
         "primary_color": "#004687", "secondary_color": "#BD9B60", "league": "AL", "division": "Central",
         "logo_url": "/static/team_logos/KC.png"},
        {"name": "Minnesota Twins", "abbreviation": "MIN", "city": "Minneapolis",
         "primary_color": "#002B5C", "secondary_color": "#D31145", "league": "AL", "division": "Central",
         "logo_url": "/static/team_logos/MIN.png"},
        
        # American League West
        {"name": "Houston Astros", "abbreviation": "HOU", "city": "Houston",
         "primary_color": "#002D62", "secondary_color": "#EB6E1F", "league": "AL", "division": "West",
         "logo_url": "/static/team_logos/HOU.png"},
        {"name": "Los Angeles Angels", "abbreviation": "LAA", "city": "Anaheim",
         "primary_color": "#BA0021", "secondary_color": "#003263", "league": "AL", "division": "West",
         "logo_url": "/static/team_logos/LAA.png"},
        {"name": "Oakland Athletics", "abbreviation": "OAK", "city": "Oakland",
         "primary_color": "#003831", "secondary_color": "#EFB21E", "league": "AL", "division": "West",
         "logo_url": "/static/team_logos/OAK.png"},
        {"name": "Seattle Mariners", "abbreviation": "SEA", "city": "Seattle",
         "primary_color": "#0C2C56", "secondary_color": "#005C5C", "league": "AL", "division": "West",
         "logo_url": "/static/team_logos/SEA.png"},
        {"name": "Texas Rangers", "abbreviation": "TEX", "city": "Arlington",
         "primary_color": "#003278", "secondary_color": "#C0111F", "league": "AL", "division": "West",
         "logo_url": "/static/team_logos/TEX.png"},
        
        # National League East
        {"name": "Atlanta Braves", "abbreviation": "ATL", "city": "Atlanta",
         "primary_color": "#CE1141", "secondary_color": "#13274F", "league": "NL", "division": "East",
         "logo_url": "/static/team_logos/ATL.png"},
        {"name": "Miami Marlins", "abbreviation": "MIA", "city": "Miami",
         "primary_color": "#00A3E0", "secondary_color": "#EF3340", "league": "NL", "division": "East",
         "logo_url": "/static/team_logos/MIA.png"},
        {"name": "New York Mets", "abbreviation": "NYM", "city": "New York",
         "primary_color": "#002D72", "secondary_color": "#FF5910", "league": "NL", "division": "East",
         "logo_url": "/static/team_logos/NYM.png"},
        {"name": "Philadelphia Phillies", "abbreviation": "PHI", "city": "Philadelphia",
         "primary_color": "#E81828", "secondary_color": "#002D72", "league": "NL", "division": "East",
         "logo_url": "/static/team_logos/PHI.png"},
        {"name": "Washington Nationals", "abbreviation": "WAS", "city": "Washington",
         "primary_color": "#AB0003", "secondary_color": "#14225A", "league": "NL", "division": "East",
         "logo_url": "/static/team_logos/WAS.png"},
        
        # National League Central
        {"name": "Chicago Cubs", "abbreviation": "CHC", "city": "Chicago",
         "primary_color": "#0E3386", "secondary_color": "#CC3433", "league": "NL", "division": "Central",
         "logo_url": "/static/team_logos/CHC.png"},
        {"name": "Cincinnati Reds", "abbreviation": "CIN", "city": "Cincinnati",
         "primary_color": "#C6011F", "secondary_color": "#000000", "league": "NL", "division": "Central",
         "logo_url": "/static/team_logos/CIN.png"},
        {"name": "Milwaukee Brewers", "abbreviation": "MIL", "city": "Milwaukee",
         "primary_color": "#12284B", "secondary_color": "#FFC52F", "league": "NL", "division": "Central",
         "logo_url": "/static/team_logos/MIL.png"},
        {"name": "Pittsburgh Pirates", "abbreviation": "PIT", "city": "Pittsburgh",
         "primary_color": "#27251F", "secondary_color": "#FDB827", "league": "NL", "division": "Central",
         "logo_url": "/static/team_logos/PIT.png"},
        {"name": "St. Louis Cardinals", "abbreviation": "STL", "city": "St. Louis",
         "primary_color": "#C41E3A", "secondary_color": "#0C2340", "league": "NL", "division": "Central",
         "logo_url": "/static/team_logos/STL.png"},
        
        # National League West
        {"name": "Arizona Diamondbacks", "abbreviation": "ARI", "city": "Phoenix",
         "primary_color": "#A71930", "secondary_color": "#E3D4AD", "league": "NL", "division": "West",
         "logo_url": "/static/team_logos/ARI.png"},
        {"name": "Colorado Rockies", "abbreviation": "COL", "city": "Denver",
         "primary_color": "#33006F", "secondary_color": "#C4CED4", "league": "NL", "division": "West",
         "logo_url": "/static/team_logos/COL.png"},
        {"name": "Los Angeles Dodgers", "abbreviation": "LAD", "city": "Los Angeles",
         "primary_color": "#005A9C", "secondary_color": "#EF3E42", "league": "NL", "division": "West",
         "logo_url": "/static/team_logos/LAD.png"},
        {"name": "San Diego Padres", "abbreviation": "SD", "city": "San Diego",
         "primary_color": "#2F241D", "secondary_color": "#FFC425", "league": "NL", "division": "West",
         "logo_url": "/static/team_logos/SD.png"},
        {"name": "San Francisco Giants", "abbreviation": "SF", "city": "San Francisco",
         "primary_color": "#FD5A1E", "secondary_color": "#27251F", "league": "NL", "division": "West",
         "logo_url": "/static/team_logos/SF.png"},
    ]
    
    for team_data in teams_data:
        existing = db.query(models.Team).filter(
            models.Team.abbreviation == team_data["abbreviation"]
        ).first()
        
        if not existing:
            team = models.Team(**team_data)
            db.add(team)
            print(f"  Added team: {team_data['name']}")
    
    db.commit()
    print("Teams seeded successfully!")


def seed_expanded_cards(db: Session):
    """Seed expanded player cards from player_data.py."""
    print("Seeding expanded player cards...")
    print("This may take a few minutes...\n")
    
    # Get all player data
    all_players = get_player_data()
    
    # Get set-to-SetYear mapping
    set_year_mapping = {
        "2000": SetYear._2000,
        "2001": SetYear._2001,
        "2004": SetYear._2004,
        "2005": SetYear._2005,
        "CLASSIC": SetYear.CLASSIC,
        "EXPANDED": SetYear.EXPANDED,
    }
    
    cards_added = 0
    cards_skipped = 0
    
    # Process each player
    for player_data in all_players:
        player_name = player_data["name"]
        team_abbr = player_data["team_abbr"]
        stats = player_data["stats"]
        player_type = player_data["player_type"]
        season = player_data["season"]
        sets_to_generate = player_data["sets"]
        
        # Get team
        team = db.query(models.Team).filter(
            models.Team.abbreviation == team_abbr
        ).first()
        
        if not team:
            print(f"  ⚠ Warning: Team {team_abbr} not found for {player_name}, skipping...")
            continue
        
        # Check if universal player exists
        existing_player = db.query(models.UniversalPlayer).filter(
            models.UniversalPlayer.name == player_name
        ).first()
        
        if not existing_player:
            # Create universal player
            universal_player = models.UniversalPlayer(
                name=player_name,
                primary_team_id=team.id,
            )
            db.add(universal_player)
            db.flush()  # Get ID
        else:
            universal_player = existing_player
        
        # Generate cards for each set
        for set_name in sets_to_generate:
            # Get card set
            card_set = db.query(models.CardSet).filter(
                models.CardSet.name == set_name
            ).first()
            
            if not card_set:
                print(f"  ⚠ Warning: Set {set_name} not found, skipping...")
                continue
            
            # Check if card already exists
            existing_card = db.query(models.PlayerCard).filter(
                models.PlayerCard.universal_player_id == universal_player.id,
                models.PlayerCard.card_set_id == card_set.id,
                models.PlayerCard.season == season,
            ).first()
            
            if existing_card:
                cards_skipped += 1
                continue
            
            # Get appropriate calculator for this set
            set_year = set_year_mapping.get(set_name, SetYear._2001)
            calculator = CardCalculator(set_year)
            
            # Calculate card
            card_result = calculator.calculate_card(
                stats=stats,
                player_type=player_type,
                season=season,
            )
            
            # Create player card
            db_data = card_result.to_database_format()
            player_card = models.PlayerCard(
                universal_player_id=universal_player.id,
                card_set_id=card_set.id,
                season=season,
                **db_data,
                real_stats=stats.model_dump(exclude_none=True),
            )
            db.add(player_card)
            cards_added += 1
            
            # Print progress every 10 cards
            if cards_added % 10 == 0:
                print(f"  Progress: {cards_added} cards generated...")
    
    db.commit()
    print(f"\n✓ Card generation complete!")
    print(f"  - Cards added: {cards_added}")
    print(f"  - Cards skipped (already exist): {cards_skipped}")


def seed_test_user_with_teams(db: Session):
    """
    Create a test user with two fully validated teams for gameplay testing.
    This function is idempotent - safe to run multiple times.
    """
    print("\n" + "=" * 60)
    print("Seeding test user with teams...")
    print("=" * 60)
    
    # Initialize repositories
    user_repo = UserRepository(db)
    team_repo = ShowdownTeamRepository(db)
    team_player_repo = TeamPlayerRepository(db)
    card_repo = PlayerCardRepository(db)
    
    # Test user credentials
    TEST_USERNAME = "testuser"
    TEST_EMAIL = "test@example.com"
    TEST_PASSWORD = "password123"
    
    # Check if test user exists
    existing_user = user_repo.get_by_username(TEST_USERNAME)
    
    if existing_user:
        print(f"✓ Test user '{TEST_USERNAME}' already exists (ID: {existing_user.id})")
        test_user = existing_user
    else:
        # Create test user
        hashed_password = get_password_hash(TEST_PASSWORD)
        test_user = user_repo.create(
            username=TEST_USERNAME,
            email=TEST_EMAIL,
            hashed_password=hashed_password
        )
        print(f"✓ Created test user '{TEST_USERNAME}' (ID: {test_user.id})")
    
    # Check if teams already exist
    existing_teams = team_repo.get_user_teams(test_user.id)
    existing_team_names = {team.name for team in existing_teams}
    
    teams_to_create = []
    if "Test Home Team" not in existing_team_names:
        teams_to_create.append(("Test Home Team", "Home team for testing gameplay"))
    if "Test Away Team" not in existing_team_names:
        teams_to_create.append(("Test Away Team", "Away team for testing gameplay"))
    
    if not teams_to_create:
        print(f"✓ Test teams already exist for user '{TEST_USERNAME}'")
        home_team = next(t for t in existing_teams if t.name == "Test Home Team")
        away_team = next(t for t in existing_teams if t.name == "Test Away Team")
    else:
        # Get cards from database for team building
        # Get a broader range of hitters (variety of point values)
        all_hitters = db.query(models.PlayerCard).filter(
            models.PlayerCard.player_type == "HITTER"
        ).order_by(models.PlayerCard.points.desc()).all()
        
        # Get a broader range of pitchers
        all_pitchers = db.query(models.PlayerCard).filter(
            models.PlayerCard.player_type == "PITCHER"
        ).order_by(models.PlayerCard.points.desc()).all()
        
        if len(all_hitters) < 26 or len(all_pitchers) < 24:
            print(f"\n⚠ Warning: Not enough cards in database to create full teams")
            print(f"   Found {len(all_hitters)} hitters and {len(all_pitchers)} pitchers")
            print(f"   Run the seed script first to populate player cards")
            return
        
        # Create balanced card pools with variety of point values
        # Mix high, medium, and lower value cards for budget management
        hitters = []
        pitchers = []
        
        # For hitters: take every 2nd card to get variety (skips some high-value cards)
        for i in range(0, min(len(all_hitters), 60), 2):
            hitters.append(all_hitters[i])
        
        # For pitchers: take every 2nd card to get variety
        for i in range(0, min(len(all_pitchers), 50), 2):
            pitchers.append(all_pitchers[i])
        
        # Helper function to build a team with budget management
        def create_team_with_roster(team_name: str, description: str, 
                                    hitter_offset: int, pitcher_offset: int):
            # Create team
            team = team_repo.create(
                user_id=test_user.id,
                name=team_name,
                description=description
            )
            print(f"\n  Creating {team_name}...")
            
            # Define positions for the 9 starters
            positions = ["C", "1B", "2B", "3B", "SS", "LF", "CF", "RF", "DH"]
            
            # Budget tracking
            MAX_POINTS = 5000
            total_points = 0
            player_count = 0
            
            # Add 9 starting hitters with batting order and positions
            for i in range(9):
                if hitter_offset + i >= len(hitters):
                    break
                card = hitters[hitter_offset + i]
                if total_points + card.points <= MAX_POINTS:
                    team_player_repo.add_player(
                        team_id=team.id,
                        card_id=card.id,
                        batting_order=i + 1,
                        position=positions[i],
                        is_starter=False
                    )
                    total_points += card.points
                    player_count += 1
            
            # Add 4 starting pitchers
            for i in range(4):
                if pitcher_offset + i >= len(pitchers):
                    break
                card = pitchers[pitcher_offset + i]
                if total_points + card.points <= MAX_POINTS:
                    team_player_repo.add_player(
                        team_id=team.id,
                        card_id=card.id,
                        batting_order=None,
                        position="P",
                        is_starter=True
                    )
                    total_points += card.points
                    player_count += 1
            
            # Add 5 relief pitchers
            for i in range(4, 9):
                if pitcher_offset + i >= len(pitchers):
                    break
                card = pitchers[pitcher_offset + i]
                if total_points + card.points <= MAX_POINTS:
                    team_player_repo.add_player(
                        team_id=team.id,
                        card_id=card.id,
                        batting_order=None,
                        position="P",
                        is_starter=False
                    )
                    total_points += card.points
                    player_count += 1
            
            # Add backup players (hitters and pitchers) until we reach 25 or budget limit
            backup_hitter_idx = 9
            backup_pitcher_idx = 9
            
            while player_count < 25 and total_points < MAX_POINTS:
                # Try adding a backup hitter
                if backup_hitter_idx + hitter_offset < len(hitters):
                    card = hitters[hitter_offset + backup_hitter_idx]
                    if total_points + card.points <= MAX_POINTS:
                        team_player_repo.add_player(
                            team_id=team.id,
                            card_id=card.id,
                            batting_order=None,
                            position=None,
                            is_starter=False
                        )
                        total_points += card.points
                        player_count += 1
                    backup_hitter_idx += 1
                
                # Try adding a backup pitcher
                if player_count < 25 and backup_pitcher_idx + pitcher_offset < len(pitchers):
                    card = pitchers[pitcher_offset + backup_pitcher_idx]
                    if total_points + card.points <= MAX_POINTS:
                        team_player_repo.add_player(
                            team_id=team.id,
                            card_id=card.id,
                            batting_order=None,
                            position="P",
                            is_starter=False
                        )
                        total_points += card.points
                        player_count += 1
                    backup_pitcher_idx += 1
                
                # Break if we can't add more players
                if backup_hitter_idx + hitter_offset >= len(hitters) and \
                   backup_pitcher_idx + pitcher_offset >= len(pitchers):
                    break
            
            # Recalculate team stats
            team = team_repo.recalculate_stats(team.id)
            
            print(f"    ✓ Added {team.player_count} players")
            print(f"    ✓ Total points: {team.total_points}/5000")
            print(f"    ✓ Valid: {team.is_valid}")
            
            return team
        
        # Create both teams with different player sets
        # Use different offsets to ensure teams have different players
        home_team = create_team_with_roster(
            "Test Home Team", 
            "Home team for testing gameplay",
            hitter_offset=0,
            pitcher_offset=0
        )
        
        away_team = create_team_with_roster(
            "Test Away Team",
            "Away team for testing gameplay", 
            hitter_offset=13,  # Offset to get different players
            pitcher_offset=12   # Offset to get different players
        )
    
    print("\n" + "=" * 60)
    print("✓ Test user and teams ready!")
    print("=" * 60)
    print(f"\nTest User Credentials:")
    print(f"  Username: {TEST_USERNAME}")
    print(f"  Email: {TEST_EMAIL}")
    print(f"  Password: {TEST_PASSWORD}")
    print(f"\nTeams:")
    print(f"  Home Team: {home_team.name} (ID: {home_team.id})")
    print(f"  Away Team: {away_team.name} (ID: {away_team.id})")
    print(f"\nYou can now log in and start a game with these teams!")


def main():
    """Main seeding function."""
    print("=" * 60)
    print("MLB Showdown Database Seeding")
    print("=" * 60)
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Seed data
        seed_card_sets(db)
        seed_teams(db)
        seed_expanded_cards(db)
        seed_test_user_with_teams(db)
        
        print("\n" + "=" * 60)
        print("✓ Database seeded successfully!")
        print("=" * 60)
        
        # Print summary
        card_count = db.query(models.PlayerCard).count()
        player_count = db.query(models.UniversalPlayer).count()
        team_count = db.query(models.Team).count()
        set_count = db.query(models.CardSet).count()
        
        print(f"\nDatabase Summary:")
        print(f"  - Card Sets: {set_count}")
        print(f"  - Teams: {team_count}")
        print(f"  - Players: {player_count}")
        print(f"  - Total Cards: {card_count}")
        
        # Show distribution by set
        print(f"\nCards by Set:")
        for card_set in db.query(models.CardSet).all():
            set_card_count = db.query(models.PlayerCard).filter(
                models.PlayerCard.card_set_id == card_set.id
            ).count()
            print(f"  - {card_set.name}: {set_card_count} cards")
        
        print("\n🎉 You can now start the API server and browse cards!")
        print("   Backend: cd backend && python -m mlb_showdown.api.main")
        print("   Frontend: cd frontend && npm run dev")
        
    except Exception as e:
        print(f"\n✗ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()

