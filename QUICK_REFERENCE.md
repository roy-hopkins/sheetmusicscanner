# Image Processing Quick Reference

## Settings at a Glance

| Setting | Range | Default | Purpose | When to Increase | When to Decrease |
|---------|-------|---------|---------|-----------------|------------------|
| **Denoise** | 0-20 | 5 | Remove grain/noise | Noisy/grainy images | Images too smooth |
| **Contrast** | 1.0-4.0 | 2.0 | Enhance readability | Faded/low contrast | Over-processed look |
| **White Balance** | On/Off | On | Correct color cast | Yellow/blue tint | Want original colors |
| **Brightness** | -100 to +100 | 0 | Adjust exposure | Dark images | Overexposed images |
| **Sharpness** | 0-10 | 0 | Enhance details | Blurry images | Visible artifacts |
| **Monochrome** | On/Off | Off | Pure B&W conversion | Sheet music (always!) | Color preservation |
| **Mono Threshold** | 0-255 | 200 | B&W cutoff point | More white/lighter | More black/darker |

## Common Presets

### Sheet Music (RECOMMENDED)
```
Denoise: 5-8
Contrast: 2.0-2.5
White Balance: Off
Brightness: 0 to +10
Sharpness: 3-5
Monochrome: On ★
Threshold: 200
```
**Benefits**: 90%+ smaller files, perfect clarity

### Good Conditions (Default)
```
Denoise: 5
Contrast: 2.0
White Balance: On
Brightness: 0
Sharpness: 0
Monochrome: Off
```

### Dim Lighting
```
Denoise: 8
Contrast: 2.5
White Balance: On
Brightness: +20
Sharpness: 3
```

### Webcam Quality Issues
```
Denoise: 12
Contrast: 2.5
White Balance: On
Brightness: 0
Sharpness: 5
Monochrome: Optional
```

### Old/Faded Paper
```
Denoise: 5
Contrast: 3.0
White Balance: Off
Brightness: +15
Sharpness: 6
Monochrome: On (recommended)
Threshold: 200-220
```

### Fluorescent Lighting
```
Denoise: 5
Contrast: 2.0
White Balance: Off
Brightness: 0
Sharpness: 2
Monochrome: On (recommended)
Threshold: 200
```

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Grainy/noisy | Increase Denoise (8-12) |
| Too smooth | Decrease Denoise (3-5) |
| Blurry text | Increase Sharpness (4-6) OR enable Monochrome |
| Too harsh | Decrease Contrast or Sharpness |
| Yellow/blue tint | Enable White Balance OR use Monochrome |
| Too dark | Increase Brightness (+20 to +40) |
| Too bright | Decrease Brightness (-10 to -30) |
| Low contrast | Increase Contrast (2.5-3.5) OR use Monochrome |
| Halos around edges | Decrease Sharpness or Contrast |
| Large file sizes | Enable Monochrome (90%+ reduction!) |
| Gray/muddy appearance | Enable Monochrome, adjust threshold |

## Keyboard Shortcuts

- **Space**: Capture page
- **Ctrl+S**: Save PDF
- **Esc**: Stop scanning
- **Del**: Delete selected page

## Processing Order

1. White Balance → 2. Denoise → 3. Brightness → 4. Contrast → 5. Sharpen → 6. Monochrome

## Tips

✓ **For sheet music: Always enable Monochrome!** (90%+ smaller files)
✓ Start with defaults, adjust gradually
✓ Test with 1-2 pages before bulk scanning
✓ Lower denoise for faster processing
✓ Keep sharpness moderate (3-5) to avoid artifacts
✓ White balance not needed when using monochrome
✓ Adjust monochrome threshold if pages look too dark/light
✓ Don't over-process - subtle adjustments often best

## Access Settings

Main Window → **"Image Settings"** button → Adjust sliders → **"Apply"**
