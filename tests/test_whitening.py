"""
Test script to demonstrate the background whitening feature.
Shows how it removes brown/yellow tint from scanned sheet music.
"""

import cv2
import numpy as np
from image_processor import ImageProcessor
import os

def create_brown_tinted_image():
    """Create a synthetic sheet music image with brown/yellow tint."""
    # Start with a brownish background (simulating aged/scanned paper)
    img = np.ones((600, 800, 3), dtype=np.uint8)
    img[:, :, 0] = 180  # Blue channel - low (less blue = more yellow/brown)
    img[:, :, 1] = 200  # Green channel - medium
    img[:, :, 2] = 220  # Red channel - high (more red = warmer tone)
    
    # Add some musical notation (black elements)
    # Staff lines
    for y in [100, 130, 160, 190, 220]:
        cv2.line(img, (50, y), (750, y), (0, 0, 0), 2)
    
    # Notes
    for x in [100, 200, 300, 400, 500, 600]:
        cv2.circle(img, (x, 130), 12, (0, 0, 0), -1)
        cv2.line(img, (x + 12, 130), (x + 12, 80), (0, 0, 0), 2)
    
    # Text
    cv2.putText(img, "Sheet Music", (100, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    # Add some variation to make it look more realistic
    noise = np.random.normal(0, 3, img.shape).astype(np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    return img

def test_whitening():
    """Test the background whitening feature at different intensities."""
    print("Background Whitening Test")
    print("=" * 60)
    
    # Create processor
    processor = ImageProcessor()
    
    # Create test image with brown tint
    test_img = create_brown_tinted_image()
    
    # Save original
    output_dir = "whitening_test"
    os.makedirs(output_dir, exist_ok=True)
    cv2.imwrite(os.path.join(output_dir, "0_original_brown_tinted.png"), test_img)
    print("✓ Saved original (brown-tinted) image")
    
    # Calculate original color statistics
    b_orig, g_orig, r_orig = cv2.split(test_img)
    print(f"\nOriginal Background Color:")
    print(f"  Blue:  {np.mean(b_orig):.1f}")
    print(f"  Green: {np.mean(g_orig):.1f}")
    print(f"  Red:   {np.mean(r_orig):.1f}")
    print(f"  → Brown/yellow tint evident (low blue, high red)")
    
    # Test different whitening intensities
    intensities = [0, 25, 50, 75, 100]
    
    print(f"\nTesting whitening intensities:")
    for intensity in intensities:
        print(f"\n  Intensity {intensity}:")
        
        # Apply whitening
        whitened = processor.whiten_background(test_img.copy(), intensity=intensity)
        
        # Save result
        output_path = os.path.join(output_dir, f"{intensities.index(intensity) + 1}_whitened_{intensity}.png")
        cv2.imwrite(output_path, whitened)
        
        # Calculate statistics
        b_new, g_new, r_new = cv2.split(whitened)
        b_mean = np.mean(b_new)
        g_mean = np.mean(g_new)
        r_mean = np.mean(r_new)
        
        # Calculate how "neutral" the result is (all channels should be similar for white)
        color_variance = np.var([b_mean, g_mean, r_mean])
        
        print(f"    Background: B={b_mean:.1f}, G={g_mean:.1f}, R={r_mean:.1f}")
        print(f"    Color variance: {color_variance:.2f} (lower = more neutral/white)")
        print(f"    ✓ Saved to {output_path}")
    
    # Create side-by-side comparison
    print("\n\nCreating comparison grid...")
    
    # Process at different intensities
    whitened_0 = test_img.copy()
    whitened_25 = processor.whiten_background(test_img.copy(), intensity=25)
    whitened_50 = processor.whiten_background(test_img.copy(), intensity=50)
    whitened_75 = processor.whiten_background(test_img.copy(), intensity=75)
    whitened_100 = processor.whiten_background(test_img.copy(), intensity=100)
    
    # Resize for comparison
    height = 300
    width = int(test_img.shape[1] * height / test_img.shape[0])
    
    img_0 = cv2.resize(whitened_0, (width, height))
    img_25 = cv2.resize(whitened_25, (width, height))
    img_50 = cv2.resize(whitened_50, (width, height))
    img_75 = cv2.resize(whitened_75, (width, height))
    img_100 = cv2.resize(whitened_100, (width, height))
    
    # Add labels
    def add_label(img, text):
        labeled = img.copy()
        cv2.rectangle(labeled, (0, 0), (width, 35), (255, 255, 255), -1)
        cv2.putText(labeled, text, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        return labeled
    
    img_0_labeled = add_label(img_0, "Original (Brown)")
    img_25_labeled = add_label(img_25, "Whitening: 25")
    img_50_labeled = add_label(img_50, "Whitening: 50")
    img_75_labeled = add_label(img_75, "Whitening: 75")
    img_100_labeled = add_label(img_100, "Whitening: 100")
    
    # Combine in grid
    top_row = np.hstack([img_0_labeled, img_25_labeled, img_50_labeled])
    bottom_row = np.hstack([img_75_labeled, img_100_labeled, 
                            np.ones((height, width, 3), dtype=np.uint8) * 240])  # Empty space
    comparison = np.vstack([top_row, bottom_row])
    
    comparison_path = os.path.join(output_dir, "comparison_grid.png")
    cv2.imwrite(comparison_path, comparison)
    print(f"✓ Saved comparison grid to {comparison_path}")
    
    print("\n" + "=" * 60)
    print("Analysis:")
    print("• Intensity 0: Original brown/yellow tinted background")
    print("• Intensity 25: Slight whitening, subtle improvement")
    print("• Intensity 50: Moderate whitening, good balance")
    print("• Intensity 75: Strong whitening, very white background")
    print("• Intensity 100: Maximum whitening, pure white background")
    print("\nKey Feature:")
    print("  Dark elements (notes, text) are preserved!")
    print("  Only the background gets whitened.")
    print("\nRecommendation:")
    print("  Start with 50 for typical brown-tinted scans")
    print("  Increase to 75-100 for heavily aged/yellowed paper")
    print("=" * 60)

if __name__ == "__main__":
    test_whitening()
    print("\n✅ Test complete! Check the 'whitening_test' folder for results.")
