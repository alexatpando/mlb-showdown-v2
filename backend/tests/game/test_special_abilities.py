"""
Tests for Special Abilities Service.
"""

import pytest
from mlb_showdown.game.services.special_abilities_service import (
    SpecialAbilitiesService,
    AbilityUsageTracker
)
from mlb_showdown.game.constants import SpecialAbility, ResultType
from mlb_showdown.database.models import PlayerCard


@pytest.fixture
def player_with_strikeout():
    """Create a player with Strikeout ability."""
    return PlayerCard(
        id=1,
        name="Test Ace",
        player_type="STARTER",
        season=2004,
        command=15,
        special_abilities=["K"],  # Strikeout ability
        points=450
    )


@pytest.fixture
def player_with_mvp():
    """Create a player with MVP ability (2 uses)."""
    return PlayerCard(
        id=2,
        name="Test Slugger",
        player_type="HITTER",
        season=2004,
        on_base=18,
        special_abilities=["V"],  # MVP ability
        speed="A",
        points=500
    )


@pytest.fixture
def player_with_gold_glove():
    """Create a player with Gold Glove ability."""
    return PlayerCard(
        id=3,
        name="Test Defender",
        player_type="HITTER",
        season=2004,
        on_base=14,
        special_abilities=["G"],  # Gold Glove
        fielding=4,
        speed="B",
        points=400
    )


@pytest.fixture
def abilities_service():
    """Create SpecialAbilitiesService instance."""
    return SpecialAbilitiesService()


def test_initialize_player(abilities_service, player_with_strikeout):
    """Test initializing a player's abilities."""
    abilities_service.initialize_player(player_with_strikeout)
    
    available = abilities_service.get_available_abilities(player_with_strikeout.id)
    assert SpecialAbility.STRIKEOUT in available
    
    usage_info = abilities_service.tracker.get_usage_info(
        player_with_strikeout.id, 
        SpecialAbility.STRIKEOUT
    )
    assert usage_info is not None
    assert usage_info.uses_remaining == 1


def test_use_strikeout_ability(abilities_service, player_with_strikeout):
    """Test using Strikeout ability to change result."""
    abilities_service.initialize_player(player_with_strikeout)
    
    # Use ability
    success, new_result, message = abilities_service.use_strikeout(
        player_with_strikeout.id, 
        ResultType.SINGLE
    )
    
    assert success
    assert new_result == ResultType.STRIKEOUT
    assert "activated" in message.lower()
    
    # Check uses remaining
    usage_info = abilities_service.tracker.get_usage_info(
        player_with_strikeout.id,
        SpecialAbility.STRIKEOUT
    )
    assert usage_info.uses_remaining == 0
    assert usage_info.total_uses == 1


def test_strikeout_ability_only_once(abilities_service, player_with_strikeout):
    """Test that Strikeout ability can only be used once."""
    abilities_service.initialize_player(player_with_strikeout)
    
    # First use - should succeed
    success, _, _ = abilities_service.use_strikeout(
        player_with_strikeout.id,
        ResultType.SINGLE
    )
    assert success
    
    # Second use - should fail
    success, result, message = abilities_service.use_strikeout(
        player_with_strikeout.id,
        ResultType.DOUBLE
    )
    assert not success
    assert result is None
    assert "no uses remaining" in message.lower()


def test_use_gold_glove_ability(abilities_service, player_with_gold_glove):
    """Test using Gold Glove ability."""
    abilities_service.initialize_player(player_with_gold_glove)
    
    current_fielding = 10
    success, new_fielding, message = abilities_service.use_gold_glove(
        player_with_gold_glove.id,
        current_fielding
    )
    
    assert success
    assert new_fielding == 20  # +10 bonus
    assert "activated" in message.lower()


def test_use_mvp_ability(abilities_service, player_with_mvp):
    """Test using MVP ability to reroll."""
    abilities_service.initialize_player(player_with_mvp)
    
    # First use
    success, should_reroll, message = abilities_service.use_mvp(
        player_with_mvp.id,
        ResultType.STRIKEOUT
    )
    
    assert success
    assert should_reroll
    assert "activated" in message.lower()
    
    # Second use (MVP gets 2 uses)
    success, should_reroll, _ = abilities_service.use_mvp(
        player_with_mvp.id,
        ResultType.FLY_BALL
    )
    assert success
    assert should_reroll
    
    # Third use should fail
    success, should_reroll, message = abilities_service.use_mvp(
        player_with_mvp.id,
        ResultType.POP_UP
    )
    assert not success
    assert not should_reroll
    assert "no uses remaining" in message.lower()


def test_mvp_only_on_outs(abilities_service, player_with_mvp):
    """Test that MVP can only reroll outs."""
    abilities_service.initialize_player(player_with_mvp)
    
    # Try to reroll a hit - should fail
    success, should_reroll, message = abilities_service.use_mvp(
        player_with_mvp.id,
        ResultType.SINGLE
    )
    
    assert not success
    assert not should_reroll
    assert "only reroll out results" in message.lower()


def test_use_home_run_ability(abilities_service):
    """Test using Home Run ability to change 2B/3B to HR."""
    player = PlayerCard(
        id=4,
        name="Power Hitter",
        player_type="HITTER",
        season=2004,
        on_base=16,
        special_abilities=["HR"],
        points=450
    )
    
    abilities_service.initialize_player(player)
    
    # Change double to home run
    success, new_result, message = abilities_service.use_home_run(
        player.id,
        ResultType.DOUBLE
    )
    
    assert success
    assert new_result == ResultType.HOME_RUN
    assert "activated" in message.lower()


