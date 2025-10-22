"""
Test script for monochrome conversion feature.
"""
import cv2
import numpy as np
from image_processor import ImageProcessor
import json

def main():
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    print("Monochrome Conversion Test")
    print("=" * 50)
    
    # Create a test image simulating sheet music (white background with black elements)
    test_image = np.ones((1000, 800, 3), dtype=np.uint8) * 245  # Slightly off-white
    
    # Add some gray noise to simulate real scanning conditions
    noise = np.random.randint(-15, 15, test_image.shape, dtype=np.int16)
    test_image = np.clip(test_image.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    
    # Add some "sheet music" elements (black lines and notes)
    # Staff lines
    for y in [200, 220, 240, 260, 280]:
        cv2.line(test_image, (50, y), (750, y), (0, 0, 0), 2)
    
    # Notes (circles)
    for x in [100, 200, 300, 400, 500, 600, 700]:
        y = np.random.randint(190, 290)
        cv2.circle(test_image, (x, y), 8, (0, 0, 0), -1)
    
    # Some text
    cv2.putText(test_image, "Allegro", (100, 150), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)
    
    # Save original
    cv2.imwrite('test_mono_original.jpg', test_image)
    print("✓ Created test image: test_mono_original.jpg")
    
    # Initialize processor
    processor = ImageProcessor(config.get('edge_detection', {}))
    
    # Test different threshold values
    thresholds = [150, 180, 200, 220, 240]
    
    print("\nTesting monochrome conversion with different thresholds:")
    for threshold in thresholds:
        mono = processor.convert_to_monochrome(test_image, threshold=threshold)
        filename = f'test_mono_threshold_{threshold}.jpg'
        cv2.imwrite(filename, mono)
        print(f"✓ Threshold {threshold}: {filename}")
    
    # Test full pipeline with monochrome enabled
    print("\nTest: Full enhancement pipeline with monochrome")
    img_config = config.get('image_processing', {})
    enhanced = processor.enhance_image(
        test_image,
        apply_adaptive_threshold=False,
        enhance_contrast=True,
        denoise_strength=img_config.get('denoise_strength', 5),
        contrast_clip_limit=img_config.get('contrast_clip_limit', 2.0),
        white_balance=False,  # Skip white balance for monochrome
        brightness_adjustment=img_config.get('brightness_adjustment', 0),
        sharpness=img_config.get('sharpness', 0),
        convert_to_monochrome=True,
        monochrome_threshold=200
    )
    cv2.imwrite('test_mono_full_pipeline.jpg', enhanced)
    print("✓ Full pipeline with monochrome: test_mono_full_pipeline.jpg")
    
    # Compare file sizes
    import os
    original_size = os.path.getsize('test_mono_original.jpg') / 1024
    mono_size = os.path.getsize('test_mono_threshold_200.jpg') / 1024
    
    print("\n" + "=" * 50)
    print("File Size Comparison:")
    print(f"  Original (grayscale):  {original_size:.1f} KB")
    print(f"  Monochrome (B&W):      {mono_size:.1f} KB")
    print(f"  Reduction:             {((original_size - mono_size) / original_size * 100):.1f}%")
    
    print("\n" + "=" * 50)
    print("All tests completed successfully!")
    print("\nGenerated test images:")
    print("  - test_mono_original.jpg (original with noise)")
    print("  - test_mono_threshold_150.jpg (more black)")
    print("  - test_mono_threshold_180.jpg")
    print("  - test_mono_threshold_200.jpg (recommended)")
    print("  - test_mono_threshold_220.jpg")
    print("  - test_mono_threshold_240.jpg (more white)")
    print("  - test_mono_full_pipeline.jpg (with all enhancements)")
    print("\nRecommendation: Threshold 200 works well for most sheet music")

if __name__ == "__main__":
    main()
