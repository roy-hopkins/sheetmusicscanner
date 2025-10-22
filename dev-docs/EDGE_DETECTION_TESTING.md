# Edge Detection Improvement - Testing Guide

## What Changed (Latest Update)

The edge detection algorithm now uses **Hough line detection** to handle folded corners. Instead of relying on physical corner points, it finds the **straight edges** of the page and calculates where they intersect.

### Key Improvement: No More Chopped Edges!

**Before**: Folded corners were detected as actual corners, causing the edge to be "chopped off"  
**After**: Detects the straight edge and extrapolates to the true corner position

See [LINE_BASED_DETECTION.md](LINE_BASED_DETECTION.md) for full technical details.

## Previous Improvements

The edge detection algorithm was **completely rewritten** to focus on finding the actual page boundary rather than edges of content on the page.

## Key Improvements

### 1. **Brightness-Based Detection** (Primary)
- Uses Otsu's automatic thresholding to find bright page vs darker background
- Works with white, cream, or browned paper
- Ignores staff lines, notes, and text on the page

### 2. **Morphological Cleanup**
- Closes gaps in frayed edges
- Removes small noise
- Connects nearby regions (handles torn corners)

### 3. **Fitted Rectangles for Irregular Corners**
- If corners are frayed/folded (more than 4 points), fits a minimum area rectangle
- Detects the **edge lines**, not just corner points
- Much more robust to real-world paper condition

### 4. **Aspect Ratio Validation**
- Verifies detected region is actually page-shaped (ratio 1.2:1 to 1.8:1)
- Prevents false detection of random rectangles

### 5. **Adaptive Fallback**
- If brightness method fails, uses improved Canny edge detection
- Canny thresholds are now adaptive (based on image median)
- More robust to varying lighting

## Testing Checklist

### ✅ Basic Tests

Run the scanner and test with:

1. **Normal white paper**
   - Should detect cleanly and reliably

2. **Aged/browned paper**
   - Test with yellowed or cream-colored sheet music
   - Should detect despite color variation

3. **Different backgrounds**
   - Black background (ideal)
   - Dark wood/brown (common)
   - Blue or colored cloth
   - Should work as long as there's contrast

### ✅ Edge Condition Tests

4. **Frayed corners**
   - Use old sheet music with worn edges
   - Should fit rectangle to the overall edge, ignoring frayed bits

5. **Folded corners (dog-eared)** ⭐ NEW IMPROVEMENT
   - Fold a corner over (top-right, bottom-left, etc.)
   - Should detect the **full page** using line detection
   - Corner should be extrapolated, not chopped off
   - Test with single and multiple folded corners

6. **Slightly torn edges**
   - Small tears or missing pieces
   - Should handle gracefully with morphological operations

7. **Missing corner** ⭐ NEW IMPROVEMENT
   - Page with torn-off corner
   - Should extrapolate the corner from visible edges
   - Only needs 2+ edges visible per orientation

### ✅ Lighting Tests

7. **Bright lighting**
   - Overhead lights, well-lit room
   - Should work perfectly

8. **Dim lighting**
   - Reduced light conditions
   - Should fall back to adaptive Canny if needed

9. **Uneven lighting**
   - Light from one side
   - Otsu's method should handle this

### ✅ Content Variation Tests

10. **Dense notation**
    - Page full of notes and symbols
    - Should ignore content and detect page boundary

11. **Sparse content**
    - Nearly blank page with just a few notes
    - Should still detect page reliably

12. **Bold text/titles**
    - Large bold titles or text
    - Should not confuse detector

13. **Border decorations**
    - Ornamental borders on music
    - Should detect outer page edge, not border

### ✅ Orientation Tests

14. **Portrait orientation**
    - Normal A4 portrait page
    - Should detect correctly

15. **Landscape orientation**
    - Rotated page
    - Should detect and auto-rotate to portrait

16. **Slightly skewed**
    - Page not perfectly aligned
    - Should handle rotation and perspective correction

## Expected Behavior

### Good Detection
When the page is detected, you should see:
- **Green outline** around the page boundary
- **Red dots** at the four corners
- **"Page Detected"** message at top of preview
- Outline follows the **page edges**, not content

### No Detection
If no page is detected:
- **"No page detected"** message in red
- No green outline or corner dots
- **Adjust**: Improve contrast or lighting

## What to Watch For

### ✅ Good Signs
- Outline follows **actual page edge**
- Works with **aged/browned paper**
- Handles **frayed corners** smoothly
- Ignores **staff lines and notes**
- Reliable across **different backgrounds**

### ⚠️ Warning Signs
- Outline follows **staff lines** instead of page edge
- Detection **fails with browned paper**
- **Frayed corners** cause detection failure
- Only works with **one specific background color**

## Comparison with Old Version

### Old Version Issues (Should be FIXED now)
- ❌ Sometimes detected staff lines as edges
- ❌ Failed on frayed or folded corners
- ❌ **Chopped off folded corners** - treated fold as actual edge
- ❌ Confused by bold text or titles
- ❌ Required perfect 4 corners
- ❌ Fixed thresholds (not adaptive)

### New Version Improvements (What you should see)
- ✅ Detects page boundary, not content
- ✅ Handles frayed/folded corners with line detection
- ✅ **Extrapolates to true corners** - doesn't rely on visible corners
- ✅ **No more chopped edges** - finds straight edges and intersections
- ✅ Ignores text and notation
- ✅ Fits rectangle to irregular edges
- ✅ Adaptive to lighting/brightness
- ✅ Works with missing corners

## Configuration

The improved detection works **automatically** without configuration changes. However, you can still adjust:

```json
{
  "edge_detection": {
    "min_contour_area": 50000,  // Minimum page size (increase if detecting small objects)
    "epsilon_factor": 0.02       // Polygon approximation (lower = more detail)
  }
}
```

**Note:** `canny_threshold1` and `canny_threshold2` are still in config but only used for the fallback method.

## If Detection Fails

If the new detection doesn't work well:

1. **Check contrast**: Page should be noticeably brighter than background
2. **Try different background**: Black or dark brown works best
3. **Improve lighting**: Good even lighting helps
4. **Adjust camera angle**: Reduce shadows on the page
5. **Check min_contour_area**: Might need adjustment for your camera resolution

## Feedback

When testing, note:
- **What improved** compared to before
- **Any new issues** that appeared
- **Edge cases** that still fail
- **Configuration changes** that helped

## Summary

The new edge detection should be:
- 🎯 **More reliable** - detects actual page boundaries
- 🎯 **More robust** - handles imperfect pages
- 🎯 **More accurate** - works with aged/browned paper
- 🎯 **More adaptive** - adjusts to lighting automatically

**Test it out and enjoy more reliable page detection!** 🎵📄✨
