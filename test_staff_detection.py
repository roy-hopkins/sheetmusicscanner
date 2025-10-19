"""
Test script to verify improved staff detection for text extraction.
Tests both the detection accuracy and full-width extraction.
"""

import cv2
import numpy as np
from text_extractor import TextExtractor
import os

def create_test_sheet_music():
    """Create a synthetic sheet music image for testing."""
    # Create white background
    height, width = 800, 1200
    img = np.ones((height, width, 3), dtype=np.uint8) * 255
    
    # Add title text at top (should be extracted)
    cv2.putText(img, "Symphony No. 5", (50, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 3)
    cv2.putText(img, "Ludwig van Beethoven", (50, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    
    # Add text on the RIGHT side (this was being cut off)
    cv2.putText(img, "Op. 67", (width - 200, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.putText(img, "1808", (width - 200, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    
    # Add tempo marking (should be included)
    cv2.putText(img, "Allegro con brio", (50, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    
    # Add first staff starting at y=200
    staff_start_y = 200
    staff_spacing = 15  # Distance between staff lines
    
    # Draw 5 staff lines (first staff)
    for i in range(5):
        y = staff_start_y + (i * staff_spacing)
        cv2.line(img, (30, y), (width - 30, y), (0, 0, 0), 2)
    
    # Add some notes on the staff (should NOT be extracted)
    for x in [100, 200, 300, 400, 500]:
        cv2.circle(img, (x, staff_start_y + 30), 10, (0, 0, 0), -1)
    
    # Add second staff
    second_staff_y = 350
    for i in range(5):
        y = second_staff_y + (i * staff_spacing)
        cv2.line(img, (30, y), (width - 30, y), (0, 0, 0), 2)
    
    return img, staff_start_y

def test_staff_detection():
    """Test the improved staff detection."""
    print("Testing Improved Staff Detection")
    print("=" * 70)
    
    # Create test image
    test_img, actual_staff_y = create_test_sheet_music()
    
    # Save test image
    output_dir = "staff_detection_test"
    os.makedirs(output_dir, exist_ok=True)
    cv2.imwrite(os.path.join(output_dir, "test_sheet_music.png"), test_img)
    print(f"✓ Created test image (staff actually starts at y={actual_staff_y})")
    
    # Create extractor
    try:
        extractor = TextExtractor()
    except ImportError as e:
        print(f"❌ Error: {e}")
        print("Please install pytesseract: pip install pytesseract")
        return
    
    # Test 1: Detect first staff
    print(f"\nTest 1: Staff Detection")
    print("-" * 70)
    detected_y = extractor.detect_first_staff(test_img)
    print(f"Actual first staff position: y={actual_staff_y}")
    print(f"Detected staff position: y={detected_y}")
    
    difference = abs(detected_y - actual_staff_y)
    print(f"Difference: {difference} pixels")
    
    if difference < 50:
        print("✅ PASS: Detection is reasonably accurate")
    else:
        print("⚠️  WARNING: Detection is off by more than 50 pixels")
    
    # Test 2: Extract metadata region
    print(f"\nTest 2: Metadata Region Extraction")
    print("-" * 70)
    metadata_region, crop_y = extractor.extract_metadata_region(test_img)
    
    print(f"Metadata region extracted:")
    print(f"  Height: {metadata_region.shape[0]} pixels (0 to {crop_y})")
    print(f"  Width: {metadata_region.shape[1]} pixels")
    print(f"  Full width: {test_img.shape[1]} pixels")
    
    if metadata_region.shape[1] == test_img.shape[1]:
        print("✅ PASS: Full width preserved (text on right won't be cut off)")
    else:
        print(f"❌ FAIL: Width reduced from {test_img.shape[1]} to {metadata_region.shape[1]}")
    
    # Save the extracted region
    cv2.imwrite(os.path.join(output_dir, "extracted_metadata_region.png"), metadata_region)
    print(f"✓ Saved extracted region to {output_dir}/extracted_metadata_region.png")
    
    # Test 3: Visual verification with marked boundaries
    print(f"\nTest 3: Visual Verification")
    print("-" * 70)
    
    # Create visualization
    vis_img = test_img.copy()
    
    # Draw the detected crop line in RED
    cv2.line(vis_img, (0, crop_y), (vis_img.shape[1], crop_y), (0, 0, 255), 3)
    cv2.putText(vis_img, f"DETECTED CROP: y={crop_y}", (50, crop_y - 10), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    
    # Draw the actual staff position in GREEN
    cv2.line(vis_img, (0, actual_staff_y), (vis_img.shape[1], actual_staff_y), (0, 255, 0), 3)
    cv2.putText(vis_img, f"ACTUAL STAFF: y={actual_staff_y}", (50, actual_staff_y + 25), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    cv2.imwrite(os.path.join(output_dir, "detection_visualization.png"), vis_img)
    print(f"✓ Saved visualization to {output_dir}/detection_visualization.png")
    print(f"  RED line = Detected crop position")
    print(f"  GREEN line = Actual staff position")
    
    # Test 4: OCR extraction
    print(f"\nTest 4: Text Extraction")
    print("-" * 70)
    
    try:
        extracted_text = extractor.extract_text(test_img, preprocess="light", metadata_only=True)
        print("Extracted text:")
        print("-" * 40)
        print(extracted_text)
        print("-" * 40)
        
        # Check if key text is present
        expected_texts = ["Symphony", "Beethoven", "Allegro", "Op", "67", "1808"]
        found_count = sum(1 for text in expected_texts if text.lower() in extracted_text.lower())
        
        print(f"\nFound {found_count}/{len(expected_texts)} expected text elements")
        
        if found_count >= len(expected_texts) * 0.6:  # At least 60% found
            print("✅ PASS: Most expected text extracted")
        else:
            print("⚠️  WARNING: Some text may be missing")
            
        # Check for right-side text specifically
        if "67" in extracted_text or "1808" in extracted_text:
            print("✅ PASS: Right-side text detected (Op. 67 / 1808)")
        else:
            print("⚠️  WARNING: Right-side text may be missing")
            
    except Exception as e:
        print(f"❌ Error during text extraction: {e}")
    
    print("\n" + "=" * 70)
    print("Summary:")
    print("• Check the images in 'staff_detection_test/' folder")
    print("• detection_visualization.png shows the crop line vs actual staff")
    print("• extracted_metadata_region.png shows what OCR will process")
    print("• Red line should be AT OR ABOVE the green line")
    print("• Width should be full page width to capture right-side text")
    print("=" * 70)

if __name__ == "__main__":
    test_staff_detection()
    print("\n✅ Test complete!")
