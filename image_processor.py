"""
Image processing module for sheet music scanner.
Handles edge detection, perspective correction, and image enhancement.
"""
import cv2
import numpy as np
from typing import Optional, List, Tuple


class ImageProcessor:
    """Processes captured images to detect and correct sheet music pages."""
    
    def __init__(self, 
                 canny_threshold1: int = 50,
                 canny_threshold2: int = 150,
                 min_contour_area: int = 50000,
                 epsilon_factor: float = 0.02):
        """
        Initialize image processor.
        
        Args:
            canny_threshold1: Lower threshold for Canny edge detection
            canny_threshold2: Upper threshold for Canny edge detection
            min_contour_area: Minimum contour area to consider
            epsilon_factor: Approximation accuracy factor for contour simplification
        """
        self.canny_threshold1 = canny_threshold1
        self.canny_threshold2 = canny_threshold2
        self.min_contour_area = min_contour_area
        self.epsilon_factor = epsilon_factor
    
    def detect_edges(self, image: np.ndarray) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Detect the four corners of the sheet music page.
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            Tuple of (success, corners) where corners is a 4x2 array of corner coordinates
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply Canny edge detection
        edges = cv2.Canny(blurred, self.canny_threshold1, self.canny_threshold2)
        
        # Dilate edges to close gaps
        kernel = np.ones((5, 5), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return False, None
        
        # Sort contours by area and get the largest one
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            
            if area < self.min_contour_area:
                continue
            
            # Approximate the contour to a polygon
            epsilon = self.epsilon_factor * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            # If we have a quadrilateral, we found the page
            if len(approx) == 4:
                return True, approx.reshape(4, 2)
        
        return False, None
    
    def order_points(self, pts: np.ndarray) -> np.ndarray:
        """
        Order points in the order: top-left, top-right, bottom-right, bottom-left.
        
        Args:
            pts: Array of 4 points
            
        Returns:
            Ordered array of points
        """
        rect = np.zeros((4, 2), dtype=np.float32)
        
        # Sum and diff to find corners
        s = pts.sum(axis=1)
        diff = np.diff(pts, axis=1)
        
        rect[0] = pts[np.argmin(s)]      # Top-left has smallest sum
        rect[2] = pts[np.argmax(s)]      # Bottom-right has largest sum
        rect[1] = pts[np.argmin(diff)]   # Top-right has smallest diff
        rect[3] = pts[np.argmax(diff)]   # Bottom-left has largest diff
        
        return rect
    
    def is_landscape(self, corners: np.ndarray) -> bool:
        """
        Determine if the detected page is in landscape orientation.
        
        Args:
            corners: Four corner points of the page
            
        Returns:
            True if landscape (wider than tall), False if portrait
        """
        rect = self.order_points(corners.astype(np.float32))
        
        # Calculate width and height of the detected rectangle
        width1 = np.linalg.norm(rect[1] - rect[0])  # Top edge
        width2 = np.linalg.norm(rect[2] - rect[3])  # Bottom edge
        height1 = np.linalg.norm(rect[3] - rect[0])  # Left edge
        height2 = np.linalg.norm(rect[2] - rect[1])  # Right edge
        
        avg_width = (width1 + width2) / 2
        avg_height = (height1 + height2) / 2
        
        return avg_width > avg_height
    
    def apply_perspective_transform(self, 
                                   image: np.ndarray, 
                                   corners: np.ndarray,
                                   target_width: int = 2480,
                                   target_height: int = 3508,
                                   auto_rotate: bool = True) -> np.ndarray:
        """
        Apply perspective transformation to correct the image.
        
        Args:
            image: Input image
            corners: Four corner points of the page
            target_width: Target width for output (A4 at 300dpi = 2480px)
            target_height: Target height for output (A4 at 300dpi = 3508px)
            auto_rotate: Whether to automatically rotate landscape pages to portrait
            
        Returns:
            Warped and corrected image
        """
        # Order the corners
        rect = self.order_points(corners.astype(np.float32))
        
        # Check if we need to rotate for landscape pages
        should_rotate = auto_rotate and self.is_landscape(corners)
        
        if should_rotate:
            # Swap width and height for landscape orientation
            output_width = target_height
            output_height = target_width
        else:
            output_width = target_width
            output_height = target_height
        
        # Destination points for the perspective transform
        dst = np.array([
            [0, 0],
            [output_width - 1, 0],
            [output_width - 1, output_height - 1],
            [0, output_height - 1]
        ], dtype=np.float32)
        
        # Calculate perspective transform matrix
        M = cv2.getPerspectiveTransform(rect, dst)
        
        # Apply the transformation
        warped = cv2.warpPerspective(image, M, (output_width, output_height))
        
        # If landscape, rotate 90 degrees clockwise to make it portrait
        if should_rotate:
            warped = cv2.rotate(warped, cv2.ROTATE_90_CLOCKWISE)
        
        return warped
    
    def enhance_image(self, image: np.ndarray, 
                     apply_adaptive_threshold: bool = False,
                     enhance_contrast: bool = True) -> np.ndarray:
        """
        Enhance the scanned image for better readability.
        
        Args:
            image: Input image
            apply_adaptive_threshold: Whether to apply adaptive thresholding
            enhance_contrast: Whether to enhance contrast
            
        Returns:
            Enhanced image
        """
        result = image.copy()
        
        if enhance_contrast:
            # Convert to LAB color space
            lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            
            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            
            # Merge channels and convert back to BGR
            lab = cv2.merge([l, a, b])
            result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        if apply_adaptive_threshold:
            # Convert to grayscale
            gray = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
            
            # Apply adaptive thresholding
            result = cv2.adaptiveThreshold(
                gray, 255, 
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 
                11, 2
            )
            
            # Convert back to BGR for consistency
            result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
        
        return result
    
    def process_image(self, 
                     image: np.ndarray,
                     target_width: int = 2480,
                     target_height: int = 3508,
                     apply_adaptive_threshold: bool = False,
                     enhance_contrast: bool = True,
                     auto_rotate: bool = True) -> Tuple[bool, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Complete processing pipeline: detect edges, correct perspective, and enhance.
        
        Args:
            image: Input image
            target_width: Target width for output
            target_height: Target height for output
            apply_adaptive_threshold: Whether to apply adaptive thresholding
            enhance_contrast: Whether to enhance contrast
            auto_rotate: Whether to automatically rotate landscape pages to portrait
            
        Returns:
            Tuple of (success, processed_image, detected_corners_visualization)
        """
        # Detect edges
        success, corners = self.detect_edges(image)
        
        if not success or corners is None:
            return False, None, None
        
        # Create visualization of detected corners
        vis_image = image.copy()
        cv2.drawContours(vis_image, [corners.reshape(-1, 1, 2)], -1, (0, 255, 0), 3)
        for corner in corners:
            cv2.circle(vis_image, tuple(corner.astype(int)), 10, (0, 0, 255), -1)
        
        # Apply perspective transformation with auto-rotation
        warped = self.apply_perspective_transform(image, corners, target_width, target_height, auto_rotate)
        
        # Enhance the image
        enhanced = self.enhance_image(warped, apply_adaptive_threshold, enhance_contrast)
        
        return True, enhanced, vis_image
    
    def draw_preview_overlay(self, image: np.ndarray) -> np.ndarray:
        """
        Draw a preview overlay showing detected edges in real-time.
        
        Args:
            image: Input image
            
        Returns:
            Image with overlay
        """
        success, corners = self.detect_edges(image)
        
        overlay = image.copy()
        
        if success and corners is not None:
            # Draw detected page outline in green
            cv2.drawContours(overlay, [corners.reshape(-1, 1, 2)], -1, (0, 255, 0), 3)
            
            # Draw corners as circles
            for corner in corners:
                cv2.circle(overlay, tuple(corner.astype(int)), 8, (0, 0, 255), -1)
            
            # Check if landscape and add rotation indicator
            is_landscape_page = self.is_landscape(corners)
            if is_landscape_page:
                # Add rotation indicator text
                cv2.putText(overlay, "Page Detected (LANDSCAPE - will auto-rotate) - Press SPACE", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Draw rotation arrow indicator
                rect = self.order_points(corners.astype(np.float32))
                center_x = int(np.mean(rect[:, 0]))
                center_y = int(np.mean(rect[:, 1]))
                
                # Draw circular arrow to indicate rotation
                cv2.ellipse(overlay, (center_x, center_y), (40, 40), 0, 0, 270, (255, 255, 0), 3)
                # Draw arrowhead
                arrow_tip = (center_x, center_y - 40)
                cv2.arrowedLine(overlay, (center_x - 10, center_y - 35), arrow_tip, (255, 255, 0), 3, tipLength=0.5)
            else:
                # Add "Page Detected" text
                cv2.putText(overlay, "Page Detected (PORTRAIT) - Press SPACE to capture", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            # No page detected
            cv2.putText(overlay, "No page detected - Adjust positioning", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        return overlay
