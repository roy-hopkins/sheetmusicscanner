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
        Start capturing from the webcam.
        
        Returns:
            bool: True if camera started successfully
        """
        try:
            # Try DirectShow backend first (faster on Windows)
            print("Attempting to open camera with DirectShow backend...")
            self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            
            if not self.cap.isOpened():
                print("DirectShow failed, falling back to default backend...")
                # Fallback to default backend
                self.cap = cv2.VideoCapture(self.camera_index)
            else:
                print("✓ Using DirectShow backend")
            
            if not self.cap.isOpened():
                print("❌ Failed to open camera")
                return False
            
            # Get backend name
            backend_name = self.cap.getBackendName()
            print(f"Active backend: {backend_name}")
            
            # Set FPS first (critical for performance!)
            print("Setting camera FPS to 30...")
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            
            # Try different methods to reduce buffer lag
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            
            # Additional performance settings for DirectShow
            if backend_name == "DSHOW":
                # Use MJPEG format for faster transfer (compressed)
                self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
                # Try setting auto exposure to 1 (on) instead of 3
                self.cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)
            
            # Get actual camera settings
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = self.cap.get(cv2.CAP_PROP_FPS)
            
            print(f"Camera started successfully:")
            print(f"  Requested: {self.width}x{self.height}")
            print(f"  Actual: {actual_width}x{actual_height}")
            print(f"  FPS: {fps}")
            print(f"  Buffer size: {int(self.cap.get(cv2.CAP_PROP_BUFFERSIZE))}")
            
            # Warm up the camera by grabbing a few frames
            print("Warming up camera...")
            for _ in range(5):
                self.cap.grab()
            
            return True
        except Exception as e:
            print(f"❌ Error starting camera: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a single frame from the webcam.
        
        Returns:
            Tuple of (success, frame) where success is True if frame was read successfully
        """
        if self.cap is None or not self.cap.isOpened():
            return False, None
        
        # Use grab() + retrieve() instead of read() for better performance
        # grab() quickly grabs the latest frame without decoding
        # retrieve() decodes only the grabbed frame
        # This is faster than read() which does both sequentially
        ret = self.cap.grab()
        if not ret:
            return False, None
        
        ret, frame = self.cap.retrieve()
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
