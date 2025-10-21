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
        Detect the four corners of the sheet music page using improved boundary detection.
        
        This method focuses on finding the actual page edges (white/browned paper vs background)
        rather than detecting content on the page (staff lines, notes, etc.). It uses multiple
        techniques to ensure reliable detection even with frayed or folded corners.
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            Tuple of (success, corners) where corners is a 4x2 array of corner coordinates
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Method 1: Brightness-based thresholding to find the page
        # Sheet music pages are typically bright (white or browned-white)
        # Use Otsu's method to automatically find the best threshold
        _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Morphological operations to clean up the mask and close small gaps
        # This helps with frayed edges and small tears
        kernel = np.ones((7, 7), np.uint8)
        # Close operation: fills small holes and connects nearby regions
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=3)
        # Open operation: removes small noise
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=2)
        
        # Find contours on the thresholded image
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            # Fallback to edge-based detection if threshold method fails
            return self._detect_edges_fallback(gray, blurred)
        
        # Sort contours by area and get the largest one (should be the page)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        for contour in contours[:3]:  # Check top 3 largest contours
            area = cv2.contourArea(contour)
            
            if area < self.min_contour_area:
                continue
            
            # Calculate the perimeter
            perimeter = cv2.arcLength(contour, True)
            
            # First, get the convex hull to find the outermost boundary
            # This helps identify where corners should be (fixes folds), but we'll
            # still detect actual page edges to avoid including background
            hull = cv2.convexHull(contour)
            
            # Try line-based detection with convex hull as boundary constraints
            # This finds actual page edges while using hull to constrain fold corners
            success, corners = self._detect_edges_from_lines(thresh, contour, hull)
            if success and corners is not None:
                # Verify aspect ratio
                rect = self.order_points(corners.astype(np.float32))
                width1 = np.linalg.norm(rect[1] - rect[0])
                width2 = np.linalg.norm(rect[2] - rect[3])
                height1 = np.linalg.norm(rect[3] - rect[0])
                height2 = np.linalg.norm(rect[2] - rect[1])
                
                avg_width = (width1 + width2) / 2
                avg_height = (height1 + height2) / 2
                aspect_ratio = max(avg_width, avg_height) / min(avg_width, avg_height)
                
                if 1.0 <= aspect_ratio <= 2.0:  # Slightly relaxed for line detection
                    return True, corners
                width2 = np.linalg.norm(rect[2] - rect[3])
                height1 = np.linalg.norm(rect[3] - rect[0])
                height2 = np.linalg.norm(rect[2] - rect[1])
                
                avg_width = (width1 + width2) / 2
                avg_height = (height1 + height2) / 2
                aspect_ratio = max(avg_width, avg_height) / min(avg_width, avg_height)
                
                if 1.0 <= aspect_ratio <= 2.0:  # Slightly relaxed for line detection
                    return True, corners
            
            # Fallback: Approximate the contour to a polygon
            # Use adaptive epsilon based on perimeter for better accuracy
            epsilon = self.epsilon_factor * perimeter
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            # If we have a quadrilateral, check if it's page-shaped
            if len(approx) == 4:
                # Verify it's roughly rectangular (aspect ratio check)
                rect = self.order_points(approx.reshape(4, 2).astype(np.float32))
                
                # Calculate width and height
                width1 = np.linalg.norm(rect[1] - rect[0])
                width2 = np.linalg.norm(rect[2] - rect[3])
                height1 = np.linalg.norm(rect[3] - rect[0])
                height2 = np.linalg.norm(rect[2] - rect[1])
                
                avg_width = (width1 + width2) / 2
                avg_height = (height1 + height2) / 2
                
                # Check aspect ratio (typical paper is between 1:1.2 and 1:1.8)
                aspect_ratio = max(avg_width, avg_height) / min(avg_width, avg_height)
                
                if 1.2 <= aspect_ratio <= 1.8:
                    # This looks like a page!
                    return True, approx.reshape(4, 2)
            
            # If we have more than 4 points, try minimum area rectangle
            elif len(approx) > 4:
                # Try line-based detection to handle folded/missing corners
                success, corners = self._detect_edges_from_lines(thresh, contour)
                if success and corners is not None:
                    # Verify aspect ratio
                    rect = self.order_points(corners.astype(np.float32))
                    width1 = np.linalg.norm(rect[1] - rect[0])
                    width2 = np.linalg.norm(rect[2] - rect[3])
                    height1 = np.linalg.norm(rect[3] - rect[0])
                    height2 = np.linalg.norm(rect[2] - rect[1])
                    
                    avg_width = (width1 + width2) / 2
                    avg_height = (height1 + height2) / 2
                    aspect_ratio = max(avg_width, avg_height) / min(avg_width, avg_height)
                    
                    if 1.2 <= aspect_ratio <= 1.8:
                        return True, corners
                
                # Fallback: Fit a minimum area rectangle (handles rotation)
                rect = cv2.minAreaRect(contour)
                box = cv2.boxPoints(rect)
                box = np.intp(box)
                
                # Check if this rectangle is large enough and page-shaped
                width = rect[1][0]
                height = rect[1][1]
                
                if width > 0 and height > 0:
                    aspect_ratio = max(width, height) / min(width, height)
                    
                    if 1.2 <= aspect_ratio <= 1.8 and cv2.contourArea(box) >= self.min_contour_area:
                        # Use the fitted rectangle corners
                        return True, box
        
        # If threshold-based method didn't work, try edge-based detection
        return self._detect_edges_fallback(gray, blurred)
    
    def _detect_edges_fallback(self, gray: np.ndarray, blurred: np.ndarray) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Fallback edge detection using Canny edges.
        
        This is used when the brightness-based method fails (e.g., poor lighting).
        
        Args:
            gray: Grayscale image
            blurred: Blurred grayscale image
            
        Returns:
            Tuple of (success, corners)
        """
        # Apply Canny edge detection with adaptive thresholds
        # Use median-based thresholds for better adaptability
        median_val = np.median(blurred)
        lower = int(max(0, 0.7 * median_val))
        upper = int(min(255, 1.3 * median_val))
        
        edges = cv2.Canny(blurred, lower, upper)
        
        # Dilate edges to close gaps
        kernel = np.ones((5, 5), np.uint8)
        dilated = cv2.dilate(edges, kernel, iterations=2)
        
        # Find contours
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return False, None
        
        # Sort by area
        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        
        for contour in contours[:3]:
            area = cv2.contourArea(contour)
            
            if area < self.min_contour_area:
                continue
            
            # Approximate to polygon
            perimeter = cv2.arcLength(contour, True)
            epsilon = self.epsilon_factor * perimeter
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            # Accept quadrilaterals
            if len(approx) == 4:
                return True, approx.reshape(4, 2)
        
        return False, None
    
    def _detect_edges_from_lines(self, thresh: np.ndarray, contour: np.ndarray, 
                                 hull: Optional[np.ndarray] = None) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Detect page edges by finding straight lines along the page boundary.
        
        This method is robust to folded or missing corners because it finds the
        straight edges of the page and extrapolates to their intersections.
        Uses convex hull to identify the outermost corners as a guide.
        
        Args:
            thresh: Binary threshold image
            contour: The detected page contour
            hull: Optional convex hull of the contour
            
        Returns:
            Tuple of (success, corners) where corners are the 4 intersection points
        """
        # Get the convex hull if not provided - this represents the outermost boundary
        if hull is None:
            hull = cv2.convexHull(contour)
        
        # Get bounding box of the contour (actual page, not hull)
        x, y, w, h = cv2.boundingRect(contour)
        
        # Add margin for edge detection
        margin = 30
        x1 = max(0, x - margin)
        y1 = max(0, y - margin)
        x2 = min(thresh.shape[1], x + w + margin)
        y2 = min(thresh.shape[0], y + h + margin)
        
        # Extract the region of interest
        roi = thresh[y1:y2, x1:x2]
        
        # Create an edge-only mask: find the boundary between white page and dark background
        # Apply edge detection with erosion to find just the page boundary
        kernel = np.ones((5, 5), np.uint8)
        eroded = cv2.erode(roi, kernel, iterations=2)
        page_boundary = roi - eroded  # This highlights just the page edges
        
        # Detect edges on the boundary
        edges = cv2.Canny(page_boundary, 30, 100)
        
        # Dilate slightly to connect nearby edge segments
        kernel = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel, iterations=1)
        
        # Use Hough Line Transform to detect straight edges
        lines = cv2.HoughLinesP(edges, rho=1, theta=np.pi/180, threshold=30,
                                minLineLength=int(min(w, h) * 0.3), maxLineGap=20)
        
        if lines is None or len(lines) < 4:
            return False, None
        
        # Get the extremes from the convex hull to guide edge selection
        hull_points = hull.reshape(-1, 2)
        min_x = np.min(hull_points[:, 0])
        max_x = np.max(hull_points[:, 0])
        min_y = np.min(hull_points[:, 1])
        max_y = np.max(hull_points[:, 1])
        
        # Find the outermost points on each edge from the hull
        top_hull_points = hull_points[hull_points[:, 1] < min_y + h * 0.2]
        bottom_hull_points = hull_points[hull_points[:, 1] > max_y - h * 0.2]
        left_hull_points = hull_points[hull_points[:, 0] < min_x + w * 0.2]
        right_hull_points = hull_points[hull_points[:, 0] > max_x - w * 0.2]
        
        # Group lines by orientation and proximity to hull edges
        horizontal_lines = []
        vertical_lines = []
        
        for line in lines:
            lx1, ly1, lx2, ly2 = line[0]
            
            # Adjust coordinates back to full image space
            lx1, lx2 = lx1 + x1, lx2 + x1
            ly1, ly2 = ly1 + y1, ly2 + y1
            
            # Calculate angle and length
            dx = lx2 - lx1
            dy = ly2 - ly1
            length = np.sqrt(dx*dx + dy*dy)
            
            if length < 50:  # Skip very short lines
                continue
            
            angle = np.abs(np.arctan2(dy, dx) * 180 / np.pi)
            
            # Calculate which edge this line is closest to
            avg_x = (lx1 + lx2) / 2
            avg_y = (ly1 + ly2) / 2
            
            # Classify as horizontal or vertical with position
            if angle < 20 or angle > 160:
                # Horizontal line - classify as top or bottom based on position
                edge_type = 'top' if avg_y < (min_y + max_y) / 2 else 'bottom'
                # Only consider lines near the appropriate edge
                if edge_type == 'top' and avg_y < min_y + h * 0.3:
                    horizontal_lines.append((lx1, ly1, lx2, ly2, length, edge_type))
                elif edge_type == 'bottom' and avg_y > max_y - h * 0.3:
                    horizontal_lines.append((lx1, ly1, lx2, ly2, length, edge_type))
            elif 70 < angle < 110:
                # Vertical line - classify as left or right based on position
                edge_type = 'left' if avg_x < (min_x + max_x) / 2 else 'right'
                # Only consider lines near the appropriate edge
                if edge_type == 'left' and avg_x < min_x + w * 0.3:
                    vertical_lines.append((lx1, ly1, lx2, ly2, length, edge_type))
                elif edge_type == 'right' and avg_x > max_x - w * 0.3:
                    vertical_lines.append((lx1, ly1, lx2, ly2, length, edge_type))
        
        # Filter lines by edge type
        top_lines = [l for l in horizontal_lines if l[5] == 'top']
        bottom_lines = [l for l in horizontal_lines if l[5] == 'bottom']
        left_lines = [l for l in vertical_lines if l[5] == 'left']
        right_lines = [l for l in vertical_lines if l[5] == 'right']
        
        # Need at least 1 line for each edge
        if not (top_lines and bottom_lines and left_lines and right_lines):
            return False, None
        
        # Select the best line for each edge
        # For edges, prefer lines that are:
        # 1. Long (more reliable)
        # 2. INSIDE the hull boundary (actual page edge, not background)
        # 3. But not TOO far inside (should be near outer edge)
        top_line = self._select_best_edge_line(top_lines, min_y, 'horizontal', prefer_inside=True)
        bottom_line = self._select_best_edge_line(bottom_lines, max_y, 'horizontal', prefer_inside=True)
        left_line = self._select_best_edge_line(left_lines, min_x, 'vertical', prefer_inside=True)
        right_line = self._select_best_edge_line(right_lines, max_x, 'vertical', prefer_inside=True)
        
        if None in [top_line, bottom_line, left_line, right_line]:
            return False, None
        
        # Find intersections of the four edges
        corners = np.zeros((4, 2), dtype=np.float32)
        
        # Top-left: intersection of top and left
        corners[0] = self._line_intersection(top_line, left_line)
        # Top-right: intersection of top and right
        corners[1] = self._line_intersection(top_line, right_line)
        # Bottom-right: intersection of bottom and right
        corners[2] = self._line_intersection(bottom_line, right_line)
        # Bottom-left: intersection of bottom and left
        corners[3] = self._line_intersection(bottom_line, left_line)
        
        # Verify all corners are valid (not NaN or infinite)
        if np.any(np.isnan(corners)) or np.any(np.isinf(corners)):
            return False, None
        
        # Verify corners are within reasonable bounds
        img_height, img_width = thresh.shape
        for corner in corners:
            if corner[0] < -img_width*0.1 or corner[0] > img_width*1.1:
                return False, None
            if corner[1] < -img_height*0.1 or corner[1] > img_height*1.1:
                return False, None
        
        return True, corners.astype(np.int32)
    
    def _select_best_edge_line(self, lines: List[Tuple[int, int, int, int, float, str]], 
                                extreme_pos: float, orientation: str, prefer_inside: bool = False) -> Optional[Tuple[float, float, float]]:
        """
        Select the best line for an edge based on length and proximity to the extreme position.
        
        Args:
            lines: List of line segments (x1, y1, x2, y2, length, edge_type)
            extreme_pos: The extreme position from convex hull (min_y for top, max_y for bottom, etc.)
            orientation: 'horizontal' or 'vertical'
            prefer_inside: If True, prefer lines slightly inside the extreme (actual page edge vs background)
            
        Returns:
            Line equation in form (a, b, c) where ax + by + c = 0, or None
        """
        if not lines:
            return None
        
        best_line = None
        best_score = -float('inf')
        
        for x1, y1, x2, y2, length, edge_type in lines:
            # Calculate position relative to extreme
            if orientation == 'horizontal':
                avg_pos = (y1 + y2) / 2
            else:  # vertical
                avg_pos = (x1 + x2) / 2
            
            distance = abs(avg_pos - extreme_pos)
            
            # If prefer_inside, bias towards lines slightly inside the hull
            # This finds the actual page edge (where white meets background)
            # rather than the convex hull extreme (which might be fold or background)
            if prefer_inside:
                # Determine if this line is inside or outside the extreme
                is_inside = False
                if edge_type == 'top' and avg_pos > extreme_pos:
                    is_inside = True  # Top edge: inside means lower (greater y)
                elif edge_type == 'bottom' and avg_pos < extreme_pos:
                    is_inside = True  # Bottom edge: inside means higher (lower y)
                elif edge_type == 'left' and avg_pos > extreme_pos:
                    is_inside = True  # Left edge: inside means rightward (greater x)
                elif edge_type == 'right' and avg_pos < extreme_pos:
                    is_inside = True  # Right edge: inside means leftward (lower x)
                
                # If inside and within reasonable range (not too far), prefer it
                # Typical fold/background is 5-30 pixels from true edge
                if is_inside and distance < 50:
                    score = length * 3.0 - distance * 0.5  # Strongly prefer inside edges
                else:
                    score = length * 2.0 - distance  # Standard scoring
            else:
                # Standard scoring: prefer longer lines closer to extreme
                score = length * 2.0 - distance
            
            if score > best_score:
                best_score = score
                # Convert to line equation
                a = y2 - y1
                b = -(x2 - x1)
                c = (x2 - x1) * y1 - (y2 - y1) * x1
                
                # Normalize
                norm = np.sqrt(a*a + b*b)
                if norm > 0:
                    best_line = (a/norm, b/norm, c/norm)
        
        return best_line
    
    def _merge_parallel_lines(self, lines: List[Tuple[int, int, int, int, float]], 
                               edge: str) -> Optional[Tuple[float, float, float]]:
        """
        Merge parallel lines and return the line equation for the specified edge.
        
        Args:
            lines: List of line segments (x1, y1, x2, y2, length)
            edge: Which edge to extract ('top', 'bottom', 'left', 'right')
            
        Returns:
            Line equation in form (a, b, c) where ax + by + c = 0, or None if failed
        """
        if not lines:
            return None
        
        # Convert lines to (a, b, c) form and calculate position
        line_equations = []
        positions = []
        weights = []
        
        for x1, y1, x2, y2, length in lines:
            # Line equation: (y2-y1)x - (x2-x1)y + (x2-x1)y1 - (y2-y1)x1 = 0
            a = y2 - y1
            b = -(x2 - x1)
            c = (x2 - x1) * y1 - (y2 - y1) * x1
            
            # Normalize
            norm = np.sqrt(a*a + b*b)
            if norm > 0:
                a, b, c = a/norm, b/norm, c/norm
                line_equations.append((a, b, c))
                weights.append(length)  # Longer lines get more weight
                
                # Calculate average position
                if edge in ['top', 'bottom']:
                    # For horizontal edges, use y-position
                    positions.append((y1 + y2) / 2)
                else:
                    # For vertical edges, use x-position
                    positions.append((x1 + x2) / 2)
        
        if not line_equations:
            return None
        
        # Select the appropriate edge
        if edge == 'top':
            # Topmost line (smallest y)
            idx = np.argmin(positions)
        elif edge == 'bottom':
            # Bottommost line (largest y)
            idx = np.argmax(positions)
        elif edge == 'left':
            # Leftmost line (smallest x)
            idx = np.argmin(positions)
        else:  # 'right'
            # Rightmost line (largest x)
            idx = np.argmax(positions)
        
        return line_equations[idx]
    
    def _line_intersection(self, line1: Tuple[float, float, float], 
                          line2: Tuple[float, float, float]) -> np.ndarray:
        """
        Find intersection point of two lines.
        
        Args:
            line1: Line equation (a, b, c) where ax + by + c = 0
            line2: Line equation (a, b, c) where ax + by + c = 0
            
        Returns:
            Intersection point (x, y)
        """
        a1, b1, c1 = line1
        a2, b2, c2 = line2
        
        # Solve system of equations:
        # a1*x + b1*y + c1 = 0
        # a2*x + b2*y + c2 = 0
        
        det = a1 * b2 - a2 * b1
        
        if abs(det) < 1e-10:
            # Lines are parallel, return center of image as fallback
            return np.array([np.nan, np.nan], dtype=np.float32)
        
        x = (b1 * c2 - b2 * c1) / det
        y = (a2 * c1 - a1 * c2) / det
        
        return np.array([x, y], dtype=np.float32)
    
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
    
    def apply_white_balance(self, image: np.ndarray, method: str = "auto") -> np.ndarray:
        """
        Apply white balance correction to the image.
        
        Args:
            image: Input image (BGR format)
            method: White balance method - "auto", "grayworld", or "none"
            
        Returns:
            White balanced image
        """
        if method == "none" or image is None:
            return image
        
        result = image.copy()
        
        if method == "auto":
            # Improved white balance for predominantly white images (like sheet music)
            b, g, r = cv2.split(result)
            
            # Use the 95th percentile for white reference
            # This represents the brightest parts (white paper) while avoiding outliers
            b_ref = np.percentile(b, 95)
            g_ref = np.percentile(g, 95)
            r_ref = np.percentile(r, 95)
            
            # Find the maximum reference (should be close to white for sheet music)
            max_ref = max(b_ref, g_ref, r_ref)
            
            # Only apply white balance if there's a detectable color cast
            # and the max reference is reasonably bright (> 200)
            if max_ref > 200 and max(abs(b_ref - g_ref), abs(g_ref - r_ref), abs(r_ref - b_ref)) > 3:
                # Calculate scaling factors to bring all channels to max_ref
                b_scale = max_ref / max(b_ref, 1)
                g_scale = max_ref / max(g_ref, 1)
                r_scale = max_ref / max(r_ref, 1)
                
                # Apply scaling with safeguards
                b = np.clip(b.astype(np.float32) * b_scale, 0, 255).astype(np.uint8)
                g = np.clip(g.astype(np.float32) * g_scale, 0, 255).astype(np.uint8)
                r = np.clip(r.astype(np.float32) * r_scale, 0, 255).astype(np.uint8)
                
                result = cv2.merge([b, g, r])
        
        elif method == "grayworld":
            # More sophisticated gray world algorithm
            result = cv2.xphoto.createSimpleWB().balanceWhite(result)
        
        return result
    
    def whiten_background(self, image: np.ndarray, intensity: int = 50) -> np.ndarray:
        """
        Whiten the background of the image while preserving contrast with dark elements.
        This is specifically designed for sheet music and documents with brown/yellow tint.
        
        Args:
            image: Input image
            intensity: Whitening intensity (0-100, 0=none, 50=medium, 100=maximum)
            
        Returns:
            Whitened image
        """
        if intensity <= 0:
            return image
        
        # Convert to LAB color space for better control
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Calculate the intensity factor (0.0 to 1.0)
        factor = intensity / 100.0
        
        # Increase L channel (lightness) more for brighter pixels (background)
        # This whitens the background while preserving dark text/notes
        l_float = l.astype(np.float32)
        
        # Apply non-linear whitening: brighter pixels get pushed more toward white
        # Dark pixels (text/notes) are preserved
        l_max = np.max(l_float)
        if l_max > 0:
            # Normalize to 0-1
            l_norm = l_float / 255.0
            
            # Apply power curve to push bright areas toward white
            # Higher power = more aggressive whitening of backgrounds
            power = 1.0 - (factor * 0.5)  # Range: 1.0 to 0.5
            l_whitened = np.power(l_norm, power)
            
            # Scale back and apply intensity
            l_result = l_float * (1 - factor) + (l_whitened * 255.0) * factor
            l = np.clip(l_result, 0, 255).astype(np.uint8)
        
        # Reduce yellow/brown tint by neutralizing b channel (blue-yellow)
        # Push b channel toward neutral (128) for bright areas
        b_float = b.astype(np.float32)
        l_mask = (l_float > 128).astype(np.float32)  # Only affect bright areas
        b_neutral = 128 * np.ones_like(b_float)
        b_result = b_float * (1 - factor * l_mask) + b_neutral * (factor * l_mask)
        b = np.clip(b_result, 0, 255).astype(np.uint8)
        
        # Merge back
        lab_whitened = cv2.merge([l, a, b])
        result = cv2.cvtColor(lab_whitened, cv2.COLOR_LAB2BGR)
        
        return result
    
    def apply_denoising(self, image: np.ndarray, strength: int = 5) -> np.ndarray:
        """
        Apply denoising to reduce image noise.
        
        Args:
            image: Input image
            strength: Denoising strength (0-20, 0=none, 10=medium, 20=strong)
            
        Returns:
            Denoised image
        """
        if strength <= 0:
            return image
        
        # Use fast non-local means denoising
        if len(image.shape) == 3:
            # Color image
            denoised = cv2.fastNlMeansDenoisingColored(image, None, strength, strength, 7, 21)
        else:
            # Grayscale image
            denoised = cv2.fastNlMeansDenoising(image, None, strength, 7, 21)
        
        return denoised
    
    def adjust_brightness(self, image: np.ndarray, adjustment: int = 0) -> np.ndarray:
        """
        Adjust image brightness.
        
        Args:
            image: Input image
            adjustment: Brightness adjustment (-100 to +100, 0=no change)
            
        Returns:
            Brightness-adjusted image
        """
        if adjustment == 0:
            return image
        
        # Convert to HSV for brightness adjustment
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
        h, s, v = cv2.split(hsv)
        
        # Adjust value (brightness) channel
        v = np.clip(v + adjustment, 0, 255)
        
        hsv = cv2.merge([h, s, v]).astype(np.uint8)
        result = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
        
        return result
    
    def apply_sharpening(self, image: np.ndarray, strength: int = 0) -> np.ndarray:
        """
        Apply sharpening to enhance edges.
        
        Args:
            image: Input image
            strength: Sharpening strength (0-10, 0=none)
            
        Returns:
            Sharpened image
        """
        if strength <= 0:
            return image
        
        # Create sharpening kernel
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]]) * (strength / 10.0)
        kernel[1, 1] = 1 + (8 * strength / 10.0)
        
        # Apply kernel
        sharpened = cv2.filter2D(image, -1, kernel)
        
        return sharpened
    
    def convert_to_monochrome(self, image: np.ndarray, threshold: int = 200) -> np.ndarray:
        """
        Convert image to pure black and white (monochrome).
        
        Args:
            image: Input image (BGR format)
            threshold: Threshold value for binarization (0-255)
                      Values above threshold become white, below become black
            
        Returns:
            Monochrome image (still in BGR format for consistency)
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply binary threshold
        # For sheet music: white paper (high values) should be white
        # Black notes/text (low values) should be black
        _, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
        
        # Convert back to BGR for consistency with other processing
        monochrome = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
        
        return monochrome
    
    def enhance_image(self, image: np.ndarray, 
                     apply_adaptive_threshold: bool = False,
                     enhance_contrast: bool = True,
                     contrast_method: str = "clahe",
                     denoise_strength: int = 5,
                     contrast_clip_limit: float = 2.0,
                     white_balance: bool = True,
                     brightness_adjustment: int = 0,
                     sharpness: int = 0,
                     convert_to_monochrome: bool = False,
                     monochrome_threshold: int = 200,
                     whiten_background: int = 0) -> np.ndarray:
        """
        Enhance the scanned image for better readability.
        
        Args:
            image: Input image
            apply_adaptive_threshold: Whether to apply adaptive thresholding
            enhance_contrast: Whether to enhance contrast
            contrast_method: Method for contrast enhancement ("clahe", "simple", "histogram")
            denoise_strength: Strength of denoising (0-20)
            contrast_clip_limit: CLAHE clip limit for contrast (1.0-4.0)
            white_balance: Whether to apply white balance correction
            brightness_adjustment: Brightness adjustment (-100 to +100)
            sharpness: Sharpening strength (0-10)
            convert_to_monochrome: Whether to convert to pure black & white
            monochrome_threshold: Threshold for monochrome conversion (0-255)
            whiten_background: Background whitening intensity (0-100, removes brown/yellow tint)
            
        Returns:
            Enhanced image
        """
        result = image.copy()
        
        # Apply white balance first (if enabled and not converting to monochrome)
        if white_balance and not convert_to_monochrome:
            result = self.apply_white_balance(result, method="auto")
        
        # Apply background whitening (removes brown/yellow tint)
        if whiten_background > 0 and not convert_to_monochrome:
            result = self.whiten_background(result, intensity=whiten_background)
        
        # Apply denoising
        if denoise_strength > 0:
            result = self.apply_denoising(result, strength=denoise_strength)
        
        # Adjust brightness
        if brightness_adjustment != 0:
            result = self.adjust_brightness(result, adjustment=brightness_adjustment)
        
        # Enhance contrast
        if enhance_contrast:
            if contrast_method == "simple":
                # Simple global contrast enhancement - no blotchiness
                # Works well for sheet music with uniform backgrounds
                alpha = 1.0 + (contrast_clip_limit - 1.0) * 0.3  # Convert clip limit to alpha
                beta = 0
                result = cv2.convertScaleAbs(result, alpha=alpha, beta=beta)
                
            elif contrast_method == "histogram":
                # Global histogram equalization - smooth and uniform
                # Good for overall contrast without local artifacts
                lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB)
                l, a, b = cv2.split(lab)
                l = cv2.equalizeHist(l)
                lab = cv2.merge([l, a, b])
                result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
                
            else:  # "clahe" (default)
                # CLAHE with large tiles to avoid blotchiness
                # Larger tiles = smoother, less localized processing
                # 64x64 works well for predominantly uniform backgrounds (like white paper)
                lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB)
                l, a, b = cv2.split(lab)
                clahe = cv2.createCLAHE(clipLimit=contrast_clip_limit, tileGridSize=(64, 64))
                l = clahe.apply(l)
                lab = cv2.merge([l, a, b])
                result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        # Apply sharpening
        if sharpness > 0:
            result = self.apply_sharpening(result, strength=sharpness)
        
        # Convert to monochrome (pure black & white) if requested
        if convert_to_monochrome:
            result = self.convert_to_monochrome(result, threshold=monochrome_threshold)
        
        # Apply adaptive threshold last if requested (alternative to monochrome)
        elif apply_adaptive_threshold:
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
                     contrast_method: str = "clahe",
                     auto_rotate: bool = True,
                     denoise_strength: int = 5,
                     contrast_clip_limit: float = 2.0,
                     white_balance: bool = True,
                     brightness_adjustment: int = 0,
                     sharpness: int = 0,
                     convert_to_monochrome: bool = False,
                     monochrome_threshold: int = 200,
                     whiten_background: int = 0) -> Tuple[bool, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Complete processing pipeline: detect edges, correct perspective, and enhance.
        
        Args:
            image: Input image
            target_width: Target width for output
            target_height: Target height for output
            apply_adaptive_threshold: Whether to apply adaptive thresholding
            enhance_contrast: Whether to enhance contrast
            contrast_method: Method for contrast ("clahe", "simple", "histogram")
            auto_rotate: Whether to automatically rotate landscape pages to portrait
            denoise_strength: Strength of denoising (0-20)
            contrast_clip_limit: CLAHE clip limit for contrast (1.0-4.0)
            white_balance: Whether to apply white balance correction
            brightness_adjustment: Brightness adjustment (-100 to +100)
            sharpness: Sharpening strength (0-10)
            convert_to_monochrome: Whether to convert to pure black & white
            monochrome_threshold: Threshold for monochrome conversion (0-255)
            whiten_background: Background whitening intensity (0-100, removes brown/yellow tint)
            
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
        
        # Enhance the image with all processing options
        enhanced = self.enhance_image(
            warped, 
            apply_adaptive_threshold=apply_adaptive_threshold,
            enhance_contrast=enhance_contrast,
            contrast_method=contrast_method,
            denoise_strength=denoise_strength,
            contrast_clip_limit=contrast_clip_limit,
            white_balance=white_balance,
            brightness_adjustment=brightness_adjustment,
            sharpness=sharpness,
            convert_to_monochrome=convert_to_monochrome,
            monochrome_threshold=monochrome_threshold,
            whiten_background=whiten_background
        )
        
        return True, enhanced, vis_image
    
    def process_image_with_corners(self, 
                     image: np.ndarray,
                     corners: np.ndarray,
                     target_width: int = 2480,
                     target_height: int = 3508,
                     apply_adaptive_threshold: bool = False,
                     enhance_contrast: bool = True,
                     contrast_method: str = "clahe",
                     auto_rotate: bool = True,
                     denoise_strength: int = 5,
                     contrast_clip_limit: float = 2.0,
                     white_balance: bool = True,
                     brightness_adjustment: int = 0,
                     sharpness: int = 0,
                     convert_to_monochrome: bool = False,
                     monochrome_threshold: int = 200,
                     whiten_background: int = 0) -> Tuple[bool, Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Complete processing pipeline using pre-detected corners.
        
        Args:
            image: Input image
            corners: Pre-detected corners (4x2 array)
            target_width: Target width for output
            target_height: Target height for output
            apply_adaptive_threshold: Whether to apply adaptive thresholding
            enhance_contrast: Whether to enhance contrast
            contrast_method: Method for contrast ("clahe", "simple", "histogram")
            auto_rotate: Whether to automatically rotate landscape pages to portrait
            denoise_strength: Strength of denoising (0-20)
            contrast_clip_limit: CLAHE clip limit for contrast (1.0-4.0)
            white_balance: Whether to apply white balance correction
            brightness_adjustment: Brightness adjustment (-100 to +100)
            sharpness: Sharpening strength (0-10)
            convert_to_monochrome: Whether to convert to pure black & white
            monochrome_threshold: Threshold for monochrome conversion (0-255)
            whiten_background: Background whitening intensity (0-100, removes brown/yellow tint)
            
        Returns:
            Tuple of (success, processed_image, detected_corners_visualization)
        """
        if corners is None or len(corners) != 4:
            return False, None, None
        
        # Create visualization of detected corners
        vis_image = image.copy()
        corners_int = corners.astype(np.int32).reshape(-1, 1, 2)
        cv2.drawContours(vis_image, [corners_int], -1, (0, 255, 0), 3)
        for corner in corners:
            cv2.circle(vis_image, tuple(corner.astype(int)), 10, (0, 0, 255), -1)
        
        # Apply perspective transformation with auto-rotation
        warped = self.apply_perspective_transform(image, corners, target_width, target_height, auto_rotate)
        
        # Enhance the image with all processing options
        enhanced = self.enhance_image(
            warped, 
            apply_adaptive_threshold=apply_adaptive_threshold,
            enhance_contrast=enhance_contrast,
            contrast_method=contrast_method,
            denoise_strength=denoise_strength,
            contrast_clip_limit=contrast_clip_limit,
            white_balance=white_balance,
            brightness_adjustment=brightness_adjustment,
            sharpness=sharpness,
            convert_to_monochrome=convert_to_monochrome,
            monochrome_threshold=monochrome_threshold,
            whiten_background=whiten_background
        )
        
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
