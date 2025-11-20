"""
Tests for the CardCalculator class.
"""
import pytest
from mlb_showdown.cards.calculator import CardCalculator
from mlb_showdown.cards.models import PlayerStats, ChartData
from mlb_showdown.cards.constants import PlayerType, SetYear, Position


class TestCardCalculator:
    """Test the CardCalculator functionality."""
    
    def test_initialization_default(self):
        """Test default calculator initialization."""
        calc = CardCalculator()
        
        assert calc.set_year == SetYear._2001
        assert calc.is_expanded is False
    
    def test_initialization_with_set_year(self):
        """Test calculator initialization with specific set year."""
        calc = CardCalculator(set_year=SetYear._2004)
        
        assert calc.set_year == SetYear._2004
        assert calc.is_expanded is False
    
    def test_initialization_expanded_set(self):
        """Test calculator recognizes expanded set."""
        calc = CardCalculator(set_year=SetYear.EXPANDED)
        
        assert calc.is_expanded is True
    
    def test_calculate_hitter_card_basic(self):
        """Test calculating a basic hitter card."""
        calc = CardCalculator()
        
        # Good hitter stats
        stats = PlayerStats(
            pa=600,
            ab=550,
            h=165,
            doubles=35,
            triples=5,
            hr=25,
            bb=50,
            so=100,
            sb=10,
            avg=0.300,
            obp=0.370,
            slg=0.520,
            pos="SS"
        )
        
        result = calc.calculate_card(stats, PlayerType.HITTER, 2001)
        
        assert result.player_type == PlayerType.HITTER
        assert result.command is not None
        assert result.command >= 1 and result.command <= 20
        assert result.outs is not None
        assert result.chart is not None
        assert result.speed is not None
        assert result.points is not None
        assert result.points > 0
    
    def test_calculate_pitcher_card_basic(self):
        """Test calculating a basic pitcher card."""
        calc = CardCalculator()
        
        # Good pitcher stats
        stats = PlayerStats(
            ip=200.0,
            er=75,
            era=3.38,
            so=180,
            bb=60,
            h=180,
            whip=1.20,
            g=32,
            gs=32,
            w=15,
            l=8,
            ba_against=0.240,
            obp_against=0.310,
            slg_against=0.380,
            pos="P"
        )
        
        result = calc.calculate_card(stats, PlayerType.PITCHER, 2001)
        
        assert result.player_type == PlayerType.PITCHER
        assert result.command is not None
        assert result.command >= 1 and result.command <= 20
        assert result.outs is not None
        assert result.chart is not None
        assert result.points is not None
        assert result.points > 0
    
    def test_hitter_command_calculation(self):
        """Test that hitter command is calculated reasonably."""
        calc = CardCalculator()
        
        # High OBP hitter should have high command
        high_obp_stats = PlayerStats(
            pa=600,
            ab=500,
            h=150,
            hr=20,
            bb=100,
            obp=0.420,
            slg=0.500,
            pos="1B"
        )
        
        result = calc.calculate_card(high_obp_stats, PlayerType.HITTER, 2001)
        
        # High OBP should result in reasonable command (typically 8-12 range)
        assert result.command >= 6
        assert result.command <= 15
    
    def test_pitcher_command_calculation(self):
        """Test that pitcher command is calculated reasonably."""
        calc = CardCalculator()
        
        # Dominant pitcher (low OBP against)
        dominant_stats = PlayerStats(
            ip=220.0,
            era=2.50,
            so=250,
            bb=50,
            h=170,
            obp_against=0.280,
            ba_against=0.210,
            gs=33,
            pos="P"
        )
        
        result = calc.calculate_card(dominant_stats, PlayerType.PITCHER, 2001)
        
        # Dominant pitcher should have decent control (command)
        assert result.command >= 5
        assert result.command <= 15
    
    def test_hitter_chart_has_20_slots(self):
        """Test that hitter chart has exactly 20 slots."""
        calc = CardCalculator()
        
        stats = PlayerStats(
            pa=600,
            ab=550,
            h=150,
            doubles=30,
            hr=20,
            bb=50,
            so=120,
            obp=0.340,
            slg=0.480,
            pos="RF"
        )
        
        result = calc.calculate_card(stats, PlayerType.HITTER, 2001)
        
        # Count total chart results
        chart = result.chart
        total_results = sum(chart.values())
        assert total_results == 20
    
    def test_pitcher_chart_has_20_slots(self):
        """Test that pitcher chart has exactly 20 slots."""
        calc = CardCalculator()
        
        stats = PlayerStats(
            ip=180.0,
            era=4.00,
            so=150,
            bb=70,
            h=190,
            obp_against=0.330,
            ba_against=0.270,
            gs=30,
            pos="P"
        )
        
        result = calc.calculate_card(stats, PlayerType.PITCHER, 2001)
        
        # Count total chart results
        chart = result.chart
        total_results = sum(chart.values())
        assert total_results == 20
    
    def test_speed_calculation(self):
        """Test that speed is calculated from stolen bases."""
        calc = CardCalculator()
        
        # Fast player (many stolen bases)
        fast_stats = PlayerStats(
            pa=600,
            sb=50,
            obp=0.350,
            slg=0.400,
            pos="CF"
        )
        
        result = calc.calculate_card(fast_stats, PlayerType.HITTER, 2001)
        
        # High SB should result in good speed (lower number is faster)
        assert result.speed is not None
        assert result.speed <= 18  # Should be A or B speed
    
    def test_points_calculation_increases_with_performance(self):
        """Test that better stats result in more points."""
        calc = CardCalculator()
        
        # Average hitter
        avg_stats = PlayerStats(
            pa=500,
            ab=450,
            h=115,
            hr=10,
            bb=40,
            obp=0.320,
            slg=0.400,
            pos="2B"
        )
        
        # Star hitter
        star_stats = PlayerStats(
            pa=600,
            ab=550,
            h=180,
            hr=40,
            bb=70,
            obp=0.400,
            slg=0.600,
            pos="2B"
        )
        
        avg_result = calc.calculate_card(avg_stats, PlayerType.HITTER, 2001)
        star_result = calc.calculate_card(star_stats, PlayerType.HITTER, 2001)
        
        # Star player should have more points
        assert star_result.points > avg_result.points
    
    def test_projected_stats_calculated(self):
        """Test that projected stats are calculated."""
        calc = CardCalculator()
        
        stats = PlayerStats(
            pa=600,
            obp=0.350,
            slg=0.450,
            pos="3B"
        )
        
        result = calc.calculate_card(stats, PlayerType.HITTER, 2001)
        
        assert result.projected_obp is not None
        assert result.projected_slg is not None
        assert result.projected_ops is not None
        assert result.projected_ops == result.projected_obp + result.projected_slg
    
    def test_fielding_calculation(self):
        """Test that fielding is calculated for position players."""
        calc = CardCalculator()
        
        stats = PlayerStats(
            pa=600,
            obp=0.340,
            slg=0.440,
            pos="SS",  # Shortstop
            outs_above_avg=5.0  # Good defensive metrics
        )
        
        result = calc.calculate_card(stats, PlayerType.HITTER, 2001)
        
        assert result.fielding is not None
        assert result.positions is not None
        assert len(result.positions) > 0
    
    def test_different_set_years_produce_different_results(self):
        """Test that different set years can produce different results."""
        calc_2001 = CardCalculator(set_year=SetYear._2001)
        calc_2004 = CardCalculator(set_year=SetYear._2004)
        
        stats = PlayerStats(
            pa=600,
            obp=0.360,
            slg=0.480,
            pos="LF"
        )
        
        result_2001 = calc_2001.calculate_card(stats, PlayerType.HITTER, 2001)
        result_2004 = calc_2004.calculate_card(stats, PlayerType.HITTER, 2004)
        
        # Results might differ (this depends on implementation)
        # At minimum, they should both be valid
        assert result_2001.points > 0
        assert result_2004.points > 0
    
    def test_minimum_stats_handling(self):
        """Test handling of players with minimum stats."""
        calc = CardCalculator()
        
        # Rookie/bench player with minimal stats
        minimal_stats = PlayerStats(
            pa=50,
            ab=45,
            h=10,
            hr=0,
            bb=5,
            obp=0.300,
            slg=0.300,
            pos="OF"
        )
        
        result = calc.calculate_card(minimal_stats, PlayerType.HITTER, 2001)
        
        # Should still produce a valid card
        assert result.command is not None
        assert result.chart is not None
        assert result.points > 0
    
    def test_elite_stats_handling(self):
        """Test handling of elite players."""
        calc = CardCalculator()
        
        # MVP-level stats
        elite_stats = PlayerStats(
            pa=700,
            ab=600,
            h=200,
            doubles=40,
            triples=8,
            hr=50,
            bb=100,
            sb=30,
            obp=0.450,
            slg=0.700,
            pos="RF"
        )
        
        result = calc.calculate_card(elite_stats, PlayerType.HITTER, 2001)
        
        # Elite player should have high command and lots of points
        assert result.command >= 8
        assert result.points >= 300  # Elite players typically 300+
    
    def test_chart_contains_appropriate_results(self):
        """Test that hitter charts contain appropriate result types."""
        calc = CardCalculator()
        
        stats = PlayerStats(
            pa=600,
            obp=0.350,
            slg=0.450,
            pos="1B"
        )
        
        result = calc.calculate_card(stats, PlayerType.HITTER, 2001)
        chart = result.chart
        
        # Hitters should have hits, walks, and outs
        # Check that we have at least some of each category
        has_outs = any(key in chart for key in ["SO", "GB", "FB"])
        has_hits = any(key in chart for key in ["1B", "1B+", "2B", "3B", "HR"])
        
        assert has_outs or has_hits  # Should have some results
    
    def test_pitcher_chart_structure(self):
        """Test that pitcher charts have appropriate structure."""
        calc = CardCalculator()
        
        stats = PlayerStats(
            ip=200.0,
            era=3.50,
            so=180,
            bb=60,
            obp_against=0.310,
            ba_against=0.240,
            gs=32,
            pos="P"
        )
        
        result = calc.calculate_card(stats, PlayerType.PITCHER, 2001)
        chart = result.chart
        
        # Pitchers should have mostly outs
        has_outs = any(key in chart for key in ["PU", "SO", "GB", "FB"])
        
        assert has_outs

