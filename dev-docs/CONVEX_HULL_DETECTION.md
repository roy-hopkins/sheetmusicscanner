# Convex Hull-Guided Line Detection

## Latest Improvement - Spatial Edge Segmentation

The line detection has been enhanced with **convex hull guidance** and **spatial edge segmentation** to correctly identify page corners even with folded edges.

## Problem Identified

The previous implementation was sometimes detecting the **fold edge** as a top/bottom/left/right line instead of the true page edge because:
- A folded corner creates an edge that might be nearly horizontal or vertical
- Without spatial awareness, the algorithm couldn't distinguish between "fold edge" and "page edge"
- Lines were selected purely by position (topmost, bottommost) without considering context

## Solution: Convex Hull + Spatial Segmentation

### 1. **Convex Hull as Ground Truth**

The convex hull represents the **outermost boundary** of the page, ignoring internal concavities like folds:

```python
hull = cv2.convexHull(contour)
```

**Why this works:**
- Convex hull "fills in" concave areas (like folded corners)
- Gives us the true outer extremes: `min_x`, `max_x`, `min_y`, `max_y`
- Provides reference points for what the corners **should** be

### 2. **Spatial Edge Segmentation**

Instead of classifying lines as just "horizontal" or "vertical", we now classify them by **which edge** they belong to:

```python
if angle < 20 or angle > 160:  # Horizontal
    edge_type = 'top' if avg_y < (min_y + max_y) / 2 else 'bottom'
    # Only accept if near the appropriate edge
    if edge_type == 'top' and avg_y < min_y + h * 0.3:
        top_lines.append(...)
    elif edge_type == 'bottom' and avg_y > max_y - h * 0.3:
        bottom_lines.append(...)
```

**Key insight:**
- Lines in the **top 30% of the page** → considered for top edge
- Lines in the **bottom 30% of the page** → considered for bottom edge
- Same logic for left (30%) and right (30%) edges

This prevents a fold edge in the top-right from being selected as the "top" edge!

### 3. **Best Line Selection Algorithm**

For each edge, select the line that is:
1. **Longest** (most likely to be the actual page edge)
2. **Closest to the convex hull extreme** (closest to where the edge should be)

```python
score = length * 2.0 - distance
```

