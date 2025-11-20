"""
Tests for advanced result processing (extra bases, double plays, tag-ups).
"""

import pytest
from mlb_showdown.game.core.result_processor import ResultProcessor


@pytest.fixture
def result_processor():
    """Create ResultProcessor instance."""
    return ResultProcessor()


def test_attempt_extra_base_success(result_processor):
    """Test successful extra base attempt."""
    # Speed A runner (18) going home with 2 outs should succeed
    # Target = 18 + 5 (going home) + 5 (2 outs) = 28
    # Defense rolls 10 + 5 fielding = 15 (less than or equal to 28, so safe)
    
    success, defense_roll, description = result_processor.attempt_extra_base(
        runner_speed="A",
        from_base=3,
        to_base=4,
        outfield_fielding=5,
        outs=2,
        dice_roll=10
    )
    
    assert success
    assert defense_roll == 15
    assert "safe" in description.lower()


def test_attempt_extra_base_failure(result_processor):
    """Test failed extra base attempt."""
    # Speed C runner (12) with poor conditions
    # Target = 12 + 5 (going home) = 17
    # Defense rolls 15 + 10 fielding = 25 (greater than 17, so out)
    
    success, defense_roll, description = result_processor.attempt_extra_base(
        runner_speed="C",
        from_base=3,
        to_base=4,
        outfield_fielding=10,
        outs=1,
        dice_roll=15
    )
    
    assert not success
    assert defense_roll == 25
    assert "out" in description.lower()


def test_attempt_extra_base_to_third(result_processor):
    """Test extra base attempt to third base."""
    # Speed B runner (15) going to third with 0 outs
    # Target = 15 (no bonuses)
    # Defense rolls 10 + 3 fielding = 13 (less than or equal to 15, so safe)
    
    success, defense_roll, description = result_processor.attempt_extra_base(
        runner_speed="B",
        from_base=2,
        to_base=3,
        outfield_fielding=3,
        outs=0,
        dice_roll=10
    )
    
    assert success
    assert defense_roll == 13


def test_attempt_tag_up(result_processor):
    """Test tag-up on fly ball (same as extra base)."""
    # Speed A runner (18) tagging from third
    # Target = 18 + 5 (going home) = 23
    # Defense rolls 12 + 8 fielding = 20 (less than or equal to 23, so safe)
    
    success, defense_roll, description = result_processor.attempt_tag_up(
        runner_speed="A",
        from_base=3,
        to_base=4,
        outfield_fielding=8,
        outs=1,
        dice_roll=12
    )
    
    assert success
    assert defense_roll == 20
    assert "safe" in description.lower()


def test_attempt_double_play_success(result_processor):
    """Test successful double play."""
    # Speed C batter (12)
    # Defense rolls 15 + 10 infield fielding = 25 (greater than 12, DP!)
    
    double_play, defense_roll, description = result_processor.attempt_double_play(
        batter_speed="C",
        infield_fielding=10,
        dice_roll=15
    )
    
    assert double_play
    assert defense_roll == 25
    assert "double play" in description.lower()


def test_attempt_double_play_failure(result_processor):
    """Test failed double play (batter beats throw)."""
    # Speed A batter (18)
    # Defense rolls 10 + 5 infield fielding = 15 (not greater than 18, batter safe)
    
    double_play, defense_roll, description = result_processor.attempt_double_play(
        batter_speed="A",
        infield_fielding=5,
        dice_roll=10
    )
    
    assert not double_play
    assert defense_roll == 15
    assert "batter safe" in description.lower()


def test_attempt_double_play_speed_b(result_processor):
    """Test double play with Speed B batter."""
    # Speed B batter (15)
    # Defense rolls 12 + 6 infield fielding = 18 (greater than 15, DP!)
    
    double_play, defense_roll, description = result_processor.attempt_double_play(
        batter_speed="B",
        infield_fielding=6,
        dice_roll=12
    )
    
    assert double_play
    assert defense_roll == 18


