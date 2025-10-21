# Edge Detection Improvements - Stable Detection with Manual Adjustment

## What's New

### 1. **Stable Edge Detection**
- Edge detection now only runs when the camera image changes significantly (mean pixel difference > 30)
- Once edges are detected, they stay locked in place until:
  - The camera moves significantly
  - The user clicks "Refresh Edges" button
  - The user manually adjusts corners

### 2. **"Refresh Edges" Button**
- New button in the control panel
- Forces edge detection to re-run on the current frame
- Use this when:
  - You've repositioned the page and want to re-detect
  - The current detection is not accurate
  - You want to reset manual adjustments

### 3. **Manual Corner Adjustment**
- **Click and drag any corner** to manually adjust the page boundary
- Corners turn **yellow** when being dragged
- Normal corners are **red**
- Page outline remains **green**
- Perfect for:
  - Fine-tuning when automatic detection is close but not perfect
  - Adjusting for folded corners that weren't detected correctly
  - Manually setting edges when automatic detection fails

### 4. **Visual Feedback**
- Text instructions: "Drag corners to adjust"
- Dragging corner highlighted in yellow
- Smooth, real-time corner movement as you drag
- Preview updates instantly to show your adjustments

## How to Use

1. **Position your page** under the camera
2. **Wait for automatic detection** (green outline appears when page is detected)
3. **Fine-tune if needed**:
   - Click and drag any red corner circle to adjust its position
   - Or click "Refresh Edges" to re-detect from scratch
4. **Press Space** (or click "Capture Page") to scan with current corners

## Technical Details

### Frame Change Detection
```python
def frame_changed_significantly(self, frame):
    # Converts to grayscale and calculates mean absolute difference
    # Threshold: 30.0 mean pixel difference
    # Returns True if frame changed enough to warrant re-detection
```

### Corner Dragging
- Hit detection radius: 15 pixels in preview coordinates
- Corners tracked in original frame coordinates (not preview)
- Scaling handled automatically between preview and full-resolution frame
- Clamped to frame boundaries to prevent invalid positions

### Performance
- Edge detection: Only when needed (camera moves)
- Preview updates: 30 FPS (33ms intervals)
- No performance impact from cached corner display
- Manual adjustments update in real-time

## Benefits

✅ **No more jumpy edges** - Detection stays stable until you want it to update
✅ **User control** - Manual adjustment when automatic detection isn't perfect
✅ **Better accuracy** - Fine-tune corners precisely with mouse
✅ **Faster workflow** - No waiting for detection on every frame
✅ **Clear feedback** - Always know what will be captured

## Configuration

Edge detection threshold can be adjusted in code:
```python
self.edge_detection_threshold = 30.0  # Mean pixel difference
self.corner_radius = 15  # Hit detection radius in pixels
```

Lower threshold = more sensitive (re-detects more often)
Higher threshold = less sensitive (more stable detection)
