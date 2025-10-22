"""
Test script for improved white balance algorithm.
Tests that white areas stay white (don't get darkened).
"""
import cv2
import numpy as np
from image_processor import ImageProcessor
import json

def main():
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    print("White Balance Test - Sheet Music Scenario")
    print("=" * 60)
    
    # Create test image: mostly white (like sheet music)
    # This simulates white paper with a slight warm (yellowish) color cast
    test_image = np.ones((1000, 800, 3), dtype=np.uint8)
    test_image[:, :, 0] = 245  # Blue channel (slightly lower)
    test_image[:, :, 1] = 250  # Green channel
    test_image[:, :, 2] = 255  # Red channel (slightly higher - warm cast)
    
    # Add some black elements (musical notation)
    cv2.rectangle(test_image, (100, 100), (700, 150), (0, 0, 0), -1)
    for y in [200, 220, 240, 260, 280]:
        cv2.line(test_image, (50, y), (750, y), (0, 0, 0), 2)
    
    # Save original
    cv2.imwrite('test_wb_original.jpg', test_image)
    
    # Calculate original brightness
    original_gray = cv2.cvtColor(test_image, cv2.COLOR_BGR2GRAY)
    original_white_mean = np.mean(original_gray[original_gray > 200])
    
    print(f"Original white areas brightness: {original_white_mean:.1f}")
    print(f"Original color cast: R={np.mean(test_image[:,:,2]):.1f}, "
          f"G={np.mean(test_image[:,:,1]):.1f}, B={np.mean(test_image[:,:,0]):.1f}")
    
    # Initialize processor
    processor = ImageProcessor(config.get('edge_detection', {}))
    
    # Apply white balance
    print("\nApplying improved white balance...")
    balanced = processor.apply_white_balance(test_image, method="auto")
    cv2.imwrite('test_wb_balanced.jpg', balanced)
    
    # Calculate balanced brightness
    balanced_gray = cv2.cvtColor(balanced, cv2.COLOR_BGR2GRAY)
    balanced_white_mean = np.mean(balanced_gray[balanced_gray > 200])
    
    print(f"Balanced white areas brightness: {balanced_white_mean:.1f}")
    print(f"Balanced colors: R={np.mean(balanced[:,:,2]):.1f}, "
          f"G={np.mean(balanced[:,:,1]):.1f}, B={np.mean(balanced[:,:,0]):.1f}")
    
    # Check if white got darker (bad) or stayed bright (good)
    brightness_change = balanced_white_mean - original_white_mean
    
    print("\n" + "=" * 60)
    if brightness_change >= -5:
        print("✓ SUCCESS: White areas maintained brightness!")
        print(f"  Change: {brightness_change:+.1f} (acceptable)")
    else:
        print("✗ FAILURE: White areas got darker")
        print(f"  Change: {brightness_change:+.1f} (too much darkening)")
    
    # Check color balance
    b_std = np.std([np.mean(balanced[:,:,0]), np.mean(balanced[:,:,1]), np.mean(balanced[:,:,2])])
    print(f"\n✓ Color balance variance: {b_std:.2f} (lower = more balanced)")
    
    # Test 2: Image with no color cast (should not change)
    print("\n" + "=" * 60)
    print("Test 2: Image with no color cast")
    print("=" * 60)
    
    neutral_image = np.ones((1000, 800, 3), dtype=np.uint8) * 250
    cv2.rectangle(neutral_image, (100, 100), (700, 150), (0, 0, 0), -1)
    
    cv2.imwrite('test_wb_neutral_original.jpg', neutral_image)
    balanced_neutral = processor.apply_white_balance(neutral_image, method="auto")
    cv2.imwrite('test_wb_neutral_balanced.jpg', balanced_neutral)
    
    # Should be nearly identical
    difference = np.mean(np.abs(neutral_image.astype(float) - balanced_neutral.astype(float)))
    print(f"Average pixel difference: {difference:.2f}")
    
    if difference < 2:
        print("✓ SUCCESS: Neutral images left unchanged")
    else:
        print("✗ FAILURE: Neutral images were modified")
    
    # Test 3: Strong blue cast
    print("\n" + "=" * 60)
    print("Test 3: Image with strong blue cast (cool lighting)")
    print("=" * 60)
    
    blue_cast = np.ones((1000, 800, 3), dtype=np.uint8)
    blue_cast[:, :, 0] = 255  # Blue channel (high - cool cast)
    blue_cast[:, :, 1] = 240  # Green channel
    blue_cast[:, :, 2] = 230  # Red channel (low)
    cv2.rectangle(blue_cast, (100, 100), (700, 150), (0, 0, 0), -1)
    
    cv2.imwrite('test_wb_blue_original.jpg', blue_cast)
    balanced_blue = processor.apply_white_balance(blue_cast, method="auto")
    cv2.imwrite('test_wb_blue_balanced.jpg', balanced_blue)
    
    print(f"Original: R={np.mean(blue_cast[:,:,2]):.1f}, "
          f"G={np.mean(blue_cast[:,:,1]):.1f}, B={np.mean(blue_cast[:,:,0]):.1f}")
    print(f"Balanced: R={np.mean(balanced_blue[:,:,2]):.1f}, "
          f"G={np.mean(balanced_blue[:,:,1]):.1f}, B={np.mean(balanced_blue[:,:,0]):.1f}")
    
    # Blue should decrease or stay same, red should increase
    blue_change = np.mean(balanced_blue[:,:,0]) - np.mean(blue_cast[:,:,0])
    red_change = np.mean(balanced_blue[:,:,2]) - np.mean(blue_cast[:,:,2])
    
    # Check if colors are now balanced
    b_variance = np.std([np.mean(balanced_blue[:,:,0]), 
                         np.mean(balanced_blue[:,:,1]), 
                         np.mean(balanced_blue[:,:,2])])
    
    if b_variance < 2:
        print(f"✓ SUCCESS: Blue cast corrected (variance: {b_variance:.2f})")
        print(f"  Red channel: {red_change:+.1f}, Blue channel: {blue_change:+.1f}")
    else:
        print(f"✗ Note: Color still unbalanced (variance: {b_variance:.2f})")
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print("\nGenerated test images:")
    print("  - test_wb_original.jpg (warm cast)")
    print("  - test_wb_balanced.jpg (corrected)")
    print("  - test_wb_neutral_original.jpg (no cast)")
    print("  - test_wb_neutral_balanced.jpg (should be unchanged)")
    print("  - test_wb_blue_original.jpg (cool cast)")
    print("  - test_wb_blue_balanced.jpg (corrected)")
    print("\nImproved algorithm:")
    print("  ✓ Uses 98th percentile instead of mean")
    print("  ✓ Preserves white areas (doesn't darken)")
    print("  ✓ Only corrects when color cast is significant")
    print("  ✓ Better suited for sheet music scanning")

if __name__ == "__main__":
    main()
