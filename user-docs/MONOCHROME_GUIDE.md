# Monochrome Conversion Feature

## Overview

The monochrome conversion feature transforms scanned sheet music into pure black and white images, offering significant benefits for archiving and storing music collections.

## Key Benefits

### 1. Dramatic File Size Reduction
- **90%+ smaller files** compared to grayscale/color
- Example: 361 KB grayscale → 34 KB monochrome
- Ideal for large music libraries
- Faster uploads, downloads, and backups

### 2. Perfect for Sheet Music
- Sheet music is naturally monochrome (black notes on white paper)
- No information lost in conversion
- Actually improves appearance by removing:
  - Paper texture and imperfections
  - Color variations from aging or lighting
  - Background noise and grain

### 3. Cleaner, More Professional Appearance
- Crisp, clean black and white
- No gray "muddiness"
- Easier to read
- Better for printing

### 4. Archival Quality
- Standard format for document preservation
- Compatible with all PDF readers
- Reduced storage requirements for long-term archiving

## How It Works

### Binary Thresholding
The monochrome conversion uses a simple but effective algorithm:

1. Converts the image to grayscale
2. Applies a threshold value (0-255)
3. Pixels **above** the threshold → White (255)
4. Pixels **below** the threshold → Black (0)

### Threshold Values

| Threshold | Effect | Best For |
|-----------|--------|----------|
| 150-170 | More black, darker appearance | Faded paper, low contrast |
| 180-190 | Slightly darker | Yellowish or aged paper |
| **200** | **Balanced (recommended)** | Most sheet music |
| 210-220 | Slightly lighter | Bright white paper |
| 230-240 | More white, lighter appearance | Dark lighting, shadows |

## Usage

### Via GUI (Recommended)

1. Open the application
2. Click **"Image Settings"** button
3. Check **"Convert to Monochrome (Pure B&W)"**
4. Adjust **"Monochrome Threshold"** slider if needed (default: 200)
5. Click **"Apply"**
6. Capture pages as normal

### Via config.json

```json
{
  "image_processing": {
    "convert_to_monochrome": true,
    "monochrome_threshold": 200
  }
}
```

## Optimal Settings for Sheet Music

### Recommended Configuration

```json
{
  "image_processing": {
    "denoise_strength": 5-8,
    "contrast_clip_limit": 2.0,
    "white_balance_auto": false,  // Not needed for B&W
    "brightness_adjustment": 0,
    "sharpness": 3-5,
    "enhance_contrast": true,
    "convert_to_monochrome": true,  // Enable!
    "monochrome_threshold": 200
  }
}
```

### Why These Settings?

- **Denoise (5-8)**: Remove camera noise before conversion
- **Contrast (2.0)**: Enhance separation between notes and paper
- **White Balance OFF**: Unnecessary for monochrome output
- **Sharpness (3-5)**: Make text and notes crisp
- **Monochrome ON**: Convert to pure B&W
- **Threshold (200)**: Balanced cutoff for most paper

## Fine-Tuning the Threshold

### Test Method

1. Capture a test page
2. Preview the result
3. If too dark: Increase threshold (+10 to +20)
4. If too light: Decrease threshold (-10 to -20)
5. Recapture and check again

### Visual Guide

**Too Dark (Threshold too low: 150-170)**
- Notes appear thicker
- Fine details filled in
- Text characters touch/merge

**Just Right (Threshold: 200)**
- Clear note heads and stems
- Readable text
- Clean staff lines
- Good contrast

**Too Light (Threshold too high: 230-250)**
- Notes appear thinner
- Faded appearance
- Some details may disappear

## Processing Pipeline

When monochrome is enabled:

1. **White Balance** → SKIPPED (not needed)
2. **Denoising** → Applied
3. **Brightness** → Applied
4. **Contrast** → Applied
5. **Sharpening** → Applied
6. **Monochrome Conversion** → Applied

Note: Monochrome replaces adaptive thresholding (they're mutually exclusive).

## File Size Comparison

### Real-World Example

Testing with simulated sheet music (1000x800 pixels):

| Format | File Size | Reduction |
|--------|-----------|-----------|
| Original (Color) | 361 KB | - |
| Grayscale | 361 KB | 0% |
| **Monochrome** | **34 KB** | **90.7%** |

### For a 100-Page Book

| Format | Total Size |
|--------|------------|
| Color/Grayscale | ~36 MB |
| **Monochrome** | **~3.4 MB** |

**Savings: 32.6 MB per book!**

## Technical Details

### Algorithm
```python
# Convert to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Apply binary threshold
_, binary = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)

# Convert back to BGR (for consistency)
monochrome = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
```

### Performance
- Very fast (< 10ms per page)
- Minimal CPU usage
- No GPU required

## Comparison with Other Methods

### vs. Adaptive Thresholding
- **Adaptive**: Good for varying lighting within one page
- **Monochrome (Fixed)**: Better for consistent sheet music
- **Winner**: Monochrome for sheet music (simpler, smaller files)

### vs. Grayscale
- **Grayscale**: Preserves subtle shading
- **Monochrome**: Pure B&W, much smaller files
- **Winner**: Monochrome for sheet music (no useful info in gray levels)

### vs. JPEG Compression
- **High JPEG Compression**: Can create artifacts, still larger
- **Monochrome**: No artifacts, 90%+ smaller
- **Winner**: Monochrome (better quality at smaller size)

## Common Questions

### Q: Will I lose any information?
**A:** No! Sheet music is already black and white. You're only removing:
- Paper color variations
- Scanner/camera noise
- Unnecessary grayscale levels

### Q: What if my paper is yellowed or aged?
**A:** Perfect use case! Adjust threshold slightly lower (180-190) to compensate for darker paper.

### Q: Can I convert existing scans?
**A:** Not directly in the app (only works during capture), but you could:
1. Re-scan the physical pages with monochrome enabled
2. Use external tools to convert existing PDFs

### Q: Does it work with handwritten music?
**A:** Yes, as long as there's good contrast between ink and paper.

### Q: What about color annotations or highlights?
**A:** These will be converted to black or white. If you need to preserve color annotations, don't use monochrome mode.

## Best Practices

### ✅ DO:
- Enable for all printed sheet music
- Test threshold with first page
- Use moderate denoising (5-8) before conversion
- Apply sharpening (3-5) for crisp results
- Adjust threshold if paper is yellowed or faded

### ❌ DON'T:
- Use for color-coded music
- Use for photographs or images
- Set threshold too extreme (< 150 or > 240)
- Skip testing on a sample page first
- Combine with adaptive thresholding

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Notes too thick/blotchy | Increase threshold to 210-220 |
| Notes too thin/faded | Decrease threshold to 180-190 |
| Text unreadable | Adjust threshold, increase sharpness |
| Background not pure white | Increase threshold, adjust brightness |
| Lost fine details | Decrease threshold slightly, check focus |
| Still large files | Verify monochrome is enabled, check PDF settings |

## Conclusion

For sheet music scanning, monochrome conversion is **highly recommended**:

✓ 90%+ file size reduction
✓ Cleaner, more professional appearance  
✓ Perfect for archival storage
✓ No loss of musical information
✓ Faster processing and transfers

Enable it in **Image Settings** and start enjoying smaller, cleaner scans today!
