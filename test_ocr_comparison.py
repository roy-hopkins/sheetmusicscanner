"""
Test script to compare OCR accuracy across different engines.
Tests Tesseract, EasyOCR, and Azure AI Vision on the same image.
"""
import cv2
import numpy as np
import sys
import time
from text_extractor import TextExtractor

def create_test_image_with_text():
    """
    Create a test image with various fonts and styles typical of sheet music.
    """
    # Create a white background
    height, width = 400, 1200
    image = np.ones((height, width, 3), dtype=np.uint8) * 255
    
    # Add text with different styles
    font = cv2.FONT_HERSHEY_COMPLEX
    
    # Title (large, decorative-style)
    cv2.putText(image, "Symphony No. 5 in C minor", (50, 80), 
                font, 1.8, (0, 0, 0), 3, cv2.LINE_AA)
    
    # Composer (medium, italic-style)
    cv2.putText(image, "Ludwig van Beethoven", (50, 150), 
                cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, 1.5, (0, 0, 0), 2, cv2.LINE_AA)
    
    # Additional info (smaller)
    cv2.putText(image, "Op. 67, Movement 1: Allegro con brio", (50, 220), 
                cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2, cv2.LINE_AA)
    
    # Publisher info (small)
    cv2.putText(image, "Published by: Classic Music Publishing", (50, 280), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1, cv2.LINE_AA)
    
    # Date (small)
    cv2.putText(image, "Edition: 1808", (50, 320), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1, cv2.LINE_AA)
    
    return image

def test_ocr_engine(engine_name, image):
    """
    Test a specific OCR engine and return results.
    """
    print(f"\n{'='*60}")
    print(f"Testing {engine_name.upper()}")
    print(f"{'='*60}")
    
    try:
        # Initialize extractor
        start_time = time.time()
        extractor = TextExtractor(ocr_engine=engine_name)
        init_time = time.time() - start_time
        
        print(f"✓ Initialization successful ({init_time:.2f}s)")
        
        # Extract text
        start_time = time.time()
        text = extractor.extract_text(image)
        extract_time = time.time() - start_time
        
        print(f"✓ Text extraction successful ({extract_time:.2f}s)")
        print(f"\nExtracted Text:")
        print("-" * 60)
        print(text)
        print("-" * 60)
        
        return {
            "success": True,
            "text": text,
            "init_time": init_time,
            "extract_time": extract_time,
            "error": None
        }
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return {
            "success": False,
            "text": "",
            "init_time": 0,
            "extract_time": 0,
            "error": str(e)
        }

def print_comparison(results):
    """
    Print a comparison table of results.
    """
    print(f"\n{'='*80}")
    print("COMPARISON SUMMARY")
    print(f"{'='*80}")
    
    print(f"\n{'Engine':<20} {'Status':<15} {'Init Time':<12} {'Extract Time':<15}")
    print("-" * 80)
    
    for engine, result in results.items():
        status = "✓ Success" if result["success"] else "✗ Failed"
        init_time = f"{result['init_time']:.2f}s" if result["success"] else "N/A"
        extract_time = f"{result['extract_time']:.2f}s" if result["success"] else "N/A"
        
        print(f"{engine:<20} {status:<15} {init_time:<12} {extract_time:<15}")
    
    print("\nText Comparison:")
    print("-" * 80)
    
    expected_text = [
        "Symphony No. 5 in C minor",
        "Ludwig van Beethoven",
        "Op. 67, Movement 1: Allegro con brio",
        "Published by: Classic Music Publishing",
        "Edition: 1808"
    ]
    
    for i, line in enumerate(expected_text, 1):
        print(f"\nExpected Line {i}: {line}")
        
        for engine, result in results.items():
            if result["success"]:
                # Check if line appears in extracted text
                found = line.lower() in result["text"].lower()
                status = "✓" if found else "✗"
                print(f"  {engine:<15} {status}")
            else:
                print(f"  {engine:<15} ✗ (Engine failed)")

def main():
    """
    Main function to run OCR comparison tests.
    """
    print("OCR Engine Comparison Test")
    print("=" * 80)
    print("\nThis script compares the accuracy and speed of different OCR engines.")
    print("Engines tested: Tesseract, EasyOCR, Azure AI Vision")
    print("\nNote: Make sure all engines are properly installed and configured.")
    print("      Azure requires AZURE_VISION_ENDPOINT and AZURE_VISION_KEY.")
    
    # Create test image
    print("\nCreating test image with sheet music text...")
    test_image = create_test_image_with_text()
    
    # Save test image for reference
    cv2.imwrite("test_ocr_comparison.png", test_image)
    print("✓ Test image saved as 'test_ocr_comparison.png'")
    
    # Test each engine
    engines = ["tesseract", "easyocr", "azure"]
    results = {}
    
    for engine in engines:
        results[engine] = test_ocr_engine(engine, test_image)
    
    # Print comparison
    print_comparison(results)
    
    # Recommendations
    print(f"\n{'='*80}")
    print("RECOMMENDATIONS")
    print(f"{'='*80}")
    
    successful_engines = [e for e, r in results.items() if r["success"]]
    
    if not successful_engines:
        print("\n⚠ No OCR engines were successful!")
        print("Please check your installations:")
        print("  - Tesseract: Install from https://github.com/UB-Mannheim/tesseract/wiki")
        print("  - EasyOCR: pip install easyocr")
        print("  - Azure: pip install azure-ai-vision + set environment variables")
    else:
        # Find fastest engine
        fastest = min(
            [(e, r["extract_time"]) for e, r in results.items() if r["success"]],
            key=lambda x: x[1]
        )
        
        print(f"\n✓ {len(successful_engines)} engine(s) working successfully")
        print(f"\nFastest Engine: {fastest[0].upper()} ({fastest[1]:.2f}s)")
        
        print("\nSpeed Ranking:")
        speed_ranking = sorted(
            [(e, r["extract_time"]) for e, r in results.items() if r["success"]],
            key=lambda x: x[1]
        )
        for i, (engine, time_taken) in enumerate(speed_ranking, 1):
            print(f"  {i}. {engine.upper():<15} {time_taken:.2f}s")
        
        print("\nAccuracy Recommendations:")
        print("  - Tesseract:  Good for simple, clean text")
        print("  - EasyOCR:    Better for decorative fonts (recommended for sheet music)")
        print("  - Azure:      Best overall accuracy, requires internet")
    
    print("\nFor detailed installation instructions, see: docs/ocr_installation.md")
    print("For OCR engine documentation, see: docs/ocr_engines.md")
    print(f"\n{'='*80}\n")

if __name__ == "__main__":
    main()
