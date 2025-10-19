# Background Whitening Feature

## Problem
Scanned sheet music often has a **brown or yellow tint** due to:
- Aged paper
- Camera color balance
- Lighting conditions
- Paper quality

This makes the background look dingy instead of clean white, reducing readability and professional appearance.

## Solution
Added a **Background Whitening** feature that:
✅ Removes brown/yellow tint from backgrounds
✅ Makes backgrounds pure white
✅ **Preserves contrast with ink/text** (critical!)
✅ Adjustable intensity (0-100)

## How It Works

### Algorithm
The whitening operates in LAB color space for precise control:

1. **Lightness Channel (L)**: 
   - Applies non-linear curve to push bright pixels toward white
   - Dark pixels (text/notes) remain dark
   - Uses power function: brighter areas = more whitening

2. **Color Channel (b - blue/yellow)**:
   - Neutralizes yellow/brown tint
   - Pushes b-channel toward neutral (128) for bright areas
   - Only affects background, not text

### Key Features
- **Preserves contrast**: Dark elements stay dark
- **Selective**: Only affects bright areas (background)
- **Gradual**: Intensity from 0 (none) to 100 (maximum)
- **Non-destructive**: Can be adjusted per scan

## Usage

### In the Application
1. Open **Image Settings** dialog
2. Find **Background Whitening** slider (0-100)
3. Start with **50** for typical brown-tinted scans
4. Increase to **75-100** for heavily yellowed paper
5. Keep at **0** if background is already white

### Recommended Settings
| Paper Condition | Intensity | Result |
|----------------|-----------|---------|
| Already white | 0 | No change needed |
| Slight tint | 25-40 | Subtle improvement |
| Moderate brown/yellow | 50-60 | Good balance |
| Heavy yellowing | 75-85 | Strong whitening |
| Very aged paper | 90-100 | Maximum whitening |

## Test Results

From `test_whitening.py`:

```
Original (Brown Tinted):
  Blue:  174.4, Green: 193.8, Red: 213.2
  Color variance: 250.38 (high = tinted)

After Whitening (Intensity 50):
  Blue:  191.5, Green: 199.7, Red: 214.3
  Color variance: 88.81 (lower = more neutral)

After Whitening (Intensity 100):
  Blue:  220.3, Green: 217.9, Red: 227.6
  Color variance: 17.04 (very low = nearly pure white)
```

**Color variance decreased by 93%** at maximum intensity!

## Implementation Details

### Backend (`image_processor.py`)
```python
def whiten_background(self, image, intensity=50):
    """
    Whiten background while preserving dark elements.
    Uses LAB color space for selective whitening.
    """
```

Features:
- Power curve for non-linear brightening
- Selective processing (only bright areas)
- Yellow/brown tint removal
- Preserves text contrast

### GUI (`sheet_music_scanner.py`)
- **Slider**: 0-100 intensity
- **Location**: After white balance, before brightness
- **Help text**: "Removes brown/yellow tint from paper"
- **Default**: 0 (disabled)

### Configuration
```json
{
  "image_processing": {
    "whiten_background": 0
  }
}
```

## Processing Order
The whitening is applied in this order:
1. White Balance (color correction)
2. **→ Background Whitening** (removes tint) ← NEW
3. Denoise (noise reduction)
4. Brightness (overall lightness)
5. Contrast (enhance differences)
6. Sharpen (edge enhancement)

This order ensures:
- Color correction happens first
- Whitening works on balanced colors
- Other enhancements build on whitened background

## Comparison with Other Features

| Feature | Purpose | Effect on Background | Effect on Text |
|---------|---------|---------------------|----------------|
| **White Balance** | Color correction | Neutral colors | No change |
| **Background Whitening** | Remove tint | Whiter | Preserved |
| **Brightness** | Overall lightness | Brighter | Also brighter |
| **Contrast** | Enhance differences | Variable | Enhanced |

**Key Difference**: Whitening specifically targets background without affecting text darkness!

## Visual Examples

See `whitening_test/comparison_grid.png` for side-by-side comparisons:
- Original: Brown-tinted background
- Intensity 25: Subtle whitening
- Intensity 50: Balanced whitening
- Intensity 75: Strong whitening
- Intensity 100: Maximum whitening

## When to Use

### ✅ Use Background Whitening When:
- Scanned paper looks brown or yellow
- Background has warm color cast
- Old/aged sheet music
- Poor lighting created tint
- Want professional white background

### ❌ Don't Use When:
- Background is already white
- Using monochrome conversion (it won't apply)
- Want to preserve historical appearance
- Paper color is intentional

## Technical Notes

### Color Space: LAB
- **Why LAB?** Separates lightness from color
- **L-channel**: Controls brightness independently
- **b-channel**: Blue-yellow axis (perfect for removing yellow tint)
- **a-channel**: Left unchanged (red-green balance preserved)

### Non-Linear Curve
```
power = 1.0 - (intensity * 0.5)
lightness_new = lightness_old ^ power
```

- **Power < 1**: Brightens more (pushed toward white)
- **Selective**: Only affects pixels above threshold (128)
- **Gradual**: Smooth transition, no harsh edges

### Performance
- Fast: Operates on 3 channels only
- Efficient: Power operations vectorized
- No artifacts: Smooth transitions

## Known Limitations

1. **Very dark scans**: May need brightness adjustment too
2. **Intentional tint**: Removes all color cast (might lose character)
3. **Mixed media**: Best for uniform paper color
4. **Already white**: No effect (harmless but unnecessary)

## Future Enhancements

Potential improvements:
- Auto-detect optimal intensity based on background color
- Preserve slight paper texture while whitening
- Per-region whitening for uneven tinting
- Preview before/after in settings dialog

## Integration with Workflow

### Typical Workflow for Brown-Tinted Scans
1. Enable **White Balance** (color correction)
2. Set **Background Whitening** to 50-75
3. Adjust **Contrast Method** to "simple" (avoid artifacts)
4. Optional: **Brightness** +5 to +15 if still too dark
5. Optional: **Monochrome** for pure B&W

### Result
- Clean white background
- Sharp black text/notes
- Professional appearance
- Optimal for archiving

## Testing

Run the test script:
```bash
python test_whitening.py
```

Creates:
- `whitening_test/0_original_brown_tinted.png`
- `whitening_test/1-5_whitened_*.png` (various intensities)
- `whitening_test/comparison_grid.png` (side-by-side)

## Summary

The Background Whitening feature solves the common problem of brown/yellow tinted scans by:

✅ **Selectively whitening backgrounds** (not text)
✅ **Removing color casts** (yellow/brown tint)
✅ **Preserving contrast** (text stays black)
✅ **User-adjustable** (0-100 intensity)
✅ **Fast and efficient** (LAB color space)

**Recommended starting point: 50 intensity**

This feature complements the existing white balance and brightness controls to provide complete control over the final appearance of scanned sheet music.
