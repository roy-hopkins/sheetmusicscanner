# File Conflict Handling

## Overview

The application now intelligently handles situations where a PDF file already exists when saving, giving you three clear options instead of silently overwriting existing files.

## The Problem

Previously, if you tried to save a PDF with the same name as an existing file, it would simply overwrite the original file without warning. This could lead to:
- ❌ Accidentally overwriting the wrong part
- ❌ Losing data when scanning similar parts
- ❌ Confusion when multiple versions exist

## The Solution

When a file already exists, a dialog appears with three options:

```
┌─────────────────────────────────────────────┐
│         File Already Exists                 │
├─────────────────────────────────────────────┤
│  File already exists:                       │
│  In the Mood - 1st Alto Saxophone.pdf      │
│                                             │
│  What would you like to do?                 │
│                                             │
│  [Replace Existing File]  [Make Unique]  [Cancel] │
└─────────────────────────────────────────────┘
```

### Option 1: Replace Existing File
- **Overwrites** the existing file with the new one
- Use when you're intentionally re-scanning the same part
- **Caution:** This will permanently delete the old file

### Option 2: Make Unique (add number)
- **Creates a new file** with a number at the end
- Original file remains untouched
- Numbers increment automatically: `(1)`, `(2)`, `(3)`, etc.
- Use when scanning multiple versions or similar parts

### Option 3: Cancel
- **Stops the save operation**
- Pages remain in memory (not cleared)
- Status bar shows: "Save cancelled"
- Use when you realize you made a mistake in metadata

## Examples

### Example 1: Accidentally Same Instrument

**Scenario:** You scan "1st Alto Sax" but forgot to update the instrument field, so it still says "2nd Alto Sax" from the previous scan.

**What happens:**
```
File already exists:
In the Mood - 2nd Alto Saxophone.pdf

What would you like to do?
```

**Your options:**
1. **Cancel** → Fix the instrument field → Save again ✅ (Best choice)
2. **Make Unique** → Creates "In the Mood - 2nd Alto Saxophone (1).pdf"
3. **Replace** → Overwrites the actual 2nd Alto Sax part ❌ (Wrong!)

### Example 2: Re-scanning Same Part (Better Quality)

**Scenario:** You scan 1st Trumpet, but it came out blurry. You re-scan it with better settings.

**What happens:**
```
File already exists:
Skyliner - 1st Bb Trumpet.pdf

What would you like to do?
```

**Your options:**
1. **Replace Existing File** → Overwrites with new, better quality scan ✅ (Best choice)
2. **Make Unique** → Keeps both versions (old and new)
3. **Cancel** → Abandons the new scan

### Example 3: Multiple Versions/Arrangements

**Scenario:** You have two different arrangements of the same song for the same instrument.

**What happens:**
```
File already exists:
Blue Rondo - Alto Saxophone.pdf

What would you like to do?
```

**Your options:**
1. **Make Unique** → Creates "Blue Rondo - Alto Saxophone (1).pdf" ✅ (Best choice)
2. Then you can manually rename to: "Blue Rondo (Original) - Alto Saxophone.pdf" and "Blue Rondo (Modern Arr) - Alto Saxophone.pdf"

## Unique Filename Generation

When you choose **"Make Unique"**, the app automatically finds the next available number:

### Starting File
```
In the Mood - Alto Saxophone.pdf  (exists)
```

### After "Make Unique" (1st time)
```
In the Mood - Alto Saxophone.pdf     (original)
In the Mood - Alto Saxophone (1).pdf (new)
```

### After "Make Unique" (2nd time)
```
In the Mood - Alto Saxophone.pdf     (original)
In the Mood - Alto Saxophone (1).pdf (first duplicate)
In the Mood - Alto Saxophone (2).pdf (new)
```

### After "Make Unique" (3rd time)
```
In the Mood - Alto Saxophone.pdf     (original)
In the Mood - Alto Saxophone (1).pdf (first duplicate)
In the Mood - Alto Saxophone (2).pdf (second duplicate)
In the Mood - Alto Saxophone (3).pdf (new)
```

The app **automatically skips** numbers that already exist!

## Dialog Behavior

### Modal Dialog
- Blocks other interactions until you make a choice
- Centered on screen
- Can't be resized
- No "X" button (must choose an option)

### Button Details
- **Replace Existing File**: Overwrites the original
- **Make Unique (add number)**: Appends `(1)`, `(2)`, etc.
- **Cancel**: Aborts save operation

### Status Bar Updates
After choosing:
- **Replace/Make Unique**: `"PDF saved: [path]"` or `"PDF saved and cleared: [path]"`
- **Cancel**: `"Save cancelled"`

## Works with Both Save Methods

### Regular "Save PDF"
1. Shows file exists dialog if needed
2. If cancelled → Pages remain, status shows "Save cancelled"
3. If replace/unique → Saves, shows success dialog

### "Save and Clear" (Ctrl+S)
1. Shows file exists dialog if needed
2. If cancelled → Pages remain, status shows "Save cancelled"
3. If replace/unique → Saves, clears pages, ready for next scan

## Common Scenarios

### Scenario 1: Scanning Ensemble in Order
```
1st Alto Sax → Save → No conflict ✅
2nd Alto Sax → Save → No conflict ✅
1st Alto Sax (oops, wrong metadata) → Save → CONFLICT!
   → Cancel → Fix metadata → Save again ✅
```

