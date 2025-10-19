"""
Diagnostic script to test OCR and staff detection on a saved image.
"""
import cv2
import numpy as np
import sys
import os

# Test if we can load the text extractor
try:
    from text_extractor import TextExtractor, TESSERACT_AVAILABLE
    print("✓ text_extractor module loaded successfully")
except Exception as e:
    print(f"✗ Failed to load text_extractor: {e}")
    sys.exit(1)

# Check for images in the temp directory
temp_dir = "scanned_sheets/temp"
if not os.path.exists(temp_dir):
    print(f"✗ Directory not found: {temp_dir}")
    print("  Please capture at least one page first")
    sys.exit(1)

# Find the first image
image_files = [f for f in os.listdir(temp_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
if not image_files:
    print(f"✗ No images found in {temp_dir}")
    print("  Please capture at least one page first")
    sys.exit(1)

image_path = os.path.join(temp_dir, sorted(image_files)[0])
print(f"Testing with image: {image_path}")

# Load the image
image = cv2.imread(image_path)
if image is None:
    print(f"✗ Failed to load image from {image_path}")
    sys.exit(1)

print(f"✓ Image loaded: {image.shape} (height={image.shape[0]}, width={image.shape[1]})")

# Initialize text extractor
if not TESSERACT_AVAILABLE:
    print("✗ Tesseract not available")
    sys.exit(1)

try:
    extractor = TextExtractor()
    print("✓ TextExtractor initialized")
except Exception as e:
    print(f"✗ Failed to initialize TextExtractor: {e}")
    sys.exit(1)

# Test staff detection
print("\n--- Testing Staff Detection ---")
try:
    staff_y = extractor.detect_first_staff(image)
    if staff_y is None:
        print("! Staff detection returned None (will use default 25%)")
        staff_y = int(image.shape[0] * 0.25)
    else:
        print(f"✓ First staff detected at y={staff_y} ({staff_y/image.shape[0]*100:.1f}% down page)")
except Exception as e:
    print(f"✗ Staff detection failed: {e}")
    import traceback
    traceback.print_exc()
    staff_y = None

# Test metadata region extraction
print("\n--- Testing Metadata Region Extraction ---")
try:
    metadata_region, crop_y = extractor.extract_metadata_region(image)
    print(f"✓ Metadata region extracted:")
    print(f"  Original image: {image.shape}")
    print(f"  Crop line at: y={crop_y}")
    print(f"  Metadata region: {metadata_region.shape}")
    
    if metadata_region.size == 0:
        print("✗ WARNING: Metadata region is EMPTY!")
    
    # Save the metadata region for inspection
    output_path = "debug_metadata_region.jpg"
    cv2.imwrite(output_path, metadata_region)
    print(f"✓ Saved metadata region to: {output_path}")
    
except Exception as e:
    print(f"✗ Metadata extraction failed: {e}")
    import traceback
    traceback.print_exc()
    metadata_region = None

# Test preprocessing
print("\n--- Testing Preprocessing ---")
if metadata_region is not None and metadata_region.size > 0:
    for mode in ["light", "medium", "heavy"]:
        try:
            preprocessed = extractor.preprocess_for_ocr(metadata_region, mode=mode)
            print(f"✓ Preprocessed with '{mode}' mode: {preprocessed.shape}")
            
            # Save preprocessed version
            output_path = f"debug_preprocessed_{mode}.jpg"
            cv2.imwrite(output_path, preprocessed)
            print(f"  Saved to: {output_path}")
            
        except Exception as e:
            print(f"✗ Preprocessing with '{mode}' failed: {e}")

# Test full OCR extraction
print("\n--- Testing Full OCR Extraction ---")
if metadata_region is not None and metadata_region.size > 0:
    try:
        text = extractor.extract_text(image, preprocess="light", metadata_only=True)
        print(f"✓ OCR extraction completed")
        print(f"\n--- Extracted Text ---")
        print(text if text else "(No text extracted)")
        print(f"--- End of Text ---\n")
        
    except Exception as e:
        print(f"✗ OCR extraction failed: {e}")
        import traceback
        traceback.print_exc()

# Create visualization with crop line
print("\n--- Creating Visualization ---")
try:
    vis_image = image.copy()
    cv2.line(vis_image, (0, crop_y), (vis_image.shape[1], crop_y), (0, 255, 0), 5)
    cv2.putText(vis_image, f"Metadata extraction line (y={crop_y})", 
               (10, crop_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 0), 3)
    
    output_path = "debug_full_image_with_line.jpg"
    cv2.imwrite(output_path, vis_image)
    print(f"✓ Saved visualization to: {output_path}")
    print(f"  Green line shows where metadata region ends")
    
except Exception as e:
    print(f"✗ Visualization failed: {e}")

print("\n=== Diagnostic Complete ===")
print("\nGenerated debug files:")
print("  - debug_metadata_region.jpg (the extracted region)")
print("  - debug_preprocessed_*.jpg (preprocessed versions)")
print("  - debug_full_image_with_line.jpg (full page with green line)")
