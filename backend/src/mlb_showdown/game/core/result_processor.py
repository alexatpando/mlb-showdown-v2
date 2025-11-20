"""
Result processor for MLB Showdown game.
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass

from ..constants import (
    ResultType, 
    RESULT_DESCRIPTIONS, 
    SPEED_VALUES,
    TWO_OUTS_BONUS,
    OUTFIELD_THROW_BONUS_FROM_THIRD
)


@dataclass
class GameResult:
    """Represents the result of a pitch/swing combination."""
    result_type: ResultType
    description: str
    batter_out: bool = False
    runners_advance: int = 0  # How many bases runners advance
    batter_advances: int = 0  # How many bases batter advances
    allows_extra_bases: bool = False  # Whether this result allows extra base attempts
    allows_double_play: bool = False  # Whether this result allows double play attempts
    allows_tag_up: bool = False  # Whether this result allows tag-up attempts


class ResultProcessor:
    """Processes pitch/swing results and applies game rules."""
    
    def __init__(self) -> None:
        """Initialize the result processor."""
        self._initialize_result_mappings()
    
    def _initialize_result_mappings(self) -> None:
        """Initialize the mappings for different results."""
        self.result_mappings: Dict[ResultType, GameResult] = {
            ResultType.BB: GameResult(
                result_type=ResultType.BB,
                description=RESULT_DESCRIPTIONS[ResultType.BB],
                batter_out=False,
                runners_advance=1,
                batter_advances=1,
                allows_extra_bases=False,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.SINGLE: GameResult(
                result_type=ResultType.SINGLE,
                description=RESULT_DESCRIPTIONS[ResultType.SINGLE],
                batter_out=False,
                runners_advance=1,
                batter_advances=1,
                allows_extra_bases=True,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.SINGLE_PLUS: GameResult(
                result_type=ResultType.SINGLE_PLUS,
                description=RESULT_DESCRIPTIONS[ResultType.SINGLE_PLUS],
                batter_out=False,
                runners_advance=1,
                batter_advances=1,
                allows_extra_bases=True,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.DOUBLE: GameResult(
                result_type=ResultType.DOUBLE,
                description=RESULT_DESCRIPTIONS[ResultType.DOUBLE],
                batter_out=False,
                runners_advance=2,
                batter_advances=2,
                allows_extra_bases=True,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.TRIPLE: GameResult(
                result_type=ResultType.TRIPLE,
                description=RESULT_DESCRIPTIONS[ResultType.TRIPLE],
                batter_out=False,
                runners_advance=3,
                batter_advances=3,
                allows_extra_bases=False,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.HOME_RUN: GameResult(
                result_type=ResultType.HOME_RUN,
                description=RESULT_DESCRIPTIONS[ResultType.HOME_RUN],
                batter_out=False,
                runners_advance=4,  # All runners score
                batter_advances=4,
                allows_extra_bases=False,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.POP_UP: GameResult(
                result_type=ResultType.POP_UP,
                description=RESULT_DESCRIPTIONS[ResultType.POP_UP],
                batter_out=True,
                runners_advance=0,
                batter_advances=0,
                allows_extra_bases=False,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.STRIKEOUT: GameResult(
                result_type=ResultType.STRIKEOUT,
                description=RESULT_DESCRIPTIONS[ResultType.STRIKEOUT],
                batter_out=True,
                runners_advance=0,
                batter_advances=0,
                allows_extra_bases=False,
                allows_double_play=False,
                allows_tag_up=False,
            ),
            ResultType.GROUND_BALL: GameResult(
                result_type=ResultType.GROUND_BALL,
                description=RESULT_DESCRIPTIONS[ResultType.GROUND_BALL],
                batter_out=True,
                runners_advance=1,  # Runners advance on ground ball
                batter_advances=0,
                allows_extra_bases=False,
                allows_double_play=True,
                allows_tag_up=False,
            ),
            ResultType.FLY_BALL: GameResult(
                result_type=ResultType.FLY_BALL,
                description=RESULT_DESCRIPTIONS[ResultType.FLY_BALL],
                batter_out=True,
                runners_advance=0,
                batter_advances=0,
                allows_extra_bases=True,
                allows_double_play=False,
                allows_tag_up=True,
            ),
        }
    
    def get_result(self, result_type: ResultType) -> GameResult:
        """Get the game result for a specific result type."""
        return self.result_mappings[result_type]
    
    def process_basic_result(self, result_type: ResultType, bases: List[Optional[int]], 
                           outs: int, game_mode: str = "basic") -> Dict[str, Any]:
        """Process a basic game result and return the updated game state."""
        result = self.get_result(result_type)
        
        # Initialize the update
        update = {
            "batter_out": result.batter_out,
            "runners_advance": result.runners_advance,
            "batter_advances": result.batter_advances,
            "description": result.description,
            "result_type": result_type.value,
            "new_bases": bases.copy(),
            "new_outs": outs,
            "runs_scored": 0,
            "extra_base_attempts": [],
            "double_play_attempt": None,
            "allows_extra_bases": result.allows_extra_bases,
            "allows_double_play": result.allows_double_play,
            "allows_tag_up": result.allows_tag_up,
        }
        
        # Handle batter result
        if result.batter_out:
            update["new_outs"] += 1
        
        # Handle runner advancement (simplified for now)
        if result.runners_advance > 0:
            runs = self._advance_runners_simple(update["new_bases"], result.runners_advance)
            update["runs_scored"] += runs
        
        # Handle home run
        if result.result_type == ResultType.HOME_RUN:
            # Count all runners on base
            for base_idx in range(1, 4):
                if update["new_bases"][base_idx] is not None:
                    update["runs_scored"] += 1
                    update["new_bases"][base_idx] = None
            # Batter scores
            update["runs_scored"] += 1
        
        # Handle advanced rules if applicable
        if game_mode in ["advanced", "expert"]:
            self._process_advanced_rules(update, result, bases, outs)
        
        return update
    
    def _advance_runners_simple(self, bases: List[Optional[int]], bases_to_advance: int) -> int:
        """Advance all runners by the specified number of bases (simplified)."""
        runs_scored = 0
        
        # Start from third base and work backwards
        for base_num in range(3, 0, -1):
            if bases[base_num] is not None:
                new_base = base_num + bases_to_advance
                if new_base >= 4:  # Runner scores
                    runs_scored += 1
                    bases[base_num] = None
                else:
                    # Move runner to new base (simplified - doesn't handle collisions)
                    if bases[new_base] is None:
                        bases[new_base] = bases[base_num]
                        bases[base_num] = None
        
        return runs_scored
    
    def _process_advanced_rules(self, update: Dict, result: GameResult, 
                               bases: List[Optional[int]], outs: int) -> None:
        """Process advanced game rules."""
        # Handle double play attempts
        if result.allows_double_play and outs < 2:
            if bases[1] is not None:  # Runner on first
                update["double_play_attempt"] = {
                    "possible": True,
                    "runner_on_first": bases[1],
                }
        
        # Handle extra base attempts
        if result.allows_extra_bases:
            update["extra_base_attempts"] = self._get_extra_base_opportunities(
                update["new_bases"], outs
            )
    
    def _get_extra_base_opportunities(self, bases: List[Optional[int]], 
                                    outs: int) -> List[Dict]:
        """Get opportunities for extra base attempts."""
        opportunities = []
        
        # Check for runners on second or third
        for base_num in [2, 3]:
            if bases[base_num] is not None:
                if base_num == 3 and outs < 3:  # Runner on third can try to score
                    opportunities.append({
                        "runner": bases[base_num],
                        "from_base": base_num,
                        "to_base": 4,  # Home
                        "type": "tag_up" if outs > 0 else "extra_base"
                    })
                elif base_num == 2 and bases[3] is None and outs < 3:  # Runner on second can try for third
                    opportunities.append({
                        "runner": bases[base_num],
                        "from_base": base_num,
                        "to_base": 3,
                        "type": "tag_up" if outs > 0 else "extra_base"
                    })
        
        return opportunities
    
    def determine_pitch_advantage(self, pitcher_control: int, batter_on_base: int, 
                                dice_roll: int) -> bool:
        """Determine if the pitcher has the advantage based on the rules."""
        pitcher_total = dice_roll + pitcher_control
        return pitcher_total > batter_on_base
    
    def get_result_from_chart(self, chart: Dict[str, int], roll: int) -> ResultType:
        """
        Get the result from a player's chart based on the roll.
        Chart format: {"SO": 2, "GB": 4, "FB": 3, "BB": 2, "1B": 5, "2B": 2, "HR": 2}
        This means: rolls 1-2 = SO, 3-6 = GB, 7-9 = FB, etc.
        """
        current_position = 0
        
        for result_str, count in chart.items():
            current_position += count
            if roll <= current_position:
                # Convert string to ResultType
                return self._convert_chart_string_to_result(result_str)
        
        # Default to strikeout if something goes wrong
        return ResultType.STRIKEOUT
    
    def _convert_chart_string_to_result(self, result_str: str) -> ResultType:
        """Convert chart string notation to ResultType enum."""
        mapping = {
            "SO": ResultType.STRIKEOUT,
            "PU": ResultType.POP_UP,
            "GB": ResultType.GROUND_BALL,
            "FB": ResultType.FLY_BALL,
            "BB": ResultType.BB,
            "1B": ResultType.SINGLE,
            "1B+": ResultType.SINGLE_PLUS,
            "2B": ResultType.DOUBLE,
            "3B": ResultType.TRIPLE,
            "HR": ResultType.HOME_RUN,
        }
        return mapping.get(result_str, ResultType.STRIKEOUT)
    
    # --- Advanced Mechanics ---
    
    def attempt_extra_base(
        self,
        runner_speed: str,
        from_base: int,
        to_base: int,
        outfield_fielding: int,
        outs: int,
        dice_roll: int
    ) -> Tuple[bool, int, str]:
        """
        Attempt to take an extra base after a hit.
        
        Args:
            runner_speed: Speed rating ("A", "B", or "C")
            from_base: Base advancing from (1-3)
            to_base: Base advancing to (2-4/home)
            outfield_fielding: Total outfield fielding bonus
            outs: Current number of outs
            dice_roll: d20 roll for the attempt
            
        Returns:
            Tuple of (success, total_roll, description)
        """
        # Get runner's speed value
        speed_value = SPEED_VALUES.get(runner_speed, 12)
        
        # Add bonuses
        target = speed_value
        if to_base == 4:  # Going home
            target += OUTFIELD_THROW_BONUS_FROM_THIRD
        if outs == 2:  # Two outs
            target += TWO_OUTS_BONUS
        
        # Outfield throws
        defense_total = dice_roll + outfield_fielding
        
        # Runner is safe if defense doesn't beat target
        success = defense_total <= target
        
        if success:
            description = f"Runner safe! Defense rolled {defense_total}, needed >{target}"
        else:
            description = f"Runner out! Defense rolled {defense_total}, runner's target was {target}"
        
        return success, defense_total, description
    
    def attempt_tag_up(
        self,
        runner_speed: str,
        from_base: int,
        to_base: int,
        outfield_fielding: int,
        outs: int,
        dice_roll: int
    ) -> Tuple[bool, int, str]:
        """
        Attempt to tag up on a fly ball.
        Uses same mechanics as extra base attempt.
        
        Args:
            runner_speed: Speed rating ("A", "B", or "C")
            from_base: Base tagging from (2-3)
            to_base: Base advancing to (3-4/home)
            outfield_fielding: Total outfield fielding bonus
            outs: Current number of outs
            dice_roll: d20 roll for the attempt
            
        Returns:
            Tuple of (success, total_roll, description)
        """
        return self.attempt_extra_base(
            runner_speed,
            from_base,
            to_base,
            outfield_fielding,
            outs,
            dice_roll
        )
    
    def attempt_double_play(
        self,
        batter_speed: str,
        infield_fielding: int,
        dice_roll: int
    ) -> Tuple[bool, int, str]:
        """
        Attempt a double play on a ground ball with runner on first.
        Runner on first is always out, this determines if batter is out too.
        
        Args:
            batter_speed: Batter's speed rating ("A", "B", or "C")
            infield_fielding: Total infield fielding bonus
            dice_roll: d20 roll for the attempt
            
        Returns:
            Tuple of (double_play_turned, total_roll, description)
        """
        # Get batter's speed value
        speed_value = SPEED_VALUES.get(batter_speed, 12)
        
        # Infield throws
        defense_total = dice_roll + infield_fielding
        
        # Double play if defense beats batter's speed
        double_play = defense_total > speed_value
        
        if double_play:
            description = f"Double play! Defense rolled {defense_total}, beat batter's speed {speed_value}"
        else:
            description = f"Runner on first out, batter safe. Defense rolled {defense_total}, needed >{speed_value}"
        
        return double_play, defense_total, description
    
    def process_ground_ball_with_runners(
        self,
        bases: List[Optional[int]],
        outs: int
    ) -> Tuple[List[Optional[int]], int]:
        """
        Process ground ball result with proper runner advancement.
        - Runner on first is out if attempting double play
        - Runners on second and third advance
        - Runners don't score if it's the third out
        
        Args:
            bases: Current base situation
            outs: Current number of outs
            
        Returns:
            Tuple of (new_bases, runs_scored)
        """
        new_bases = bases.copy()
        runs_scored = 0
        
        # Runners on 2nd and 3rd advance
        if new_bases[3] is not None:
            # Runner on third scores (unless it would be the third out)
            if outs < 2:
                runs_scored += 1
            new_bases[3] = None
        
        if new_bases[2] is not None:
            # Runner on second moves to third
            new_bases[3] = new_bases[2]
            new_bases[2] = None
        
        return new_bases, runs_scored