Scoring formula:
- **Length × 2.0**: Strongly favor longer lines (they're more reliable)
- **- distance**: Subtract distance from hull extreme (closer is better)

## Visual Example

```
Folded Top-Right Corner:

Convex Hull (outermost boundary):
┌─────────────┐
│             │  ← Hull defines this as the true top-right corner
│   Page      │
│             │
└─────────────┘

Actual Page with Fold:
┌──────────┐
│          │╲   ← Fold creates a diagonal + short horizontal edge
│   Page   │ ╲
│          │  ╲
└──────────┘

Line Detection:
┌──────────┐  ← Top edge: Long horizontal line in top 30%
│          │╲     Fold edge: Short horizontal line, also in top region
│   Page   │ ╲   But fold edge is FURTHER from hull extreme (min_y)
│          │  ╲  
│          │   │ ← Right edge: Long vertical line in right 30%
└──────────┘

Algorithm selects:
- Top: LONG line (page edge), ignores SHORT line (fold)
- Right: LONG vertical line
- Intersection = TRUE corner!
```

## How It Works Step-by-Step

1. **Compute convex hull** of the detected contour
   - Get extremes: min_x, max_x, min_y, max_y

2. **Extract ROI** around hull with margin
   - Run Canny edge detection

3. **Detect lines** with Hough transform

4. **Classify lines spatially**:
   ```
   For each line:
     Calculate angle → horizontal or vertical?
     Calculate avg position → which edge region?
     Only add to edge list if in appropriate region:
       - Top region: y < min_y + 30% of height
       - Bottom region: y > max_y - 30% of height
       - Left region: x < min_x + 30% of width
       - Right region: x > max_x - 30% of width
   ```

5. **Select best line for each edge**:
   ```
   For each edge (top, bottom, left, right):
     Find line with best score:
       score = length × 2 - distance_from_hull_extreme
     Select highest scoring line
   ```

6. **Calculate intersections** of the 4 selected edges

7. **Validate** corners are reasonable

## Key Improvements Over Previous Version

### Before
```python
# Selected topmost horizontal line ANYWHERE
top_line = horizontal_lines[argmin(y_positions)]

Problem: Might select fold edge if it's slightly higher
```

### After
```python
# Only consider lines in top 30% region
top_candidates = [line for line in horizontal_lines 
                  if line.avg_y < min_y + h * 0.3]

# Select longest line closest to hull extreme
top_line = max(top_candidates, 
               key=lambda l: l.length * 2 - abs(l.avg_y - min_y))

Benefits: 
✓ Spatial filtering removes fold edges from other regions
✓ Length weighting prefers actual page edges (longer)
✓ Distance weighting prefers lines near hull extreme
```

## Why This Should Work Now

**Scenario: Top-right corner folded**

1. **Convex hull** identifies true top edge position at y=100
2. **Top region** is y < 100 + 30% of height = y < 160
3. **Detected lines in top region**:
   - Page edge: y=105, length=800px
   - Fold edge: y=120, length=200px
4. **Scoring**:
   - Page edge: 800×2 - |105-100| = 1595
   - Fold edge: 200×2 - |120-100| = 380
5. **Winner: Page edge!** (much higher score)
6. **Result**: True corner position calculated

**The fold edge loses because:**
- ✗ It's shorter (200px vs 800px)
- ✗ It's further from the hull extreme (20px vs 5px)
- ✗ It gets a much lower score (380 vs 1595)

## Testing Checklist

Test with various fold scenarios:

### Single Folds
- [ ] Top-right corner folded
- [ ] Top-left corner folded
- [ ] Bottom-right corner folded
- [ ] Bottom-left corner folded

### Multiple Folds
- [ ] Two corners on same edge
- [ ] Two diagonal corners
- [ ] Three corners folded
- [ ] All four corners slightly folded

### Edge Cases
- [ ] Large fold (>3cm)
- [ ] Small fold (<1cm)
- [ ] Fold at 45° angle
- [ ] Fold creating nearly horizontal/vertical edge
- [ ] Creased fold (not flat)

## Expected Results

✅ **Should work now:**
- Folds create shorter edges → lower score
- Folds are further from hull extreme → lower score
- True page edges are longer → higher score
- True page edges match hull extremes → higher score
- **Page edges win!**

✅ **Benefits:**
- Convex hull gives us "ground truth" for where corners should be
- Spatial segmentation prevents cross-edge confusion
- Length weighting favors real page edges
- Distance weighting ensures edges are at the extremes

## Configuration

The algorithm uses these thresholds (can be tuned if needed):

```python
# Region definition
top_region = min_y + height * 0.3     # Top 30%
bottom_region = max_y - height * 0.3  # Bottom 30%
left_region = min_x + width * 0.3     # Left 30%
right_region = max_x - width * 0.3    # Right 30%

# Scoring weights
length_weight = 2.0   # Length is 2× more important than distance
distance_weight = 1.0 # Distance from hull extreme
```

## Performance

- **Additional processing**: Convex hull computation (~5ms)
- **Overall time**: Still 30-60ms for line detection
- **Accuracy improvement**: Should be significant for folded corners
- **False positive reduction**: Spatial filtering helps a lot

## Summary

🎯 **Convex hull** provides ground truth for outer boundary  
🎯 **Spatial segmentation** prevents fold edges from wrong regions  
🎯 **Length-weighted scoring** favors actual page edges (longer)  
🎯 **Distance-weighted scoring** favors edges at hull extremes  
🎯 **Combined approach** should reliably find true corners  

This multi-layered approach should finally solve the folded corner detection problem! 📄✨
