"""
Tests for the DiceRoller class.
"""
import pytest
from mlb_showdown.game.core.dice_roller import DiceRoller
from mlb_showdown.game.constants import MIN_DICE_ROLL, MAX_DICE_ROLL


class TestDiceRoller:
    """Test the DiceRoller functionality."""
    
    def test_roll_d20_returns_valid_value(self):
        """Test that d20 roll returns a value between 1 and 20."""
        roller = DiceRoller()
        for _ in range(100):
            roll = roller.roll_d20()
            assert MIN_DICE_ROLL <= roll <= MAX_DICE_ROLL
    
    def test_roll_d20_with_seed_is_deterministic(self):
        """Test that rolling with the same seed produces same results."""
        roller1 = DiceRoller(seed=42)
        roller2 = DiceRoller(seed=42)
        
        rolls1 = [roller1.roll_d20() for _ in range(10)]
        rolls2 = [roller2.roll_d20() for _ in range(10)]
        
        assert rolls1 == rolls2
    
    def test_roll_history_is_tracked(self):
        """Test that roll history is properly tracked."""
        roller = DiceRoller(seed=42)
        rolls = [roller.roll_d20() for _ in range(5)]
        
        history = roller.get_roll_history()
        assert history == rolls
        assert len(history) == 5
    
    def test_clear_history(self):
        """Test clearing roll history."""
        roller = DiceRoller()
        roller.roll_d20()
        roller.roll_d20()
        
        assert len(roller.get_roll_history()) == 2
        
        roller.clear_history()
        assert len(roller.get_roll_history()) == 0
    
    def test_get_last_roll(self):
        """Test getting the last roll."""
        roller = DiceRoller(seed=42)
        roll1 = roller.roll_d20()
        roll2 = roller.roll_d20()
        
        assert roller.get_last_roll() == roll2
    
    def test_get_last_roll_empty_history(self):
        """Test getting last roll with empty history."""
        roller = DiceRoller()
        assert roller.get_last_roll() == 0
    
    def test_roll_multiple_d20(self):
        """Test rolling multiple dice."""
        roller = DiceRoller()
        rolls = roller.roll_multiple_d20(5)
        
        assert len(rolls) == 5
        assert all(MIN_DICE_ROLL <= roll <= MAX_DICE_ROLL for roll in rolls)
        assert len(roller.get_roll_history()) == 5
    
    def test_roll_with_bonus(self):
        """Test rolling with a bonus modifier."""
        roller = DiceRoller(seed=42)
        roll, total = roller.roll_with_bonus(5)
        
        assert MIN_DICE_ROLL <= roll <= MAX_DICE_ROLL
        assert total == roll + 5
    
    def test_roll_fielding_check_success(self):
        """Test successful fielding check (total >= 21)."""
        roller = DiceRoller(seed=42)
        # Keep rolling until we get a successful check
        success_found = False
        for _ in range(100):
            roll, total, success = roller.roll_fielding_check(fielding_bonus=10)
            if success:
                assert total >= 21
                success_found = True
                break
        assert success_found
    
    def test_roll_fielding_check_failure(self):
        """Test failed fielding check (total < 21)."""
        roller = DiceRoller(seed=42)
        # Keep rolling until we get a failed check
        failure_found = False
        for _ in range(100):
            roll, total, success = roller.roll_fielding_check(fielding_bonus=0)
            if not success:
                assert total < 21
                failure_found = True
                break
        assert failure_found
    
    def test_roll_speed_check(self):
        """Test speed check mechanics."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_speed_check(speed_value=15, bonus=5)
        
        assert MIN_DICE_ROLL <= roll <= MAX_DICE_ROLL
        assert total == roll + 5
        # Success if total > speed_value (ties go to runner, so need >)
        assert success == (total > 15)
    
    def test_roll_speed_check_tie_goes_to_runner(self):
        """Test that ties in speed checks go to the runner."""
        roller = DiceRoller()
        # With a known roll of 10 and bonus 0, target 10 should succeed
        roller_seeded = DiceRoller(seed=123)
        for _ in range(100):
            roll, total, success = roller_seeded.roll_speed_check(speed_value=10, bonus=0)
            if roll == 10:
                # Tie (total 10 vs speed 10) - runner fails (need > not >=)
                assert not success
                break
    
    def test_roll_arm_check_with_stealing_third_bonus(self):
        """Test arm check with stealing third bonus."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_arm_check(
            arm_bonus=5, 
            speed_value=15, 
            stealing_third=True
        )
        
        # Should have +5 bonus for stealing third
        assert total == roll + 5 + 5  # arm_bonus + stealing_third_bonus
    
    def test_roll_arm_check_normal(self):
        """Test normal arm check without stealing third."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_arm_check(
            arm_bonus=5, 
            speed_value=15, 
            stealing_third=False
        )
        
        assert total == roll + 5  # Only arm_bonus
    
    def test_roll_double_play(self):
        """Test double play attempt."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_double_play(
            fielding_bonus=8, 
            speed_value=12
        )
        
        assert MIN_DICE_ROLL <= roll <= MAX_DICE_ROLL
        assert total == roll + 8
        assert success == (total > 12)
    
    def test_roll_extra_base_attempt_basic(self):
        """Test basic extra base attempt."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_extra_base_attempt(
            outfield_fielding=6,
            runner_speed=14,
            from_third=False,
            two_outs=False
        )
        
        assert MIN_DICE_ROLL <= roll <= MAX_DICE_ROLL
        assert total == roll + 6
        assert success == (total > 14)
    
    def test_roll_extra_base_attempt_from_third_bonus(self):
        """Test extra base attempt from third base with bonus."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_extra_base_attempt(
            outfield_fielding=10,
            runner_speed=10,
            from_third=True,
            two_outs=False
        )
        
        # Target should be speed + 5 (from_third bonus)
        target = 10 + 5
        assert success == (total > target)
    
    def test_roll_extra_base_attempt_two_outs_bonus(self):
        """Test extra base attempt with two outs bonus."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_extra_base_attempt(
            outfield_fielding=10,
            runner_speed=10,
            from_third=False,
            two_outs=True
        )
        
        # Target should be speed + 5 (two_outs bonus)
        target = 10 + 5
        assert success == (total > target)
    
    def test_roll_extra_base_attempt_all_bonuses(self):
        """Test extra base attempt with all bonuses."""
        roller = DiceRoller(seed=42)
        roll, total, success = roller.roll_extra_base_attempt(
            outfield_fielding=15,
            runner_speed=10,
            from_third=True,
            two_outs=True
        )
        
        # Target should be speed + 5 + 5 (both bonuses)
        target = 10 + 5 + 5
        assert success == (total > target)
    
    def test_get_average_roll(self):
        """Test calculating average roll."""
        roller = DiceRoller(seed=42)
        rolls = [roller.roll_d20() for _ in range(10)]
        
        expected_avg = sum(rolls) / len(rolls)
        assert roller.get_average_roll() == expected_avg
    
    def test_get_average_roll_empty_history(self):
        """Test average roll with empty history."""
        roller = DiceRoller()
        assert roller.get_average_roll() == 0.0
    
    def test_probability_distribution(self):
        """Test that rolls follow expected distribution over many rolls."""
        roller = DiceRoller()
        num_rolls = 10000
        rolls = [roller.roll_d20() for _ in range(num_rolls)]
        
        # Check all values appear
        unique_values = set(rolls)
        assert unique_values == set(range(MIN_DICE_ROLL, MAX_DICE_ROLL + 1))
        
        # Check average is close to expected (10.5 for d20)
        avg = sum(rolls) / len(rolls)
        expected_avg = (MIN_DICE_ROLL + MAX_DICE_ROLL) / 2
        # Allow 5% margin of error
        assert abs(avg - expected_avg) < expected_avg * 0.05

