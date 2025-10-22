"""
Test script to verify image processing features.
"""
import cv2
import numpy as np
from image_processor import ImageProcessor
import json

def main():
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    print("Image Processing Test")
    print("=" * 50)
    
    # Create a test image (white sheet with some noise)
    test_image = np.ones((1000, 800, 3), dtype=np.uint8) * 240
    
    # Add some noise
    noise = np.random.randint(-20, 20, test_image.shape, dtype=np.int16)
    test_image = np.clip(test_image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Add some text-like features (black rectangles)
    cv2.rectangle(test_image, (100, 100), (700, 150), (0, 0, 0), -1)
    cv2.rectangle(test_image, (100, 200), (600, 230), (0, 0, 0), -1)
    cv2.rectangle(test_image, (100, 250), (650, 280), (0, 0, 0), -1)
    
    # Save original
    cv2.imwrite('test_original.jpg', test_image)
    print("✓ Created test image: test_original.jpg")
    
    # Initialize processor
    processor = ImageProcessor(config.get('edge_detection', {}))
    
    # Get image processing settings
    img_config = config.get('image_processing', {})
    
    # Test 1: Denoising
    print("\nTest 1: Denoising")
    denoised = processor.apply_denoising(test_image, strength=img_config.get('denoise_strength', 5))
    cv2.imwrite('test_denoised.jpg', denoised)
    print(f"✓ Applied denoising (strength={img_config.get('denoise_strength', 5)})")
    
    # Test 2: White balance
    print("\nTest 2: White Balance")
    # Add color cast to test
    test_image_warm = test_image.copy()
    test_image_warm[:, :, 2] = np.clip(test_image_warm[:, :, 2] * 1.3, 0, 255).astype(np.uint8)  # Increase red
    cv2.imwrite('test_warm.jpg', test_image_warm)
    balanced = processor.apply_white_balance(test_image_warm, method="auto")
    cv2.imwrite('test_balanced.jpg', balanced)
    print("✓ Applied white balance correction")
    
    # Test 3: Brightness adjustment
    print("\nTest 3: Brightness Adjustment")
    brightness_adj = img_config.get('brightness_adjustment', 0)
    brightened = processor.adjust_brightness(test_image, adjustment=brightness_adj)
    cv2.imwrite('test_brightness.jpg', brightened)
    print(f"✓ Applied brightness adjustment ({brightness_adj:+d})")
    
    # Test 4: Sharpening
    print("\nTest 4: Sharpening")
    sharpness = img_config.get('sharpness', 0)
    sharpened = processor.apply_sharpening(test_image, strength=sharpness)
    cv2.imwrite('test_sharpened.jpg', sharpened)
    print(f"✓ Applied sharpening (strength={sharpness})")
    
    # Test 5: Full enhancement pipeline
    print("\nTest 5: Full Enhancement Pipeline")
    enhanced = processor.enhance_image(
        test_image,
        apply_adaptive_threshold=False,
        enhance_contrast=img_config.get('enhance_contrast', True),
        denoise_strength=img_config.get('denoise_strength', 5),
        contrast_clip_limit=img_config.get('contrast_clip_limit', 2.0),
        white_balance=img_config.get('white_balance_auto', True),
        brightness_adjustment=img_config.get('brightness_adjustment', 0),
        sharpness=img_config.get('sharpness', 0)
    )
    cv2.imwrite('test_enhanced.jpg', enhanced)
    print("✓ Applied full enhancement pipeline")
    
    print("\n" + "=" * 50)
    print("All tests completed successfully!")
    print("\nGenerated test images:")
    print("  - test_original.jpg (original with noise)")
    print("  - test_denoised.jpg (denoising applied)")
    print("  - test_warm.jpg (original with warm color cast)")
    print("  - test_balanced.jpg (white balance corrected)")
    print("  - test_brightness.jpg (brightness adjusted)")
    print("  - test_sharpened.jpg (sharpening applied)")
    print("  - test_enhanced.jpg (full pipeline)")

if __name__ == "__main__":
    main()