### Scenario 2: Testing Different Settings
```
Scan with high contrast → Save → No conflict ✅
Scan with low contrast → Save → CONFLICT!
   → Make Unique → Compare later ✅
```

### Scenario 3: Updated Edition
```
Original edition (1990) → Already saved
New edition (2023) → Scan → CONFLICT!
   → Make Unique → Rename both later to include years ✅
```

## Tips

### 🎯 Best Practices

**Use Cancel when:**
- Metadata is wrong (title, instrument, etc.)
- You scanned the wrong piece
- You want to adjust image settings first

**Use Replace when:**
- Intentionally re-scanning same part
- Improving quality/clarity
- Fixing a previous scan error
- You're sure the metadata is identical

**Use Make Unique when:**
- Multiple arrangements of same piece
- Different editions
- Archiving multiple versions
- Testing different scan settings
- Not sure if you want to keep both

### 🚨 Warnings

**Before clicking "Replace":**
- ⚠️ Double-check the filename to confirm it's the right file
- ⚠️ The original file will be permanently deleted
- ⚠️ Make sure metadata matches exactly

**If unsure:**
- Choose **"Make Unique"** first
- Compare the files later
- Delete the unwanted one manually

## File Organization Tips

### After Using "Make Unique"

If you create numbered duplicates, you can rename them to be more descriptive:

**Before:**
```
Blue Rondo - Alto Saxophone.pdf
Blue Rondo - Alto Saxophone (1).pdf
```

**After manual rename:**
```
Blue Rondo (Brubeck Original) - Alto Saxophone.pdf
Blue Rondo (Modern Arrangement) - Alto Saxophone.pdf
```

### Using Windows Explorer
1. Navigate to the folder: `BaseFolder/[Title]/`
2. Right-click → Rename
3. Add descriptive text: `(Original)`, `(2023 Edition)`, `(High Key)`, etc.

## Technical Details

### _handle_existing_file() Method
```python
def _handle_existing_file(self, filepath):
    """Handle case where file already exists.
    
    Returns:
        str: The final path to use (may be modified), or None if cancelled
    """
    if not os.path.exists(filepath):
        return filepath  # No conflict, use as-is
    
    # Show dialog, get user choice
    # Return modified path, original path, or None
```

### Unique Filename Algorithm
```python
counter = 1
while True:
    new_path = f"{filename_no_ext} ({counter}){ext}"
    if not os.path.exists(new_path):
        return new_path
    counter += 1
```

Automatically finds the next available number!

## Keyboard Navigation

While the dialog is open:
- **Tab**: Move between buttons
- **Enter**: Click the focused button
- **Escape**: Currently does nothing (must click Cancel)

## Comparison with Other Apps

### Traditional Apps
- Often silently overwrite (dangerous!)
- Or show generic "File exists" error
- No automatic numbering

### This App
- ✅ Clear dialog with explanation
- ✅ Three distinct options
- ✅ Automatic unique numbering
- ✅ Safe default (Cancel doesn't lose work)
- ✅ Works seamlessly with "Save and Clear" workflow

## Example Workflow: Big Band Chart

Scanning 17 parts of "In the Mood":

```
1. Scan 1st Alto Sax → Ctrl+S → Saved! ✅
2. Scan 2nd Alto Sax → Ctrl+S → Saved! ✅
3. Scan 1st Tenor Sax → Ctrl+S → Saved! ✅
4. Scan 2nd Tenor Sax → Ctrl+S → Saved! ✅
5. Scan Bari Sax → Ctrl+S → Saved! ✅
6. Scan 1st Trumpet → Ctrl+S → Saved! ✅
7. Scan 2nd Trumpet → Ctrl+S → Saved! ✅
8. Scan 3rd Trumpet → Ctrl+S → Saved! ✅
9. Scan 4th Trumpet → Ctrl+S → Saved! ✅
10. Scan 1st Trombone → Ctrl+S → Saved! ✅
11. Scan 2nd Trombone → Ctrl+S → Saved! ✅
12. Scan 3rd Trombone → Ctrl+S → Saved! ✅
13. Scan Bass Trombone → Ctrl+S → Saved! ✅
14. Scan Piano → Ctrl+S → Saved! ✅
15. Scan Bass → Ctrl+S → Saved! ✅
16. Scan Guitar → Ctrl+S → Saved! ✅
17. Scan Drums → Ctrl+S → Saved! ✅

All 17 parts saved with no conflicts! 🎉
```

### What if you make a mistake?

```
15. Scan Bass → Ctrl+S → Saved! ✅
16. Scan Guitar → Ctrl+S → Saved! ✅
17. Scan Drums → (forgot to change instrument from "Guitar")
    → Ctrl+S → CONFLICT! "In the Mood - Guitar.pdf exists"
    → Click "Cancel"
    → Fix instrument field to "Drums"
    → Ctrl+S → Saved! ✅
```

## Summary

The file conflict handler provides:
- 🛡️ **Safety**: Never silently overwrites files
- 🎯 **Clarity**: Shows exactly what file exists
- ⚡ **Flexibility**: Three clear options for every situation
- 🤖 **Intelligence**: Automatic unique numbering
- 🔄 **Integration**: Works with both save methods

**No more accidental overwrites!** 🎉
