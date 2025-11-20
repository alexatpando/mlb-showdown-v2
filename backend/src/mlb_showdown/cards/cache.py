"""
Image caching system for card images.

Provides file-based caching to avoid regenerating card images on every request.
"""
import hashlib
from pathlib import Path
from typing import Optional

from ..core.config import get_settings


class ImageCache:
    """File-based cache for card images."""
    
    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize the image cache.
        
        Args:
            cache_dir: Directory to store cached images. 
                      Defaults to settings.card_image_cache_dir
        """
        settings = get_settings()
        self.cache_dir = Path(cache_dir or settings.card_image_cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_cache_key(self, card_id: int, set_name: str) -> str:
        """
        Generate a cache key for a card.
        
        Args:
            card_id: ID of the card
            set_name: Name of the card set
            
        Returns:
            Cache key string
        """
        return f"card_{card_id}_{set_name}.png"
    
    def get_cache_path(self, card_id: int, set_name: str) -> Path:
        """
        Get the full path to a cached image.
        
        Args:
            card_id: ID of the card
            set_name: Name of the card set
            
        Returns:
            Path to the cached image file
        """
        cache_key = self.get_cache_key(card_id, set_name)
        return self.cache_dir / cache_key
    
    def get(self, card_id: int, set_name: str) -> Optional[bytes]:
        """
        Retrieve a cached image.
        
        Args:
            card_id: ID of the card
            set_name: Name of the card set
            
        Returns:
            Image bytes if cached, None otherwise
        """
        cache_path = self.get_cache_path(card_id, set_name)
        
        if cache_path.exists():
            return cache_path.read_bytes()
        
        return None
    
    def set(self, card_id: int, set_name: str, image_bytes: bytes) -> None:
        """
        Store an image in the cache.
        
        Args:
            card_id: ID of the card
            set_name: Name of the card set
            image_bytes: PNG image data
        """
        cache_path = self.get_cache_path(card_id, set_name)
        cache_path.write_bytes(image_bytes)
    
    def invalidate(self, card_id: int, set_name: str) -> bool:
        """
        Remove a cached image.
        
        Args:
            card_id: ID of the card
            set_name: Name of the card set
            
        Returns:
            True if image was cached and removed, False otherwise
        """
        cache_path = self.get_cache_path(card_id, set_name)
        
        if cache_path.exists():
            cache_path.unlink()
            return True
        
        return False
    
    def clear_all(self) -> int:
        """
        Clear all cached images.
        
        Returns:
            Number of images removed
        """
        count = 0
        for cache_file in self.cache_dir.glob("card_*.png"):
            cache_file.unlink()
            count += 1
        
        return count

