# Image Processing Features

## Overview

The Sheet Music Scanner now includes advanced image processing capabilities to improve scan quality under various lighting and camera conditions.

## New Features

### 1. Denoising
- **Purpose**: Reduces image noise and grain from camera sensor
- **Range**: 0-20 (0 = off, 20 = maximum)
- **Algorithm**: OpenCV's fastNlMeansDenoisingColored
- **Use Case**: Noisy images from low-light conditions or lower-quality cameras

### 2. Contrast Enhancement
- **Purpose**: Improves readability by enhancing differences between light and dark areas
- **Range**: 1.0-4.0 (clip limit for CLAHE)
- **Algorithm**: CLAHE (Contrast Limited Adaptive Histogram Equalization)
- **Use Case**: Low-contrast scans, faded sheet music

### 3. White Balance
- **Purpose**: Corrects color temperature to make white paper appear neutral
- **Algorithm**: Gray World assumption - balances RGB channels
- **Use Case**: Yellow/blue color casts from different lighting sources

### 4. Brightness Adjustment
- **Purpose**: Corrects under or over-exposed images
- **Range**: -100 to +100
- **Algorithm**: Adjusts V channel in HSV color space
- **Use Case**: Dim or overly bright lighting conditions

### 5. Sharpening
- **Purpose**: Enhances edges and fine details like text
- **Range**: 0-10 (0 = off, 10 = maximum)
- **Algorithm**: Unsharp mask using convolution kernel
- **Use Case**: Slightly blurry images, enhancing text clarity

### 6. Monochrome Conversion
- **Purpose**: Converts to pure black and white (ideal for sheet music)
- **Range**: 0-255 (threshold value)
- **Algorithm**: Binary thresholding - pixels above threshold become white, below become black
- **Use Case**: Sheet music scanning for maximum clarity and minimal file size
- **Benefits**: 
  - 90%+ file size reduction
  - Cleaner appearance
  - Removes paper texture and color variations
  - Optimal for sheet music which is naturally monochrome

## How to Use

### Via GUI
1. Click the **"Image Settings"** button in the main window
2. Adjust sliders for each parameter
3. Click **"Apply"** to save settings
4. New captures will use these settings

### Via config.json
Edit the `image_processing` section:
```json
{
  "image_processing": {
    "denoise_strength": 5,
    "contrast_clip_limit": 2.0,
    "white_balance_auto": true,
    "brightness_adjustment": 0,
    "sharpness": 0,
    "enhance_contrast": true,
    "convert_to_monochrome": false,
    "monochrome_threshold": 200
  }
}
```

## Processing Pipeline Order

The image enhancement pipeline applies operations in this order:
1. **White Balance** (if enabled and not converting to monochrome)
2. **Denoising** (if strength > 0)
3. **Brightness Adjustment** (if adjustment ≠ 0)
4. **Contrast Enhancement** (if enabled)
5. **Sharpening** (if strength > 0)
6. **Monochrome Conversion** (if enabled, replaces adaptive threshold)
2. **Denoising** (if strength > 0)
3. **Brightness Adjustment** (if adjustment ≠ 0)
4. **Contrast Enhancement** (if enabled)
5. **Sharpening** (if strength > 0)
6. **Adaptive Threshold** (if enabled, converts to B&W)

This order is optimized to:
- Correct color issues first
- Remove noise before enhancing details
- Apply contrast after noise reduction
- Sharpen at the end to enhance final details

## Recommendations by Scenario

### Sheet Music (Recommended for All)
- Denoise: 5-8
- Contrast: 2.0-2.5
- White Balance: Off (not needed for monochrome)
- Brightness: Adjust to taste (0 to +10)
- Sharpness: 3-5
- **Monochrome: On**
- **Threshold: 200** (adjust based on paper darkness)

Benefits: 90%+ smaller files, cleaner appearance, perfect for archival

### Good Lighting, Good Camera
- Denoise: 0-3
- Contrast: 2.0
- White Balance: On
- Brightness: 0
- Sharpness: 0-2
- Monochrome: Optional

### Low Light
- Denoise: 5-10
- Contrast: 2.5-3.0
- White Balance: On (unless using monochrome)
- Brightness: +10 to +30
- Sharpness: 3-5
- Monochrome: Recommended

### Fluorescent Lighting (color cast)
- Denoise: 3-5
- Contrast: 2.0
- White Balance: On (essential)
- Brightness: 0
- Sharpness: 2-3

### Webcam Quality Issues
- Denoise: 8-15
- Contrast: 2.5-3.5
- White Balance: On
- Brightness: adjust as needed
- Sharpness: 4-6

### Old/Faded Sheet Music
- Denoise: 3-5
- Contrast: 3.0-3.5
- White Balance: On
- Brightness: +5 to +15
- Sharpness: 5-8

## Testing Your Settings

1. Start scanning and position a test page
2. Open **Image Settings**
3. Adjust one parameter at a time
4. Click **Apply** and capture a test page
5. Preview the result
6. Adjust as needed

## Performance Considerations

- **Denoising**: Most computationally expensive (especially at high strengths)
- **White Balance**: Very fast
- **Brightness**: Very fast
- **Contrast**: Moderate speed
- **Sharpening**: Fast to moderate

For real-time scanning, keep denoise strength moderate (≤10) to maintain responsiveness.

## Technical Details

### Denoising
- Uses Non-Local Means Denoising
- Considers similar patches throughout image
- Parameters: h (strength), templateWindowSize (7), searchWindowSize (21)

### White Balance
- Calculates mean of each RGB channel
- Scales each channel to match gray average
- Prevents over-correction with clipping

### Brightness
- Converts BGR → HSV
- Adjusts V (value) channel
- Converts back to BGR

### Contrast (CLAHE)
- Operates on L channel of LAB color space
- Tile size: 8x8 pixels
- Prevents over-enhancement with clip limit

### Sharpening
- Uses convolution kernel
- Center weight increases with strength
- Edge weights remain constant
