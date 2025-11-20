"""
Card image rendering using Pillow.

Generates beautiful MLB Showdown card images with proper templates,
team logos, and chart visualization for all card sets.
"""
import io
from pathlib import Path
from typing import Optional, Dict, Tuple

from PIL import Image, ImageDraw, ImageFont

from ..core.config import get_settings
from ..database.models import PlayerCard, CardSet, Team, UniversalPlayer
from .constants import PlayerType


class CardRenderer:
    """Renders MLB Showdown card images using Pillow."""
    
    # Card dimensions (standard size)
    CARD_WIDTH = 750
    CARD_HEIGHT = 1050
    
    # Chart colors for different results
    CHART_COLORS = {
        # Hitter results
        "SO": "#6B7280",  # Gray
        "GB": "#8B4513",  # Brown
        "FB": "#87CEEB",  # Sky blue
        "BB": "#10B981",  # Green
        "1B": "#FFFFFF",  # White
        "1B+": "#F3F4F6",  # Light gray
        "2B": "#FCD34D",  # Yellow
        "3B": "#FB923C",  # Orange
        "HR": "#EF4444",  # Red
        # Pitcher results
        "PU": "#A855F7",  # Purple
    }
    
    # Set-specific color schemes (primary, secondary, accent)
    SET_COLORS = {
        "2000": ("#1E40AF", "#FFFFFF", "#DC2626"),  # Blue, White, Red
        "2001": ("#059669", "#FFFFFF", "#F59E0B"),  # Green, White, Amber
        "2004": ("#DC2626", "#FFFFFF", "#1E40AF"),  # Red, White, Blue
        "2005": ("#7C3AED", "#FFFFFF", "#EC4899"),  # Purple, White, Pink
        "CLASSIC": ("#92400E", "#FFFFFF", "#D97706"),  # Brown, White, Orange
        "EXPANDED": ("#0891B2", "#FFFFFF", "#8B5CF6"),  # Cyan, White, Violet
    }
    
    def __init__(self):
        """Initialize the card renderer."""
        self.settings = get_settings()
        self.templates_dir = Path(self.settings.card_templates_dir)
        self.logos_dir = Path(self.settings.team_logos_dir)
        
        # Try to load fonts (fallback to default if not available)
        try:
            self.font_title = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
            self.font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
            self.font_medium = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
            self.font_small = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
            self.font_chart = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
        except:
            # Fallback to default font
            self.font_title = ImageFont.load_default()
            self.font_large = ImageFont.load_default()
            self.font_medium = ImageFont.load_default()
            self.font_small = ImageFont.load_default()
            self.font_chart = ImageFont.load_default()
    
    def render_card(
        self, 
        card: PlayerCard,
        card_set: CardSet,
        player: UniversalPlayer,
        team: Optional[Team] = None
    ) -> bytes:
        """
        Render a complete card image.
        
        Args:
            card: Player card with stats and chart
            card_set: Card set for styling
            player: Universal player information
            team: Team for logo and colors
            
        Returns:
            PNG image as bytes
        """
        # Get or create template
        template = self._get_or_create_template(card_set.name, card.player_type)
        
        # Create a copy to draw on
        image = template.copy()
        draw = ImageDraw.Draw(image)
        
        # Render components
        self._render_player_name(draw, player.name)
        self._render_team_logo(image, team)
        self._render_command_outs(draw, card.command, card.outs, card.player_type)
        self._render_chart(draw, card.chart, card_set.chart_max)
        self._render_additional_stats(draw, card)
        self._render_points(draw, card.points)
        
        # Convert to bytes
        return self._image_to_bytes(image)
    
    def _get_or_create_template(self, set_name: str, player_type: str) -> Image.Image:
        """
        Get card template, creating it if it doesn't exist.
        
        Args:
            set_name: Name of the card set
            player_type: HITTER or PITCHER
            
        Returns:
            PIL Image of the template
        """
        # Ensure templates directory exists
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        
        # Construct template filename
        type_suffix = "hitter" if player_type == PlayerType.HITTER else "pitcher"
        template_path = self.templates_dir / f"{set_name.lower()}_{type_suffix}.png"
        
        # Load existing template if available
        if template_path.exists():
            return Image.open(template_path).convert("RGB")
        
        # Create new template
        template = self._create_template(set_name, player_type)
        template.save(template_path)
        return template
    
    def _create_template(self, set_name: str, player_type: str) -> Image.Image:
        """
        Programmatically create a card template.
        
        Args:
            set_name: Name of the card set
            player_type: HITTER or PITCHER
            
        Returns:
            PIL Image of the template
        """
        # Create blank card
        image = Image.new("RGB", (self.CARD_WIDTH, self.CARD_HEIGHT), "white")
        draw = ImageDraw.Draw(image)
        
        # Get colors for this set
        primary, secondary, accent = self.SET_COLORS.get(
            set_name, self.SET_COLORS["2001"]
        )
        
        # Header section (player name area)
        draw.rectangle(
            [(0, 0), (self.CARD_WIDTH, 120)],
            fill=primary
        )
        
        # Main content area border
        draw.rectangle(
            [(10, 130), (self.CARD_WIDTH - 10, self.CARD_HEIGHT - 10)],
            outline=primary,
            width=5
        )
        
        # Command/Outs circle backgrounds
        cmd_center = (self.CARD_WIDTH // 4, 200)
        out_center = (3 * self.CARD_WIDTH // 4, 200)
        
        # Draw circles
        radius = 60
        draw.ellipse(
            [cmd_center[0] - radius, cmd_center[1] - radius,
             cmd_center[0] + radius, cmd_center[1] + radius],
            fill=accent,
            outline=primary,
            width=3
        )
        draw.ellipse(
            [out_center[0] - radius, out_center[1] - radius,
             out_center[0] + radius, out_center[1] + radius],
            fill=accent,
            outline=primary,
            width=3
        )
        
        # Chart area background
        chart_y = 300
        draw.rectangle(
            [(30, chart_y), (self.CARD_WIDTH - 30, chart_y + 450)],
            fill="#F9FAFB",
            outline=primary,
            width=2
        )
        
        # Footer (points area)
        draw.rectangle(
            [(0, self.CARD_HEIGHT - 100), (self.CARD_WIDTH, self.CARD_HEIGHT)],
            fill=secondary,
            outline=primary,
            width=3
        )
        
        return image
    
    def _render_player_name(self, draw: ImageDraw.ImageDraw, name: str) -> None:
        """Render player name in header."""
        # Center the name in the header
        bbox = draw.textbbox((0, 0), name, font=self.font_title)
        text_width = bbox[2] - bbox[0]
        x = (self.CARD_WIDTH - text_width) // 2
        y = 35
        
        # Draw with outline for visibility
        for offset in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
            draw.text((x + offset[0], y + offset[1]), name, fill="black", font=self.font_title)
        draw.text((x, y), name, fill="white", font=self.font_title)
    
    def _render_team_logo(self, image: Image.Image, team: Optional[Team]) -> None:
        """Render team logo if available."""
        if not team:
            return
        
        logo_path = self.logos_dir / f"{team.abbreviation}.png"
        
        # Create simple text-based logo if file doesn't exist
        if not logo_path.exists():
            self._create_text_logo(logo_path, team.abbreviation, team.primary_color)
        
        try:
            logo = Image.open(logo_path).convert("RGBA")
            # Resize to fit
            logo.thumbnail((100, 100), Image.Resampling.LANCZOS)
            # Paste in top right
            image.paste(logo, (self.CARD_WIDTH - 120, 10), logo)
        except Exception:
            pass  # Skip if logo can't be loaded
    
    def _create_text_logo(self, path: Path, abbr: str, color: Optional[str]) -> None:
        """Create a simple text-based team logo."""
        # Ensure directory exists
        path.parent.mkdir(parents=True, exist_ok=True)
        
        logo = Image.new("RGBA", (100, 100), (255, 255, 255, 0))
        draw = ImageDraw.Draw(logo)
        
        # Parse color or use default
        fill_color = color if color else "#1F2937"
        
        # Draw circle background
        draw.ellipse([(5, 5), (95, 95)], fill=fill_color, outline="white", width=3)
        
        # Draw team abbreviation
        try:
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 32)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), abbr, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (100 - text_width) // 2
        y = (100 - text_height) // 2 - 5
        
        draw.text((x, y), abbr, fill="white", font=font)
        
        logo.save(path)
    
    def _render_command_outs(
        self, 
        draw: ImageDraw.ImageDraw, 
        command: int, 
        outs: int,
        player_type: str
    ) -> None:
        """Render command/control and outs."""
        cmd_label = "OB" if player_type == PlayerType.HITTER else "CTRL"
        
        # Command/On-Base
        cmd_x = self.CARD_WIDTH // 4
        cmd_y = 200
        self._draw_centered_text(draw, cmd_x, cmd_y - 15, str(command), self.font_large, "white")
        self._draw_centered_text(draw, cmd_x, cmd_y + 25, cmd_label, self.font_small, "white")
        
        # Outs
        out_x = 3 * self.CARD_WIDTH // 4
        out_y = 200
        self._draw_centered_text(draw, out_x, out_y - 15, str(outs), self.font_large, "white")
        self._draw_centered_text(draw, out_x, out_y + 25, "OUTS", self.font_small, "white")
    
    def _render_chart(
        self, 
        draw: ImageDraw.ImageDraw, 
        chart: Dict[str, int],
        chart_max: int
    ) -> None:
        """Render the results chart."""
        start_x = 50
        start_y = 320
        
        # Determine grid dimensions
        if chart_max == 20:
            cols = 10
            rows = 2
        else:  # 30
            cols = 10
            rows = 3
        
        cell_width = 65
        cell_height = 70
        
        # Create flat list of results
        results = []
        for result, count in sorted(chart.items()):
            results.extend([result] * count)
        
        # Pad to chart_max
        while len(results) < chart_max:
            results.append("")
        
        # Draw grid
        for i in range(chart_max):
            row = i // cols
            col = i % cols
            
            x = start_x + col * cell_width
            y = start_y + row * cell_height
            
            result = results[i] if i < len(results) else ""
            color = self.CHART_COLORS.get(result, "#E5E7EB")
            
            # Draw cell
            draw.rectangle(
                [(x, y), (x + cell_width - 5, y + cell_height - 5)],
                fill=color,
                outline="#000000",
                width=2
            )
            
            # Draw result number (die roll)
            roll = (i % 10) + 1
            self._draw_centered_text(
                draw, x + cell_width // 2 - 2, y + 5, 
                str(roll), self.font_small, "black"
            )
            
            # Draw result text
            if result:
                self._draw_centered_text(
                    draw, x + cell_width // 2 - 2, y + 35,
                    result, self.font_chart, "black"
                )
    
    def _render_additional_stats(self, draw: ImageDraw.ImageDraw, card: PlayerCard) -> None:
        """Render speed, fielding, IP, etc."""
        y = 800
        
        if card.player_type == PlayerType.HITTER:
            # Speed
            if card.speed:
                text = f"SPEED: {card.speed}"
                self._draw_centered_text(
                    draw, self.CARD_WIDTH // 2, y, text, self.font_medium, "black"
                )
                y += 40
            
            # Fielding
            if card.fielding:
                fielding_strs = [f"{pos}: {val}" for pos, val in card.fielding.items()]
                text = f"FIELDING: {', '.join(fielding_strs)}"
                self._draw_centered_text(
                    draw, self.CARD_WIDTH // 2, y, text, self.font_small, "black"
                )
        else:
            # IP for pitchers
            if card.ip:
                text = f"IP: {card.ip}"
                self._draw_centered_text(
                    draw, self.CARD_WIDTH // 2, y, text, self.font_medium, "black"
                )
    
    def _render_points(self, draw: ImageDraw.ImageDraw, points: int) -> None:
        """Render point value."""
        text = f"{points} PTS"
        self._draw_centered_text(
            draw, self.CARD_WIDTH // 2, self.CARD_HEIGHT - 55,
            text, self.font_large, "black"
        )
    
    def _draw_centered_text(
        self, 
        draw: ImageDraw.ImageDraw, 
        x: int, 
        y: int, 
        text: str,
        font: ImageFont.ImageFont,
        fill: str
    ) -> None:
        """Draw text centered at a point."""
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        draw.text((x - text_width // 2, y - text_height // 2), text, fill=fill, font=font)
    
    def _image_to_bytes(self, image: Image.Image) -> bytes:
        """Convert PIL Image to PNG bytes."""
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()

