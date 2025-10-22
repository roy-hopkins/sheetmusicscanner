"""
Test script to compare different contrast enhancement methods.
Demonstrates the visual differences between simple, CLAHE, and histogram methods.
"""

import cv2
import numpy as np
from image_processor import ImageProcessor
import os

def create_test_image():
    """Create a synthetic test image similar to sheet music (white background with dark elements)."""
    img = np.ones((600, 800, 3), dtype=np.uint8) * 240  # Light gray background
    
    # Add some musical notation-like elements
    # Staff lines
    for y in [100, 130, 160, 190, 220]:
        cv2.line(img, (50, y), (750, y), (0, 0, 0), 2)
    
    # Notes
    for x in [100, 200, 300, 400, 500, 600]:
        cv2.circle(img, (x, 130), 12, (0, 0, 0), -1)
        cv2.line(img, (x + 12, 130), (x + 12, 80), (0, 0, 0), 2)
    
    # Text
    cv2.putText(img, "Allegro", (100, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    # Add some noise and variation
    noise = np.random.normal(0, 5, img.shape).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Make one area slightly darker (uneven lighting)
    dark_area = img[350:550, 100:300].copy()
    img[350:550, 100:300] = np.clip(dark_area - 30, 0, 255).astype(np.uint8)
    
    return img

def compare_contrast_methods():
    """Compare all three contrast methods side by side."""
    print("Testing Contrast Enhancement Methods")
    print("=" * 50)
    
    # Create processor
    processor = ImageProcessor()
    
    # Create test image
    test_img = create_test_image()
    
    # Save original
    output_dir = "contrast_comparison"
    os.makedirs(output_dir, exist_ok=True)
    cv2.imwrite(os.path.join(output_dir, "0_original.png"), test_img)
    print("✓ Saved original image")
    
    # Test each method
    methods = ["simple", "clahe", "histogram"]
    clip_limit = 2.0
    
    for method in methods:
        print(f"\nTesting '{method}' method...")
        
        # Apply enhancement
        enhanced = processor.enhance_image(test_img.copy(), clip_limit, contrast_method=method)
        
        # Save result
        output_path = os.path.join(output_dir, f"{methods.index(method) + 1}_{method}.png")
        cv2.imwrite(output_path, enhanced)
        
        # Calculate statistics
        original_mean = np.mean(test_img)
        enhanced_mean = np.mean(enhanced)
        original_std = np.std(test_img)
        enhanced_std = np.std(enhanced)
        
        print(f"  Original - Mean: {original_mean:.2f}, Std Dev: {original_std:.2f}")
        print(f"  Enhanced - Mean: {enhanced_mean:.2f}, Std Dev: {enhanced_std:.2f}")
        print(f"  Contrast increase: {((enhanced_std / original_std) - 1) * 100:.1f}%")
        print(f"  ✓ Saved to {output_path}")
    
    # Create side-by-side comparison
    print("\nCreating side-by-side comparison...")
    
    # Process all images
    simple = processor.enhance_image(test_img.copy(), clip_limit, contrast_method="simple")
    clahe = processor.enhance_image(test_img.copy(), clip_limit, contrast_method="clahe")
    histogram = processor.enhance_image(test_img.copy(), clip_limit, contrast_method="histogram")
    
    # Resize for comparison
    height = 400
    width = int(test_img.shape[1] * height / test_img.shape[0])
    
    original_small = cv2.resize(test_img, (width, height))
    simple_small = cv2.resize(simple, (width, height))
    clahe_small = cv2.resize(clahe, (width, height))
    histogram_small = cv2.resize(histogram, (width, height))
    
    # Add labels
    def add_label(img, text):
        labeled = img.copy()
        cv2.rectangle(labeled, (0, 0), (width, 40), (255, 255, 255), -1)
        cv2.putText(labeled, text, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        return labeled
    
    original_labeled = add_label(original_small, "Original")
    simple_labeled = add_label(simple_small, "Simple")
    clahe_labeled = add_label(clahe_small, "CLAHE (64x64)")
    histogram_labeled = add_label(histogram_small, "Histogram")
    
    # Combine in 2x2 grid
    top_row = np.hstack([original_labeled, simple_labeled])
    bottom_row = np.hstack([clahe_labeled, histogram_labeled])
    comparison = np.vstack([top_row, bottom_row])
    
    comparison_path = os.path.join(output_dir, "comparison_grid.png")
    cv2.imwrite(comparison_path, comparison)
    print(f"✓ Saved comparison grid to {comparison_path}")
    
    print("\n" + "=" * 50)
    print("Analysis:")
    print("• Simple: Good for uniform lighting, least aggressive")
    print("• CLAHE: Adaptive, works well with varied lighting")
    print("  (Using 64x64 tiles to avoid blotchiness)")
    print("• Histogram: Most aggressive, strongest global effect")
    print("\nRecommendation for sheet music:")
    print("  Use 'Simple' for clean, evenly-lit scans")
    print("  Use 'CLAHE' only if lighting is very uneven")
    print("=" * 50)

if __name__ == "__main__":
    compare_contrast_methods()
    print("\n✅ Test complete! Check the 'contrast_comparison' folder for results.")
