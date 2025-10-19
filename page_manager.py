"""
Page management module for sheet music scanner.
Handles storing, organizing, and managing captured pages.
"""
import os
import shutil
from typing import List, Optional
from datetime import datetime
import cv2
import numpy as np


class PageManager:
    """Manages captured sheet music pages."""
    
    def __init__(self, output_dir: str = "scanned_sheets"):
        """
        Initialize page manager.
        
        Args:
            output_dir: Directory to store captured pages
        """
        self.output_dir = output_dir
        self.pages: List[str] = []
        self.temp_dir = os.path.join(output_dir, "temp")
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist."""
        os.makedirs(self.output_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
    
    def add_page(self, image: np.ndarray, image_format: str = "jpg") -> str:
        """
        Add a new page to the collection.
        
        Args:
            image: Processed image to save
            image_format: Format to save the image (jpg, png)
            
        Returns:
            Path to the saved image
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"page_{len(self.pages):04d}_{timestamp}.{image_format}"
        filepath = os.path.join(self.temp_dir, filename)
        
        # Save the image
        success = cv2.imwrite(filepath, image)
        
        if not success:
            raise IOError(f"Failed to save image to {filepath}")
        
        # Verify the file was written and is not empty
        if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
            raise IOError(f"Image file was not written properly: {filepath}")
        
        self.pages.append(filepath)
        return filepath
    
    def remove_page(self, index: int) -> bool:
        """
        Remove a page from the collection.
        
        Args:
            index: Index of the page to remove
            
        Returns:
            True if successful, False otherwise
        """
        if 0 <= index < len(self.pages):
            filepath = self.pages[index]
            if os.path.exists(filepath):
                os.remove(filepath)
            self.pages.pop(index)
            return True
        return False
    
    def get_page(self, index: int) -> Optional[np.ndarray]:
        """
        Get a page image by index.
        
        Args:
            index: Index of the page
            
        Returns:
            Image array or None if not found
        """
        if 0 <= index < len(self.pages):
            return cv2.imread(self.pages[index])
        return None
    
    def get_page_count(self) -> int:
        """Get the number of pages."""
        return len(self.pages)
    
    def reorder_pages(self, new_order: List[int]) -> bool:
        """
        Reorder pages according to a new index order.
        
        Args:
            new_order: List of indices in the new order
            
        Returns:
            True if successful, False otherwise
        """
        if len(new_order) != len(self.pages) or set(new_order) != set(range(len(self.pages))):
            return False
        
        self.pages = [self.pages[i] for i in new_order]
        return True
    
    def move_page(self, from_index: int, to_index: int) -> bool:
        """
        Move a page from one position to another.
        
        Args:
            from_index: Current index of the page
            to_index: New index for the page
            
        Returns:
            True if successful, False otherwise
        """
        if 0 <= from_index < len(self.pages) and 0 <= to_index < len(self.pages):
            page = self.pages.pop(from_index)
            self.pages.insert(to_index, page)
            return True
        return False
    
    def clear_all(self):
        """Remove all pages and clean up temporary files."""
        for filepath in self.pages:
            if os.path.exists(filepath):
                os.remove(filepath)
        self.pages.clear()
    
    def get_page_paths(self) -> List[str]:
        """Get list of all page file paths."""
        return self.pages.copy()
    
    def cleanup_temp(self):
        """Clean up temporary directory."""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            self._ensure_directories()
    
    def get_thumbnail(self, index: int, max_size: tuple = (200, 280)) -> Optional[np.ndarray]:
        """
        Get a thumbnail version of a page.
        
        Args:
            index: Index of the page
            max_size: Maximum size for the thumbnail (width, height)
            
        Returns:
            Thumbnail image or None if not found
        """
        image = self.get_page(index)
        if image is None:
            return None
        
        # Calculate scaling factor
        h, w = image.shape[:2]
        scale = min(max_size[0] / w, max_size[1] / h)
        
        if scale < 1.0:
            new_w = int(w * scale)
            new_h = int(h * scale)
            thumbnail = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
            return thumbnail
        
        return image
