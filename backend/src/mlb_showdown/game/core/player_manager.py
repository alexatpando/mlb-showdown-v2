"""
Player manager for MLB Showdown game.
Handles player operations, team roster management, and position validation.
"""

from typing import Dict, List, Optional, Set, Tuple
from ...database.models import PlayerCard
from ..constants import Position, PlayerType


class PlayerManager:
    """Manages player data and team operations."""
    
    def __init__(self, player_cards: List[PlayerCard]) -> None:
        """
        Initialize the player manager.
        
        Args:
            player_cards: List of PlayerCard objects to manage
        """
        self.players: Dict[int, PlayerCard] = {card.id: card for card in player_cards}
        self.teams: Dict[str, List[int]] = {}  # team_name -> list of player IDs
        
        # Organize players by team
        for card in player_cards:
            team_name = card.team if card.team else "Unknown"
            if team_name not in self.teams:
                self.teams[team_name] = []
            self.teams[team_name].append(card.id)
    
    def get_player(self, player_id: int) -> Optional[PlayerCard]:
        """Get a player by ID."""
        return self.players.get(player_id)
    
    def get_team_players(self, team_name: str) -> List[PlayerCard]:
        """Get all players for a team."""
        if team_name not in self.teams:
            return []
        
        return [self.players[player_id] for player_id in self.teams[team_name]]
    
    def get_pitchers(self, players: List[PlayerCard], pitcher_type: Optional[PlayerType] = None) -> List[PlayerCard]:
        """
        Get pitchers from a list of players, optionally filtered by type.
        
        Args:
            players: List of PlayerCard objects
            pitcher_type: Optional PlayerType to filter (STARTER, RELIEF, CLOSER)
            
        Returns:
            List of pitcher cards
        """
        pitchers = [p for p in players if p.player_type in [PlayerType.STARTER, PlayerType.RELIEF, PlayerType.CLOSER]]
        
        if pitcher_type:
            pitchers = [p for p in pitchers if p.player_type == pitcher_type]
        
        return pitchers
    
    def get_starters(self, players: List[PlayerCard]) -> List[PlayerCard]:
        """Get starting pitchers from a list of players."""
        return self.get_pitchers(players, PlayerType.STARTER)
    
    def get_relievers(self, players: List[PlayerCard]) -> List[PlayerCard]:
        """Get relief pitchers from a list of players."""
        return self.get_pitchers(players, PlayerType.RELIEF)
    
    def get_closers(self, players: List[PlayerCard]) -> List[PlayerCard]:
        """Get closers from a list of players."""
        return self.get_pitchers(players, PlayerType.CLOSER)
    
    def get_hitters(self, players: List[PlayerCard]) -> List[PlayerCard]:
        """Get non-pitcher players from a list of players."""
        return [p for p in players if p.player_type == PlayerType.HITTER]
    
    def can_play_position(self, player: PlayerCard, position: Position) -> bool:
        """
        Check if a player can play a specific position.
        
        Args:
            player: PlayerCard to check
            position: Position to validate
            
        Returns:
            True if player can play the position
        """
        # Pitchers can only pitch
        if player.player_type != PlayerType.HITTER and position != Position.PITCHER:
            return False
        
        # Check positions field (stored as JSON array)
        if not player.positions:
            return False
        
        positions = player.positions if isinstance(player.positions, list) else []
        
        # Direct position match
        if position.value in positions:
            return True
        
        # Check for wildcard positions
        if Position.OUTFIELD.value in positions and position in [Position.LEFT_FIELD, Position.CENTER_FIELD, Position.RIGHT_FIELD]:
            return True
        
        if Position.INFIELD.value in positions and position in [Position.FIRST_BASE, Position.SECOND_BASE, Position.THIRD_BASE, Position.SHORTSTOP]:
            return True
        
        # First base can be played by anyone in expert mode (handled separately)
        return False
    
    def get_fielding_bonus(self, player: PlayerCard, position: Position) -> int:
        """
        Get the fielding bonus for a player at a specific position.
        
        Args:
            player: PlayerCard to check
            position: Position to get bonus for
            
        Returns:
            Fielding bonus (can be negative for out-of-position play)
        """
        # Pitchers and catchers have +0 fielding (catchers use ARM instead)
        if player.player_type != PlayerType.HITTER:
            return 0
        
        if position == Position.CATCHER:
            return 0  # Catchers use ARM stat
        
        # Get fielding from positions field
        if player.fielding:
            return player.fielding
        
        return 0
    
    def validate_lineup(self, lineup: List[PlayerCard]) -> Dict[str, any]:
        """
        Validate that a lineup is legal.
        
        Args:
            lineup: List of 9 PlayerCard objects in batting order
            
        Returns:
            Dict with 'valid', 'errors', and 'warnings' keys
        """
        errors = []
        warnings = []
        
        # Check lineup length
        if len(lineup) != 9:
            errors.append(f"Lineup must have exactly 9 players, got {len(lineup)}")
        
        # Check for None/invalid players
        for i, player in enumerate(lineup):
            if not player:
                errors.append(f"Player at position {i+1} is invalid")
        
        # Check for duplicate players
        if lineup:
            player_ids = [player.id for player in lineup if player]
            if len(player_ids) != len(set(player_ids)):
                errors.append("Lineup contains duplicate players")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
    
    def validate_fielding(self, fielding: Dict[Position, PlayerCard], allow_out_of_position: bool = False) -> Dict[str, any]:
        """
        Validate that fielding positions are legal.
        
        Args:
            fielding: Dict mapping Position to PlayerCard
            allow_out_of_position: If True, allows first base out-of-position (expert mode)
            
        Returns:
            Dict with 'valid', 'errors', and 'warnings' keys
        """
        errors = []
        warnings = []
        
        required_positions = [
            Position.PITCHER, Position.CATCHER, Position.FIRST_BASE,
            Position.SECOND_BASE, Position.THIRD_BASE, Position.SHORTSTOP,
            Position.LEFT_FIELD, Position.CENTER_FIELD, Position.RIGHT_FIELD
        ]
        
        # Check that all required positions are filled
        for position in required_positions:
            if position not in fielding or not fielding[position]:
                errors.append(f"Missing player at {position.value}")
        
        # Check that players can play their assigned positions
        for position, player in fielding.items():
            if not player:
                continue
            
            can_play = self.can_play_position(player, position)
            
            if not can_play:
                if position == Position.FIRST_BASE and allow_out_of_position:
                    # Expert mode: anyone can play first base with penalty
                    warnings.append(f"{player.name} is playing first base out of position (fielding penalty applies)")
                else:
                    errors.append(f"{player.name} cannot play {position.value}")
        
        # Check for duplicate players
        player_ids = [player.id for player in fielding.values() if player]
        if len(player_ids) != len(set(player_ids)):
            errors.append("Fielding contains duplicate players")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
    
    def get_infield_fielding_total(self, fielding: Dict[Position, PlayerCard]) -> int:
        """
        Get the total fielding bonus for infield positions.
        Used for double play attempts.
        
        Args:
            fielding: Dict mapping Position to PlayerCard
            
        Returns:
            Total infield fielding bonus
        """
        infield_positions = [Position.FIRST_BASE, Position.SECOND_BASE, Position.THIRD_BASE, Position.SHORTSTOP]
        total = 0
        
        for position in infield_positions:
            player = fielding.get(position)
            if player:
                total += self.get_fielding_bonus(player, position)
        
        return total
    
    def get_outfield_fielding_total(self, fielding: Dict[Position, PlayerCard]) -> int:
        """
        Get the total fielding bonus for outfield positions.
        Used for extra base attempts.
        
        Args:
            fielding: Dict mapping Position to PlayerCard
            
        Returns:
            Total outfield fielding bonus
        """
        outfield_positions = [Position.LEFT_FIELD, Position.CENTER_FIELD, Position.RIGHT_FIELD]
        total = 0
        
        for position in outfield_positions:
            player = fielding.get(position)
            if player:
                total += self.get_fielding_bonus(player, position)
        
        return total
    
    def get_team_roster_summary(self, players: List[PlayerCard]) -> Dict[str, any]:
        """
        Get a summary of a team roster.
        
        Args:
            players: List of PlayerCard objects
            
        Returns:
            Dict with roster statistics
        """
        return {
            "total_players": len(players),
            "starters": len(self.get_starters(players)),
            "relievers": len(self.get_relievers(players)),
            "closers": len(self.get_closers(players)),
            "hitters": len(self.get_hitters(players)),
            "total_points": sum(card.points or 0 for card in players)
        }

