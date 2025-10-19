# Quick Start Guide: Image Processing Settings

## How to Access

1. Launch the application: `python sheet_music_scanner.py`
2. Click the **"Image Settings"** button (located next to "Clear All")
3. Adjust the sliders to your preference
4. Click **"Apply"** to save your settings
5. New captures will use these enhanced settings

## Settings Dialog Controls

### Denoise Strength (0-20)
- **Slider**: Drag to adjust noise reduction
- **Default**: 5
- **When to adjust**: 
  - Increase if images look grainy or noisy
  - Decrease if images look too smooth or blurry

### Enable Contrast Enhancement
- **Checkbox**: Toggle on/off
- **Default**: On
- **When to disable**: If images look over-processed or have halos

### Contrast Clip Limit (1.0-4.0)
- **Slider**: Controls contrast strength
- **Default**: 2.0
- **When to adjust**:
  - Increase for low-contrast, faded sheet music
  - Decrease if images look too harsh

### Auto White Balance
- **Checkbox**: Toggle on/off
- **Default**: On
- **When to disable**: If you want to preserve the original color temperature

### Brightness Adjustment (-100 to +100)
- **Slider**: Adjust overall brightness
- **Default**: 0
- **When to adjust**:
  - Positive values (+10 to +50) for dark scans
  - Negative values (-10 to -30) for overexposed scans

### Sharpness (0-10)
- **Slider**: Controls edge enhancement
- **Default**: 0
- **When to adjust**:
  - Increase (3-5) for slightly blurry scans
  - Increase (5-8) to make text more crisp
  - Decrease if you see artifacts around edges

## Reset to Defaults

Click the **"Reset Defaults"** button to restore all settings to their original values:
- Denoise Strength: 5
- Contrast Clip Limit: 2.0
- White Balance: On
- Brightness: 0
- Sharpness: 0
- Enhance Contrast: On

## Tips for Best Results

### Start Conservative
Begin with default settings and make small adjustments. It's easier to increase settings gradually than to fix over-processed images.

### Test Before Bulk Scanning
1. Adjust settings
2. Capture 1-2 test pages
3. Preview the results
4. Fine-tune if needed
5. Then scan your entire collection

### Common Scenarios

**Scenario 1: Good lighting, modern camera**
- Keep all defaults
- Maybe add slight sharpness (2-3) for crispness

**Scenario 2: Dim lighting**
- Brightness: +20
- Denoise: 7-10
- Contrast: 2.5
- Sharpness: 3-4

**Scenario 3: Yellow lighting (incandescent bulbs)**
- White Balance: On (essential)
- Contrast: 2.0
- Denoise: 5
- Sharpness: 2

**Scenario 4: Old, faded sheet music**
- Contrast: 3.0-3.5
- Brightness: +10 to +20
- Sharpness: 5-7
- White Balance: On

**Scenario 5: Noisy webcam**
- Denoise: 10-15
- Contrast: 2.5
- Sharpness: 4-5
- White Balance: On

## Understanding the Preview

After adjusting settings:
1. The changes apply to **newly captured pages**
2. Previously captured pages are **not** retroactively processed
3. To re-scan with new settings: delete old pages and capture again

## Keyboard Shortcuts

While the settings dialog is open:
- **Enter**: Apply settings
- **Escape**: Cancel and close

## Saving Your Settings

When you click **"Apply"**, your settings are saved to `config.json` and will be used automatically the next time you run the application.

## Troubleshooting

**Problem**: Scans look too smooth/plastic
- **Solution**: Reduce denoise strength (try 3-5)

**Problem**: Text looks fuzzy
- **Solution**: Increase sharpness (try 4-6)

**Problem**: Images too dark
- **Solution**: Increase brightness (+20 to +40)

**Problem**: Colors look off (yellow/blue tint)
- **Solution**: Enable white balance

**Problem**: Low contrast, hard to read
- **Solution**: Increase contrast clip limit (try 2.5-3.0)

**Problem**: Halos around dark areas
- **Solution**: Decrease contrast clip limit or sharpness

## Advanced: Manual Configuration

For advanced users, you can edit `config.json` directly:

```json
{
  "image_processing": {
    "denoise_strength": 5,
    "contrast_clip_limit": 2.0,
    "white_balance_auto": true,
    "brightness_adjustment": 0,
    "sharpness": 0
  }
}
```

Save the file and restart the application for changes to take effect.
