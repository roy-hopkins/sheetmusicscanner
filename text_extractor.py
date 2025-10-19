"""
OCR module for extracting text from sheet music.
Uses Tesseract OCR to extract text from scanned images.
"""
import cv2
import numpy as np
from typing import Optional, Tuple
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False


class TextExtractor:
    """Extracts text from sheet music images using OCR."""
    
    def __init__(self, tesseract_path: Optional[str] = None):
        """
        Initialize text extractor.
        
        Args:
            tesseract_path: Path to tesseract executable (optional, for Windows)
        """
        if not TESSERACT_AVAILABLE:
            raise ImportError("pytesseract is not installed. Install it with: pip install pytesseract")
        
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    def detect_first_staff(self, image: np.ndarray) -> Optional[int]:
        """
        Detect the y-coordinate of the first music staff.
        
        Args:
            image: Input image (BGR or grayscale)
            
        Returns:
            Y-coordinate of the first staff, or None if not detected
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        # Apply binary threshold to get black lines on white background
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Detect horizontal lines (staff lines are long horizontal lines)
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (100, 1))
        detect_horizontal = cv2.morphologyEx(binary, cv2.MORPH_OPEN, horizontal_kernel, iterations=2)
        
        # Find contours of horizontal lines
        contours, _ = cv2.findContours(detect_horizontal, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            # If no staff detected, return top 25% as default
            return int(image.shape[0] * 0.25)
        
        # Get y-coordinates of all horizontal lines
        y_coords = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            # Only consider long horizontal lines (likely staff lines)
            if w > image.shape[1] * 0.3:  # At least 30% of image width
                y_coords.append(y)
        
        if not y_coords:
            return int(image.shape[0] * 0.25)
        
        # Sort y-coordinates and find the first cluster (first staff)
        y_coords.sort()
        
        # The first staff line should be in the upper portion of the image
        # Look for the first significant horizontal line
        first_staff_y = y_coords[0]
        
        # Add some margin above the staff (to include tempo/dynamic markings just above staff)
        margin = int(image.shape[0] * 0.05)  # 5% margin
        return max(0, first_staff_y - margin)
    
    def extract_metadata_region(self, image: np.ndarray) -> Tuple[np.ndarray, int]:
        """
        Extract only the metadata region (above the first staff) from the image.
        
        Args:
            image: Input image (BGR or grayscale)
            
        Returns:
            Tuple of (cropped_image, crop_line_y)
        """
        # Check if image is valid
        if image is None or image.size == 0:
            raise ValueError("Input image is empty or None")
        
        # Detect first staff
        staff_y = self.detect_first_staff(image)
        
        if staff_y is None or staff_y <= 0:
            # Default to top 25% if detection fails or gives invalid result
            staff_y = int(image.shape[0] * 0.25)
        
        # Ensure we have at least some minimum height
        min_height = 50  # Minimum 50 pixels
        if staff_y < min_height:
            staff_y = min(min_height, int(image.shape[0] * 0.25))
        
        # Crop to only the region above the staff
        metadata_region = image[0:staff_y, :]
        
        # Verify the crop is not empty
        if metadata_region.size == 0:
            # Fallback to top 25%
            staff_y = int(image.shape[0] * 0.25)
            metadata_region = image[0:staff_y, :]
        
        return metadata_region, staff_y
    
    def preprocess_for_ocr(self, image: np.ndarray, mode: str = "light") -> np.ndarray:
        """
        Preprocess image for better OCR results.
        
        Args:
            image: Input image (BGR format)
            mode: Preprocessing mode - "light", "medium", or "heavy"
            
        Returns:
            Preprocessed image
        """
        # Validate input
        if image is None or image.size == 0:
            raise ValueError("Input image is empty or None")
        
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        
        if mode == "light":
            # Minimal preprocessing - just grayscale
            # Good for already clean, high-quality scans
            return gray
        
        elif mode == "medium":
            # Light denoising and contrast enhancement
            # Good for most sheet music
            denoised = cv2.fastNlMeansDenoising(gray, None, 5, 7, 21)
            
            # Mild contrast enhancement
            clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
            enhanced = clahe.apply(denoised)
            
            return enhanced
        
        else:  # "heavy"
            # Aggressive preprocessing for poor quality scans
            # Denoise
            denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
            
            # Increase contrast
            clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
            enhanced = clahe.apply(denoised)
            
            # Apply adaptive thresholding to get better text contrast
            binary = cv2.adaptiveThreshold(
                enhanced, 255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                11, 2
            )
            
            return binary
    
    def extract_text(self, image: np.ndarray, preprocess: str = "light", metadata_only: bool = True) -> str:
        """
        Extract text from an image using OCR.
        
        Args:
            image: Input image (BGR or grayscale)
            preprocess: Preprocessing mode - "none", "light", "medium", or "heavy"
            metadata_only: If True, only extract text from above the first staff
            
        Returns:
            Extracted text as a string
        """
        if not TESSERACT_AVAILABLE:
            return "Error: Tesseract OCR not available"
        
        try:
            # Validate input image
            if image is None or image.size == 0:
                return "Error: Input image is empty or invalid"
            
            # Extract only metadata region if requested
            if metadata_only:
                processing_image, crop_y = self.extract_metadata_region(image)
                
                # Verify the extracted region is valid
                if processing_image is None or processing_image.size == 0:
                    return "Error: Failed to extract metadata region (cropped image is empty)"
            else:
                processing_image = image
            
            # Preprocess if requested
            if preprocess == "none":
                processed_image = processing_image
            else:
                processed_image = self.preprocess_for_ocr(processing_image, mode=preprocess)
            
            # Verify preprocessed image is valid
            if processed_image is None or processed_image.size == 0:
                return "Error: Preprocessing resulted in empty image"
            
            # Configure Tesseract for better music-related text extraction
            # PSM 3 = Fully automatic page segmentation (default)
            # PSM 6 = Assume a single uniform block of text
            # PSM 11 = Sparse text. Find as much text as possible in no particular order
            custom_config = r'--oem 3 --psm 3'
            
            # Extract text
            text = pytesseract.image_to_string(processed_image, config=custom_config)
            
            return text.strip()
            
        except Exception as e:
            return f"Error during OCR: {str(e)}"
    
    def extract_text_with_confidence(self, image: np.ndarray, preprocess: bool = True) -> dict:
        """
        Extract text with confidence scores for each word.
        
        Args:
            image: Input image (BGR or grayscale)
            preprocess: Whether to preprocess the image for better OCR
            
        Returns:
            Dictionary with detailed OCR data
        """
        if not TESSERACT_AVAILABLE:
            return {"error": "Tesseract OCR not available"}
        
        try:
            # Preprocess if requested
            if preprocess:
                processed_image = self.preprocess_for_ocr(image)
            else:
                processed_image = image
            
            # Get detailed data
            data = pytesseract.image_to_data(processed_image, output_type=pytesseract.Output.DICT)
            
            # Extract text with confidence
            results = {
                'full_text': pytesseract.image_to_string(processed_image).strip(),
                'words': [],
                'average_confidence': 0
            }
            
            confidences = []
            for i in range(len(data['text'])):
                if int(data['conf'][i]) > 0:  # Only include recognized text
                    word_info = {
                        'text': data['text'][i],
                        'confidence': int(data['conf'][i]),
                        'left': data['left'][i],
                        'top': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i]
                    }
                    results['words'].append(word_info)
                    confidences.append(int(data['conf'][i]))
            
            if confidences:
                results['average_confidence'] = sum(confidences) / len(confidences)
            
            return results
            
        except Exception as e:
            return {"error": f"Error during OCR: {str(e)}"}
    
    def is_tesseract_installed(self) -> bool:
        """
        Check if Tesseract is properly installed and accessible.
        
        Returns:
            True if Tesseract is available, False otherwise
        """
        if not TESSERACT_AVAILABLE:
            return False
        
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False
    
    def get_tesseract_languages(self) -> list:
        """
        Get list of installed Tesseract languages.
        
        Returns:
            List of language codes
        """
        if not TESSERACT_AVAILABLE:
            return []
        
        try:
            langs = pytesseract.get_languages()
            return langs
        except Exception:
            return []
