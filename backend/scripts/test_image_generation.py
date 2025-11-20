"""
Test script for card image generation.

This script tests the card rendering system by:
1. Creating sample cards in memory
2. Generating images for different sets
3. Validating output
4. Saving test images to verify rendering

Run this to verify image generation is working before running the full seed.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from mlb_showdown.cards.renderer import CardRenderer
from mlb_showdown.cards.cache import ImageCache
from mlb_showdown.cards.constants import PlayerType
from mlb_showdown.database import models


def create_test_player():
    """Create a test universal player."""
    player = models.UniversalPlayer()
    player.id = 999
    player.name = "Test Player"
    player.bats = "R"
    player.throws = "R"
    return player


def create_test_team():
    """Create a test team."""
    team = models.Team()
    team.id = 1
    team.name = "Test Team"
    team.abbreviation = "TST"
    team.city = "Test City"
    team.primary_color = "#0033A0"
    team.secondary_color = "#FFFFFF"
    return team


def create_test_card_set(name: str, chart_max: int):
    """Create a test card set."""
    card_set = models.CardSet()
    card_set.id = 1
    card_set.name = name
    card_set.year = 2001 if name in ["2000", "2001"] else 2004
    card_set.chart_max = chart_max
    card_set.is_expanded = chart_max == 30
    return card_set


def create_test_hitter_card(set_name: str):
    """Create a test hitter card."""
    card = models.PlayerCard()
    card.id = 1
    card.player_type = PlayerType.HITTER
    card.command = 8
    card.outs = 14
    card.speed = 18
    card.points = 250
    card.season = 2001
    
    # Hitter chart
    card.chart = {
        "SO": 2,
        "GB": 4,
        "FB": 3,
        "BB": 2,
        "1B": 5,
        "2B": 2,
        "3B": 0,
        "HR": 2
    }
    
    card.fielding = {"SS": 4, "2B": 3}
    card.positions = ["SS", "2B"]
    
    # Relations
    card.universal_player = create_test_player()
    card.card_set = create_test_card_set(set_name, 20)
    
    return card


def create_test_pitcher_card(set_name: str, expanded: bool = False):
    """Create a test pitcher card."""
    card = models.PlayerCard()
    card.id = 2
    card.player_type = PlayerType.PITCHER
    card.command = 7
    card.outs = 12
    card.ip = 200
    card.points = 340
    card.season = 2001
    
    # Pitcher chart (20 or 30 slots)
    if expanded:
        card.chart = {
            "PU": 2,
            "SO": 8,
            "GB": 7,
            "FB": 6,
            "BB": 3,
            "1B": 2,
            "2B": 1,
            "HR": 1
        }
    else:
        card.chart = {
            "PU": 1,
            "SO": 5,
            "GB": 5,
            "FB": 4,
            "BB": 2,
            "1B": 2,
            "2B": 1,
            "HR": 0
        }
    
    card.positions = ["SP"]
    
    # Relations
    card.universal_player = create_test_player()
    card.universal_player.name = "Test Pitcher"
    card.card_set = create_test_card_set(set_name, 30 if expanded else 20)
    
    return card


def test_basic_rendering():
    """Test basic card rendering."""
    print("Testing basic card rendering...")
    
    try:
        renderer = CardRenderer()
        print("  ✓ CardRenderer initialized")
        
        # Test hitter
        hitter_card = create_test_hitter_card("2001")
        hitter_image = renderer.render_card(
            card=hitter_card,
            card_set=hitter_card.card_set,
            player=hitter_card.universal_player,
            team=create_test_team()
        )
        print(f"  ✓ Hitter card rendered ({len(hitter_image)} bytes)")
        
        # Save test image
        test_output = Path(__file__).parent.parent / "cache" / "test_hitter.png"
        test_output.parent.mkdir(parents=True, exist_ok=True)
        test_output.write_bytes(hitter_image)
        print(f"  ✓ Saved test hitter card: {test_output}")
        
        # Test pitcher
        pitcher_card = create_test_pitcher_card("2001")
        pitcher_image = renderer.render_card(
            card=pitcher_card,
            card_set=pitcher_card.card_set,
            player=pitcher_card.universal_player,
            team=create_test_team()
        )
        print(f"  ✓ Pitcher card rendered ({len(pitcher_image)} bytes)")
        
        # Save test image
        test_output = Path(__file__).parent.parent / "cache" / "test_pitcher.png"
        test_output.write_bytes(pitcher_image)
        print(f"  ✓ Saved test pitcher card: {test_output}")
        
        return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_all_sets():
    """Test rendering for all card sets."""
    print("\nTesting all card sets...")
    
    sets = [
        ("2000", False),
        ("2001", False),
        ("2004", False),
        ("2005", True),
        ("CLASSIC", False),
        ("EXPANDED", True),
    ]
    
    renderer = CardRenderer()
    successes = 0
    failures = 0
    
    for set_name, is_expanded in sets:
        try:
            card = create_test_hitter_card(set_name)
            card.card_set = create_test_card_set(set_name, 30 if is_expanded else 20)
            
            image = renderer.render_card(
                card=card,
                card_set=card.card_set,
                player=card.universal_player,
                team=create_test_team()
            )
            
            # Save test image
            test_output = Path(__file__).parent.parent / "cache" / f"test_{set_name.lower()}.png"
            test_output.write_bytes(image)
            
            print(f"  ✓ {set_name} set: OK ({len(image)} bytes)")
            successes += 1
        except Exception as e:
            print(f"  ✗ {set_name} set: FAILED - {e}")
            failures += 1
    
    return successes == len(sets)


def test_caching():
    """Test image caching system."""
    print("\nTesting image caching...")
    
    try:
        cache = ImageCache()
        print("  ✓ ImageCache initialized")
        
        # Test set/get
        test_data = b"test image data"
        cache.set(999, "2001", test_data)
        print("  ✓ Image stored in cache")
        
        cached = cache.get(999, "2001")
        assert cached == test_data
        print("  ✓ Image retrieved from cache")
        
        # Test invalidate
        result = cache.invalidate(999, "2001")
        assert result == True
        print("  ✓ Cache invalidation works")
        
        # Verify it's gone
        cached = cache.get(999, "2001")
        assert cached is None
        print("  ✓ Cache properly cleared")
        
        return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Card Image Generation Test Suite")
    print("=" * 60)
    print()
    
    results = []
    
    # Run tests
    results.append(("Basic Rendering", test_basic_rendering()))
    results.append(("All Sets", test_all_sets()))
    results.append(("Caching System", test_caching()))
    
    # Print summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    print("\n" + "=" * 60)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    # Show test images location
    if passed > 0:
        test_dir = Path(__file__).parent.parent / "cache"
        print(f"\n📁 Test images saved to: {test_dir}")
        print("   Open them to verify rendering looks correct!")
    
    # Exit code
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()

