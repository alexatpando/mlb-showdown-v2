"""
Tests for Substitution Service.
"""

import pytest
from mlb_showdown.game.services.substitution_service import (
    SubstitutionService,
    SubstitutionType
)
from mlb_showdown.game.constants import Position
from mlb_showdown.database.models import PlayerCard


@pytest.fixture
def starter_pitcher():
    """Create a starting pitcher."""
    return PlayerCard(
        id=1,
        name="Ace Starter",
        player_type="STARTER",
        season=2004,
        command=14,
        innings_pitched=7,
        points=450
    )


@pytest.fixture
def relief_pitcher():
    """Create a relief pitcher."""
    return PlayerCard(
        id=2,
        name="Setup Man",
        player_type="RELIEF",
        season=2004,
        command=12,
        innings_pitched=1,
        points=300
    )


@pytest.fixture
def closer_pitcher():
    """Create a closer."""
    return PlayerCard(
        id=3,
        name="Closer",
        player_type="CLOSER",
        season=2004,
        command=15,
        innings_pitched=1,
        points=350
    )


@pytest.fixture
def regular_hitter():
    """Create a regular hitter."""
    return PlayerCard(
        id=4,
        name="Regular Hitter",
        player_type="HITTER",
        season=2004,
        on_base=14,
        positions=["2B"],
        speed="B",
        points=350
    )


@pytest.fixture
def pinch_hitter():
    """Create a pinch hitter."""
    return PlayerCard(
        id=5,
        name="Pinch Hitter",
        player_type="HITTER",
        season=2004,
        on_base=16,
        positions=["-"],  # No defensive position
        speed="C",
        points=300
    )


@pytest.fixture
def substitution_service():
    """Create SubstitutionService instance."""
    return SubstitutionService()


def test_make_pitching_change_early_fails(substitution_service, starter_pitcher, relief_pitcher):
    """Test that pitching change before inning 5 fails (without 10+ runs)."""
    # Try to change in inning 3
    success, sub, message = substitution_service.make_pitching_change(
        starter_pitcher,
        relief_pitcher,
        current_inning=3,
        forced=False
    )
    
    assert not success
    assert sub is None
    assert "cannot remove starter" in message.lower()


def test_make_pitching_change_after_inning_4_succeeds(substitution_service, starter_pitcher, relief_pitcher):
    """Test that pitching change after inning 4 succeeds."""
    # Change in inning 5
    success, sub, message = substitution_service.make_pitching_change(
        starter_pitcher,
        relief_pitcher,
        current_inning=5,
        forced=False
    )
    
    assert success
    assert sub is not None
    assert sub.substitution_type == SubstitutionType.PITCHING_CHANGE
    assert sub.old_player_id == starter_pitcher.id
    assert sub.new_player_id == relief_pitcher.id


def test_make_pitching_change_with_10_runs_succeeds(substitution_service, starter_pitcher, relief_pitcher):
    """Test that pitching change with 10+ runs allowed succeeds."""
    # Charge 10 runs to pitcher
    for _ in range(10):
        substitution_service.charge_run_to_pitcher(starter_pitcher.id)
    
    # Try to change in inning 2
    success, sub, message = substitution_service.make_pitching_change(
        starter_pitcher,
        relief_pitcher,
        current_inning=2,
        forced=False
    )
    
    assert success
    assert sub is not None


def test_make_pitching_change_forced_succeeds(substitution_service, starter_pitcher, relief_pitcher):
    """Test that forced pitching change always succeeds."""
    # Try forced change in inning 1
    success, sub, message = substitution_service.make_pitching_change(
        starter_pitcher,
        relief_pitcher,
        current_inning=1,
        forced=True
    )
    
    assert success
    assert sub is not None
    assert sub.was_forced


def test_cannot_bring_in_another_starter(substitution_service, starter_pitcher):
    """Test that you cannot bring in another starter as relief."""
    another_starter = PlayerCard(
        id=10,
        name="Another Starter",
        player_type="STARTER",
        season=2004,
        command=13,
        innings_pitched=6,
        points=400
    )
    
    success, sub, message = substitution_service.make_pitching_change(
        starter_pitcher,
        another_starter,
        current_inning=6,
        forced=False
    )
    
    assert not success
    assert "cannot bring in another starter" in message.lower()