def test_process_ground_ball_with_runners_on_2nd_and_3rd(result_processor):
    """Test ground ball with runners on 2nd and 3rd."""
    # Runner on 2nd and 3rd
    bases = [None, None, 100, 101]  # player_card_ids
    outs = 1
    
    new_bases, runs_scored = result_processor.process_ground_ball_with_runners(bases, outs)
    
    # Runner from 3rd scores
    assert runs_scored == 1
    # Runner from 2nd advances to 3rd
    assert new_bases[3] == 100
    assert new_bases[2] is None


def test_process_ground_ball_with_third_out(result_processor):
    """Test ground ball that would be the third out."""
    # Runner on 3rd, 2 outs
    bases = [None, None, None, 100]
    outs = 2
    
    new_bases, runs_scored = result_processor.process_ground_ball_with_runners(bases, outs)
    
    # Runner doesn't score on third out
    assert runs_scored == 0


def test_process_ground_ball_runner_on_second_only(result_processor):
    """Test ground ball with only runner on second."""
    bases = [None, None, 100, None]
    outs = 1
    
    new_bases, runs_scored = result_processor.process_ground_ball_with_runners(bases, outs)
    
    # Runner advances to third
    assert new_bases[3] == 100
    assert new_bases[2] is None
    assert runs_scored == 0


def test_extra_base_two_outs_bonus_applied(result_processor):
    """Test that 2-outs bonus is properly applied."""
    # Speed C runner (12) with 2 outs
    # Target = 12 + 5 (going home) + 5 (2 outs) = 22
    # Defense rolls 10 + 10 fielding = 20 (less than or equal to 22, safe)
    
    success, _, _ = result_processor.attempt_extra_base(
        runner_speed="C",
        from_base=3,
        to_base=4,
        outfield_fielding=10,
        outs=2,
        dice_roll=10
    )
    
    assert success
    
    # Same situation without 2 outs
    # Target = 12 + 5 (going home) = 17
    # Defense rolls 10 + 10 fielding = 20 (greater than 17, out)
    
    success, _, _ = result_processor.attempt_extra_base(
        runner_speed="C",
        from_base=3,
        to_base=4,
        outfield_fielding=10,
        outs=1,
        dice_roll=10
    )
    
    assert not success


def test_extra_base_home_bonus_applied(result_processor):
    """Test that going-home bonus is properly applied."""
    # Speed B runner (15) going home
    # Target = 15 + 5 (going home) = 20
    # Defense rolls 15 + 3 fielding = 18 (less than or equal to 20, safe)
    
    success, _, _ = result_processor.attempt_extra_base(
        runner_speed="B",
        from_base=3,
        to_base=4,
        outfield_fielding=3,
        outs=0,
        dice_roll=15
    )
    
    assert success
    
    # Same runner going to third (no bonus)
    # Target = 15
    # Defense rolls 15 + 3 fielding = 18 (greater than 15, out)
    
    success, _, _ = result_processor.attempt_extra_base(
        runner_speed="B",
        from_base=2,
        to_base=3,
        outfield_fielding=3,
        outs=0,
        dice_roll=15
    )
    
    assert not success


def test_speed_values_in_calculations(result_processor):
    """Test that different speed ratings produce different results."""
    # Defense roll 10 + 5 fielding = 15
    
    # Speed A (18) - should be safe (18 >= 15)
    success_a, _, _ = result_processor.attempt_extra_base(
        runner_speed="A",
        from_base=2,
        to_base=3,
        outfield_fielding=5,
        outs=0,
        dice_roll=10
    )
    
    # Speed B (15) - borderline, safe (15 >= 15, ties go to runner)
    success_b, _, _ = result_processor.attempt_extra_base(
        runner_speed="B",
        from_base=2,
        to_base=3,
        outfield_fielding=5,
        outs=0,
        dice_roll=10
    )
    
    # Speed C (12) - should be out (12 < 15)
    success_c, _, _ = result_processor.attempt_extra_base(
        runner_speed="C",
        from_base=2,
        to_base=3,
        outfield_fielding=5,
        outs=0,
        dice_roll=10
    )
    
    # Speed A and B safe, C out
    assert success_a
    assert success_b  # Ties go to runner
    assert not success_c

