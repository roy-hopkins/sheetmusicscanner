"""
Webcam capture module for sheet music scanner.
Handles webcam initialization and frame capture.
"""
import cv2
import numpy as np
from typing import Optional, Tuple


class WebcamCapture:
    """Manages webcam operations for capturing sheet music pages."""
    
    def __init__(self, camera_index: int = 0, width: int = 1920, height: int = 1080):
        """
        Initialize webcam capture.
        
        Args:
            camera_index: Index of the camera to use (default: 0)
            width: Desired frame width
            height: Desired frame height
        """
        self.camera_index = camera_index
        self.width = width
        self.height = height
        self.cap: Optional[cv2.VideoCapture] = None
        
    def start(self) -> bool:
        """
        Start the webcam capture.
        
        Returns:
            True if camera started successfully, False otherwise
        """
        self.cap = cv2.VideoCapture(self.camera_index)
        
        if not self.cap.isOpened():
            print(f"Error: Could not open camera {self.camera_index}")
            return False
            
        # Set resolution
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        
        # Verify actual resolution
        actual_width = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        actual_height = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        print(f"Camera resolution: {int(actual_width)}x{int(actual_height)}")
        
        return True
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a single frame from the webcam.
        
        Returns:
            Tuple of (success, frame) where success is True if frame was read successfully
        """
        if self.cap is None or not self.cap.isOpened():
            return False, None
            
        ret, frame = self.cap.read()
        return ret, frame
    
    def release(self):
        """Release the webcam resource."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
    
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release()