def test_make_pinch_hit_succeeds(substitution_service, regular_hitter, pinch_hitter):
    """Test making a pinch hitter substitution."""
    success, sub, message = substitution_service.make_pinch_hit(
        regular_hitter,
        pinch_hitter,
        batting_order_spot=5,
        current_inning=7
    )
    
    assert success
    assert sub is not None
    assert sub.substitution_type == SubstitutionType.PINCH_HITTER
    assert sub.batting_order_spot == 5


def test_cannot_reuse_removed_player(substitution_service, regular_hitter, pinch_hitter):
    """Test that removed players cannot return to game."""
    # Make substitution
    substitution_service.make_pinch_hit(
        regular_hitter,
        pinch_hitter,
        batting_order_spot=5,
        current_inning=7
    )
    
    # Try to use removed player again
    another_player = PlayerCard(
        id=6,
        name="Another Player",
        player_type="HITTER",
        season=2004,
        on_base=15,
        positions=["SS"],
        speed="A",
        points=400
    )
    
    success, sub, message = substitution_service.make_pinch_hit(
        regular_hitter,  # Already removed
        another_player,
        batting_order_spot=3,
        current_inning=8
    )
    
    assert not success
    assert "already been removed" in message.lower()


def test_make_pinch_run_succeeds(substitution_service):
    """Test making a pinch runner substitution."""
    slow_runner = PlayerCard(
        id=7,
        name="Slow Runner",
        player_type="HITTER",
        season=2004,
        on_base=15,
        speed="C",
        points=350
    )
    
    fast_runner = PlayerCard(
        id=8,
        name="Fast Runner",
        player_type="HITTER",
        season=2004,
        on_base=12,
        speed="A",
        points=250
    )
    
    success, sub, message = substitution_service.make_pinch_run(
        slow_runner,
        fast_runner,
        base=1,
        batting_order_spot=4,
        current_inning=8
    )
    
    assert success
    assert sub is not None
    assert sub.substitution_type == SubstitutionType.PINCH_RUNNER


def test_make_defensive_replacement_succeeds(substitution_service):
    """Test making a defensive replacement."""
    weak_defender = PlayerCard(
        id=9,
        name="Weak Defender",
        player_type="HITTER",
        season=2004,
        on_base=17,
        positions=["1B"],
        fielding=1,
        speed="C",
        points=400
    )
    
    strong_defender = PlayerCard(
        id=10,
        name="Strong Defender",
        player_type="HITTER",
        season=2004,
        on_base=12,
        positions=["1B", "OF"],
        fielding=4,
        speed="B",
        points=300
    )
    
    success, sub, message = substitution_service.make_defensive_replacement(
        weak_defender,
        strong_defender,
        Position.FIRST_BASE,
        batting_order_spot=3,
        current_inning=9
    )
    
    assert success
    assert sub is not None
    assert sub.substitution_type == SubstitutionType.DEFENSIVE_REPLACEMENT
    assert sub.position == Position.FIRST_BASE


def test_charge_and_track_runs(substitution_service, starter_pitcher):
    """Test charging runs to pitcher."""
    substitution_service.charge_run_to_pitcher(starter_pitcher.id)
    substitution_service.charge_run_to_pitcher(starter_pitcher.id)
    substitution_service.charge_run_to_pitcher(starter_pitcher.id)
    
    runs = substitution_service.get_runs_charged(starter_pitcher.id)
    assert runs == 3


def test_is_player_removed(substitution_service, regular_hitter, pinch_hitter):
    """Test checking if a player has been removed."""
    assert not substitution_service.is_player_removed(regular_hitter.id)
    
    # Make substitution
    substitution_service.make_pinch_hit(
        regular_hitter,
        pinch_hitter,
        batting_order_spot=5,
        current_inning=7
    )
    
    assert substitution_service.is_player_removed(regular_hitter.id)
    assert not substitution_service.is_player_removed(pinch_hitter.id)


def test_get_all_substitutions(substitution_service, regular_hitter, pinch_hitter, starter_pitcher, relief_pitcher):
    """Test getting all substitutions made."""
    # Make a couple substitutions
    substitution_service.make_pinch_hit(
        regular_hitter,
        pinch_hitter,
        batting_order_spot=5,
        current_inning=7
    )
    
    substitution_service.make_pitching_change(
        starter_pitcher,
        relief_pitcher,
        current_inning=7,
        forced=False
    )
    
    subs = substitution_service.get_all_substitutions()
    assert len(subs) == 2
    assert any(s.substitution_type == SubstitutionType.PINCH_HITTER for s in subs)
    assert any(s.substitution_type == SubstitutionType.PITCHING_CHANGE for s in subs)

