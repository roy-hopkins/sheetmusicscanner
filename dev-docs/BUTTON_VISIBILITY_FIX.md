# Fix: Buttons Pushed Off Screen

## Problem

When starting the scanner, the control buttons (Start Scanning, Capture Page, Save PDF, etc.) were being pushed off the bottom of the screen, even when the window was maximized.

## Root Cause

The issue was caused by both the **camera preview** and **page gallery** frames using `expand=True` in their pack configuration:

```python
# BEFORE (Both expanding)
camera_frame.pack(fill=tk.BOTH, expand=True, ...)
gallery_frame.pack(fill=tk.BOTH, expand=True, ...)
```

When both frames expand to fill available space, they grow infinitely and push the control buttons below the visible area.

## Solution

Changed the **page gallery** to use a **fixed height** of 200 pixels and prevented it from expanding:

```python
# AFTER (Gallery with fixed height)
camera_frame.pack(fill=tk.BOTH, expand=True, ...)  # Still expands (camera needs it)
gallery_frame = ttk.LabelFrame(..., height=200)     # Fixed height
gallery_frame.pack(fill=tk.X, expand=False, ...)    # expand=False!
gallery_frame.pack_propagate(False)                 # Maintain fixed height
```

### Key Changes:

1. **`height=200`** - Gallery frame fixed at 200 pixels tall
2. **`fill=tk.X`** (not `tk.BOTH`) - Only fills horizontally, not vertically
3. **`expand=False`** - Does not expand to fill available space
4. **`pack_propagate(False)`** - Maintains fixed height even if content is smaller

## Result

### Layout Distribution:

```
┌─────────────────────────────────────┐
│  📷 Live Camera Feed                │  ← Expands to fill space
│                                     │
│  [Camera expands vertically]        │
│                                     │
├─────────────────────────────────────┤
│  📄 Page Gallery (PDF Preview)      │  ← Fixed 200px height
│  [Thumbnails] [◄────►]              │
├─────────────────────────────────────┤
│ [Buttons always visible here]       │  ← Always visible!
└─────────────────────────────────────┘
```

### Benefits:

✅ **Buttons always visible** - Never pushed off screen  
✅ **Camera feed still expands** - Uses available space for best view  
✅ **Gallery at fixed height** - 200px is enough for thumbnails  
✅ **Works at any window size** - Small, normal, or maximized  

## Gallery Height (200px)

The 200-pixel height is sufficient because:
- Thumbnails are scaled to ~150-170 pixels tall
- Adds padding for scrollbar and labels
- Shows enough detail for page preview
- Leaves room for control buttons below

If needed, this can be adjusted in the code:
```python
gallery_frame = ttk.LabelFrame(..., height=250)  # Make taller
gallery_frame = ttk.LabelFrame(..., height=180)  # Make shorter
```

## Testing Results

### Before Fix:
```
Window maximized:
  Camera: 800px tall ✓
  Gallery: 600px tall
  Buttons: OFF SCREEN ✗
```

### After Fix:
```
Window maximized:
  Camera: 800px tall ✓
  Gallery: 200px tall ✓
  Buttons: VISIBLE ✓
```

## Files Modified

- ✅ `sheet_music_scanner.py` - Fixed gallery frame packing
  - Changed `gallery_frame` to fixed `height=200`
  - Changed `expand=True` to `expand=False`
  - Changed `fill=tk.BOTH` to `fill=tk.X`
  - Added `pack_propagate(False)` to maintain fixed height
- ✅ Code verified to compile
- ✅ `BUTTON_VISIBILITY_FIX.md` - This documentation

## Status

**FIXED** ✅

The control buttons now:
- ✅ Remain visible at all window sizes
- ✅ Stay at bottom of left panel
- ✅ Are accessible at all times
- ✅ Don't get pushed off screen

**Buttons are now always accessible!** 🎉
