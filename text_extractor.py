"""
OCR module for extracting text from sheet music.
Supports multiple OCR engines: Tesseract, Azure AI Vision, and EasyOCR.
"""
import cv2
import numpy as np
from typing import Optional, Tuple, List
import os

# Try to import various OCR libraries
try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

try:
    import requests
    import json
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False


class TextExtractor:
    """Extracts text from sheet music images using various OCR engines."""
    
    def __init__(self, tesseract_path: Optional[str] = None, ocr_engine: str = "tesseract"):
        """
        Initialize text extractor.
        
        Args:
            tesseract_path: Path to tesseract executable (optional, for Windows)
            ocr_engine: OCR engine to use - "tesseract", "easyocr", or "azure"
        """
        self.ocr_engine = ocr_engine.lower()
        self.easyocr_reader = None
        self.azure_client = None
        
        # Initialize Tesseract
        if self.ocr_engine == "tesseract" or self.ocr_engine == "auto":
            if not TESSERACT_AVAILABLE:
                print("Warning: pytesseract not available")
            elif tesseract_path:
                pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        # Initialize EasyOCR
        if self.ocr_engine == "easyocr":
            if not EASYOCR_AVAILABLE:
                raise ImportError("easyocr is not installed. Install it with: pip install easyocr")
            print("Initializing EasyOCR (this may take a moment on first run)...")
            self.easyocr_reader = easyocr.Reader(['en'], gpu=False)
            print("EasyOCR initialized!")
        
        # Initialize Azure AI Vision
        if self.ocr_engine == "azure":
            if not AZURE_AVAILABLE:
                raise ImportError("Azure AI Vision SDK not installed. Install it with: pip install azure-ai-vision-imageanalysis")
            
            # Get credentials from environment variables
            self.azure_endpoint = os.environ.get("AZURE_VISION_ENDPOINT")
            self.azure_key = os.environ.get("AZURE_VISION_KEY")
            
            if not self.azure_endpoint or not self.azure_key:
                raise ValueError(
                    "Azure credentials not found. Please set environment variables:\n"
                    "AZURE_VISION_ENDPOINT=your_endpoint\n"
                    "AZURE_VISION_KEY=your_key"
                )
            
            # Ensure endpoint ends with /
            if not self.azure_endpoint.endswith('/'):
                self.azure_endpoint += '/'
            
            print("Azure Computer Vision initialized!")
    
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
        
        # Use a more robust approach: horizontal projection
        # Sum pixels in each row - staff lines will have high values
        horizontal_projection = np.sum(binary, axis=1)
        
        # Smooth the projection to reduce noise
        try:
            from scipy.ndimage import gaussian_filter1d
            smoothed = gaussian_filter1d(horizontal_projection, sigma=2)
        except:
            # Fallback if scipy not available - simple moving average
            kernel_size = 5
            kernel = np.ones(kernel_size) / kernel_size
            smoothed = np.convolve(horizontal_projection, kernel, mode='same')
        
        # Find peaks in the projection (these are likely staff lines)
        # A staff line should have high horizontal projection value
        height = image.shape[0]
        width = image.shape[1]
        
        # Threshold: consider rows with significant black content
        # Staff lines typically occupy 20-50% of the width
        threshold = width * 30  # Adjust threshold based on image width
        
        # Find all rows above threshold
        # But start searching from at least 10% down to avoid title text
        start_search_y = int(height * 0.10)  # Skip top 10%
        
        staff_candidates = []
        for y in range(start_search_y, height):
            if smoothed[y] > threshold:
                staff_candidates.append(y)
        
        if not staff_candidates:
            # If no staff detected, return top 30% as default
            return int(height * 0.30)
        
        # Find groups of staff lines (5 lines close together = one staff)
        # Look for the first group
        staff_groups = []
        current_group = [staff_candidates[0]]
        
        for i in range(1, len(staff_candidates)):
            # If this candidate is close to the previous one (within ~20 pixels)
            # it's part of the same staff
            if staff_candidates[i] - staff_candidates[i-1] < 20:
                current_group.append(staff_candidates[i])
            else:
                # New group starting
                if len(current_group) >= 3:  # At least 3 lines = likely a staff
                    staff_groups.append(current_group)
                current_group = [staff_candidates[i]]
        
        # Don't forget the last group
        if len(current_group) >= 3:
            staff_groups.append(current_group)
        
        if not staff_groups:
            # No valid staff group found - look for clusters of lines
            # Use a different approach: find the first significant cluster
            for i in range(len(staff_candidates) - 2):
                # Check if we have at least 3 lines within 100 pixels
                if staff_candidates[i+2] - staff_candidates[i] < 100:
                    first_staff_y = staff_candidates[i]
                    break
            else:
                # Ultimate fallback
                first_staff_y = staff_candidates[0] if staff_candidates else int(height * 0.30)
        else:
            # Use the first line of the first staff group
            first_staff_y = staff_groups[0][0]
        
        # Add some margin above the staff to include text/tempo markings
        # But be more conservative - use 3% instead of 5%
        margin = int(height * 0.03)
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
            # Default to top 30% if detection fails or gives invalid result
            staff_y = int(image.shape[0] * 0.30)
        
        # Ensure we have at least some minimum height
        min_height = 100  # Minimum 100 pixels (increased from 50)
        if staff_y < min_height:
            staff_y = min(min_height, int(image.shape[0] * 0.30))
        
        # Also ensure we don't go below 30% of the page even if detection suggests less
        # This helps catch cases where staff detection stops too early
        min_percent = int(image.shape[0] * 0.30)
        staff_y = max(staff_y, min_percent)
        
        # Crop to only the region above the staff - FULL WIDTH
        # Explicitly use the entire width to avoid cutting off text on the right
        metadata_region = image[0:staff_y, 0:image.shape[1]]
        
        # Verify the crop is not empty
        if metadata_region.size == 0:
            # Fallback to top 30%
            staff_y = int(image.shape[0] * 0.30)
            metadata_region = image[0:staff_y, 0:image.shape[1]]
        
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
        Extract text from an image using the configured OCR engine.
        
        Args:
            image: Input image (BGR or grayscale)
            preprocess: Preprocessing mode - "none", "light", "medium", or "heavy"
            metadata_only: If True, only extract text from above the first staff
            
        Returns:
            Extracted text as a string
        """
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
            
            # Preprocess if requested (except for Azure which does its own)
            if self.ocr_engine == "azure":
                processed_image = processing_image
            elif preprocess == "none":
                processed_image = processing_image
            else:
                processed_image = self.preprocess_for_ocr(processing_image, mode=preprocess)
            
            # Verify preprocessed image is valid
            if processed_image is None or processed_image.size == 0:
                return "Error: Preprocessing resulted in empty image"
            
            # Route to appropriate OCR engine
            if self.ocr_engine == "easyocr":
                return self._extract_with_easyocr(processed_image)
            elif self.ocr_engine == "azure":
                return self._extract_with_azure(processed_image)
            else:  # tesseract (default)
                return self._extract_with_tesseract(processed_image)
            
        except Exception as e:
            return f"Error during OCR: {str(e)}"
    
    def _extract_with_tesseract(self, image: np.ndarray) -> str:
        """Extract text using Tesseract OCR."""
        if not TESSERACT_AVAILABLE:
            return "Error: Tesseract OCR not available"
        
        # Configure Tesseract for better music-related text extraction
        # PSM 3 = Fully automatic page segmentation (default)
        custom_config = r'--oem 3 --psm 3'
        
        # Extract text
        text = pytesseract.image_to_string(image, config=custom_config)
        return text.strip()
    
    def _extract_with_easyocr(self, image: np.ndarray) -> str:
        """Extract text using EasyOCR."""
        if not self.easyocr_reader:
            return "Error: EasyOCR not initialized"
        
        # EasyOCR expects RGB format
        if len(image.shape) == 2:
            # Grayscale to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            # BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Extract text
        results = self.easyocr_reader.readtext(image_rgb, detail=0)
        
        # Join all detected text
        text = '\n'.join(results)
        return text.strip()
    
    def _extract_with_azure(self, image: np.ndarray) -> str:
        """Extract text using Azure Computer Vision REST API."""
        if not self.azure_endpoint or not self.azure_key:
            return "Error: Azure Computer Vision not initialized"
        
        try:
            # Encode image to bytes
            if len(image.shape) == 2:
                # Convert grayscale to BGR
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            
            # Encode to PNG
            success, encoded_image = cv2.imencode('.png', image)
            if not success:
                return "Error: Failed to encode image"
            
            image_bytes = encoded_image.tobytes()
            
            # Azure Computer Vision Read API endpoint
            analyze_url = f"{self.azure_endpoint}vision/v3.2/read/analyze"
            
            headers = {
                'Ocp-Apim-Subscription-Key': self.azure_key,
                'Content-Type': 'application/octet-stream'
            }
            
            # Submit image for analysis
            response = requests.post(analyze_url, headers=headers, data=image_bytes)
            response.raise_for_status()
            
            # Get operation location from response headers
            operation_url = response.headers.get("Operation-Location")
            if not operation_url:
                return "Error: No operation location returned"
            
            # Poll for results
            import time
            max_attempts = 10
            for attempt in range(max_attempts):
                time.sleep(1)  # Wait 1 second between polls
                
                result_response = requests.get(operation_url, headers={'Ocp-Apim-Subscription-Key': self.azure_key})
                result_response.raise_for_status()
                result_data = result_response.json()
                
                status = result_data.get("status")
                if status == "succeeded":
                    # Extract text from result
                    text_lines = []
                    read_results = result_data.get("analyzeResult", {}).get("readResults", [])
                    for read_result in read_results:
                        for line in read_result.get("lines", []):
                            text_lines.append(line.get("text", ""))
                    
                    return '\n'.join(text_lines)
                elif status == "failed":
                    return "Error: Azure OCR analysis failed"
            
            return "Error: Azure OCR timed out"
            
        except requests.exceptions.RequestException as e:
            return f"Error: Azure API request failed: {str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"
    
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
