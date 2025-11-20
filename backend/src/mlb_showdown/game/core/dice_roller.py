"""
Dice rolling system for MLB Showdown game.
"""

import random
from typing import List, Tuple

from ..constants import DICE_SIDES, MIN_DICE_ROLL, MAX_DICE_ROLL


class DiceRoller:
    """Handles all dice rolling in the MLB Showdown game."""
    
    def __init__(self, seed: int = None) -> None:
        """Initialize the dice roller with an optional seed."""
        if seed is not None:
            random.seed(seed)
        self.roll_history: List[int] = []
    
    def roll_d20(self) -> int:
        """Roll a 20-sided die."""
        roll = random.randint(MIN_DICE_ROLL, MAX_DICE_ROLL)
        self.roll_history.append(roll)
        return roll
    
    def roll_multiple_d20(self, count: int) -> List[int]:
        """Roll multiple 20-sided dice."""
        rolls = [self.roll_d20() for _ in range(count)]
        return rolls
    
    def roll_with_bonus(self, bonus: int) -> Tuple[int, int]:
        """Roll a d20 and add a bonus, returning both the roll and total."""
        roll = self.roll_d20()
        total = roll + bonus
        return roll, total
    
    def roll_fielding_check(self, fielding_bonus: int) -> Tuple[int, int, bool]:
        """Roll a fielding check (d20 + fielding bonus vs target 21)."""
        roll, total = self.roll_with_bonus(fielding_bonus)
        success = total >= 21
        return roll, total, success
    
    def roll_speed_check(self, speed_value: int, bonus: int = 0) -> Tuple[int, int, bool]:
        """Roll a speed check (d20 + bonus vs speed value)."""
        roll, total = self.roll_with_bonus(bonus)
        success = total > speed_value  # Ties go to the runner
        return roll, total, success
    
    def roll_arm_check(self, arm_bonus: int, speed_value: int, stealing_third: bool = False) -> Tuple[int, int, bool]:
        """Roll an arm check for catchers (d20 + arm + bonus vs speed)."""
        bonus = arm_bonus
        if stealing_third:
            bonus += 5  # +5 bonus for stealing third
        
        roll, total = self.roll_with_bonus(bonus)
        success = total > speed_value  # Ties go to the runner
        return roll, total, success
    
    def roll_double_play(self, fielding_bonus: int, speed_value: int) -> Tuple[int, int, bool]:
        """Roll a double play attempt (d20 + fielding vs speed)."""
        roll, total = self.roll_with_bonus(fielding_bonus)
        success = total > speed_value  # Ties go to the batter
        return roll, total, success
    
    def roll_extra_base_attempt(self, outfield_fielding: int, runner_speed: int, 
                               from_third: bool = False, two_outs: bool = False) -> Tuple[int, int, bool]:
        """Roll an extra base attempt (d20 + outfield fielding vs speed + bonuses)."""
        target = runner_speed
        if from_third:
            target += 5  # +5 bonus for going from third to home
        if two_outs:
            target += 5  # +5 bonus if there were 2 outs
        
        roll, total = self.roll_with_bonus(outfield_fielding)
        success = total > target  # Ties go to the runner
        return roll, total, success
    
    def get_roll_history(self) -> List[int]:
        """Get the history of all rolls made."""
        return self.roll_history.copy()
    
    def clear_history(self) -> None:
        """Clear the roll history."""
        self.roll_history.clear()
    
    def get_last_roll(self) -> int:
        """Get the last roll made."""
        return self.roll_history[-1] if self.roll_history else 0
    
    def get_average_roll(self) -> float:
        """Get the average of all rolls made."""
        if not self.roll_history:
            return 0.0
        return sum(self.roll_history) / len(self.roll_history)