def test_home_run_ability_only_on_2b_3b(abilities_service):
    """Test that HR ability only works on 2B/3B."""
    player = PlayerCard(
        id=4,
        name="Power Hitter",
        player_type="HITTER",
        season=2004,
        on_base=16,
        special_abilities=["HR"],
        points=450
    )
    
    abilities_service.initialize_player(player)
    
    # Try to change single to home run - should fail
    success, new_result, message = abilities_service.use_home_run(
        player.id,
        ResultType.SINGLE
    )
    
    assert not success
    assert new_result is None
    assert "only change doubles or triples" in message.lower()


def test_use_stolen_base_ability(abilities_service):
    """Test using Stolen Base ability."""
    player = PlayerCard(
        id=5,
        name="Speedster",
        player_type="HITTER",
        season=2004,
        on_base=16,
        special_abilities=["SB"],
        speed="A",
        points=400
    )
    
    abilities_service.initialize_player(player)
    
    # Steal second base
    success, steal_successful, message = abilities_service.use_stolen_base(
        player.id,
        from_base=1,
        to_base=2
    )
    
    assert success
    assert steal_successful
    assert "without throw" in message.lower()


def test_stolen_base_cannot_steal_home(abilities_service):
    """Test that SB ability cannot steal home."""
    player = PlayerCard(
        id=5,
        name="Speedster",
        player_type="HITTER",
        season=2004,
        on_base=16,
        special_abilities=["SB"],
        speed="A",
        points=400
    )
    
    abilities_service.initialize_player(player)
    
    # Try to steal home - should fail
    success, steal_successful, message = abilities_service.use_stolen_base(
        player.id,
        from_base=3,
        to_base=4
    )
    
    assert not success
    assert not steal_successful
    assert "cannot steal home" in message.lower()


def test_use_twenty_game_winner(abilities_service):
    """Test using 20-Game Winner ability."""
    player = PlayerCard(
        id=6,
        name="Ace Pitcher",
        player_type="STARTER",
        season=2004,
        command=14,
        special_abilities=["20"],
        innings_pitched=8,
        points=500
    )
    
    abilities_service.initialize_player(player)
    
    current_control = 14
    success, new_control, message = abilities_service.use_twenty_game_winner(
        player.id,
        current_control
    )
    
    assert success
    assert new_control == 17  # +3 bonus
    assert "activated" in message.lower()


def test_twenty_game_winner_resets_per_inning(abilities_service):
    """Test that 20-Game Winner resets each inning."""
    player = PlayerCard(
        id=6,
        name="Ace Pitcher",
        player_type="STARTER",
        season=2004,
        command=14,
        special_abilities=["20"],
        innings_pitched=8,
        points=500
    )
    
    abilities_service.initialize_player(player)
    
    # Use in inning 1
    success, _, _ = abilities_service.use_twenty_game_winner(player.id, 14)
    assert success
    
    # Try again in same inning - should fail
    success, control, message = abilities_service.use_twenty_game_winner(player.id, 14)
    assert not success
    assert "already used this inning" in message.lower()
    
    # Start new inning
    abilities_service.start_new_inning(2)
    
    # Should be able to use again
    success, new_control, _ = abilities_service.use_twenty_game_winner(player.id, 14)
    assert success
    assert new_control == 17


def test_award_cy_young_ip(abilities_service):
    """Test awarding Cy Young bonus IP."""
    player = PlayerCard(
        id=7,
        name="Cy Young Winner",
        player_type="STARTER",
        season=2004,
        command=16,
        special_abilities=["CY"],
        innings_pitched=7,
        points=550
    )
    
    abilities_service.initialize_player(player)
    
    # Award for 1-2-3 inning
    success, ip_bonus, message = abilities_service.award_cy_young_ip(
        player.id,
        went_1_2_3=True
    )
    
    assert success
    assert ip_bonus == 1
    assert "1-2-3" in message


def test_cy_young_requires_1_2_3_inning(abilities_service):
    """Test that Cy Young requires 1-2-3 inning."""
    player = PlayerCard(
        id=7,
        name="Cy Young Winner",
        player_type="STARTER",
        season=2004,
        command=16,
        special_abilities=["CY"],
        innings_pitched=7,
        points=550
    )
    
    abilities_service.initialize_player(player)
    
    # Try without 1-2-3 inning
    success, ip_bonus, message = abilities_service.award_cy_young_ip(
        player.id,
        went_1_2_3=False
    )
    
    assert not success
    assert ip_bonus == 0
    assert "did not go 1-2-3" in message.lower()


def test_use_silver_slugger(abilities_service):
    """Test using Silver Slugger ability."""
    player = PlayerCard(
        id=8,
        name="Silver Slugger",
        player_type="HITTER",
        season=2004,
        on_base=17,
        special_abilities=["S"],
        points=450
    )
    
    abilities_service.initialize_player(player)
    
    # Change single to double
    success, new_result, message = abilities_service.use_silver_slugger(
        player.id,
        ResultType.SINGLE
    )
    
    assert success
    assert new_result == ResultType.DOUBLE
    assert "activated" in message.lower()


def test_get_usage_info(abilities_service, player_with_mvp):
    """Test getting usage information for a player."""
    abilities_service.initialize_player(player_with_mvp)
    
    # Use ability once
    abilities_service.use_mvp(player_with_mvp.id, ResultType.STRIKEOUT)
    
    # Get usage info
    usage_info = abilities_service.get_usage_info(player_with_mvp.id)
    
    assert "V" in usage_info
    assert usage_info["V"]["uses_remaining"] == 1
    assert usage_info["V"]["total_uses"] == 1
    assert usage_info["V"]["max_uses"] == 2

