# Part Number Extraction Enhancement

## Overview

The LLM metadata extractor has been enhanced to capture **part numbers** (1st, 2nd, 3rd, etc.) along with instrument names, making it easier to organize parts for ensemble music.

## What Changed

### Before
```json
{
  "instrument": "Alto Saxophone"
}
```

### After
```json
{
  "instrument": "1st Alto Saxophone"
}
```

## Supported Part Number Formats

The LLM now recognizes multiple formats for part numbers:

### Numeric Format
- `1st Alto Saxophone`
- `2nd Bb Trumpet`
- `3rd Trombone`
- `4th Horn`

### Written Format
- `First Tenor Sax`
- `Second Clarinet`
- `Third Flute`
- `Fourth Horn`

### Roman Numerals
- `I Alto Sax`
- `II Trumpet`
- `III Trombone`
- `IV Horn`

### Number After Instrument
- `Alto Saxophone 1`
- `Trumpet 2`
- `Trombone 3`

## How It Works

### 1. OCR Extracts Text
The first page is scanned and OCR extracts text like:
```
In the Mood
2nd Bb Trumpet
Arr. Billy Moore
Swing
```

### 2. LLM Analyzes Text
The enhanced prompt specifically instructs the LLM to:
```
Include the part number if specified!
- "1st Alto Saxophone" (not just "Alto Saxophone")
- "2nd Bb Trumpet" (not just "Bb Trumpet")
```

### 3. Metadata Extracted
```json
{
  "title": "In the Mood",
  "instrument": "2nd Bb Trumpet",  ← Part number included!
  "arranger": "Billy Moore",
  "style": "Swing"
}
```

### 4. File Saved
```
BaseFolder/
└── In the Mood/
    ├── In the Mood - 1st Alto Saxophone.pdf
    ├── In the Mood - 2nd Bb Trumpet.pdf      ← Part number in filename!
    └── In the Mood - 3rd Trombone.pdf
```

## Catalog Integration

The catalog now shows the full part designation:

### Markdown Catalog (`catalog.md`)
```markdown
| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| In the Mood | Joe Garland | Billy Moore | 1st Alto Saxophone | Swing |
| In the Mood | Joe Garland | Billy Moore | 2nd Bb Trumpet | Swing |
| In the Mood | Joe Garland | Billy Moore | 3rd Trombone | Swing |
```

### CSV Catalog (`catalog.csv`)
```csv
Title,Composer,Arranger,Instrument,Style
In the Mood,Joe Garland,Billy Moore,1st Alto Saxophone,Swing
In the Mood,Joe Garland,Billy Moore,2nd Bb Trumpet,Swing
In the Mood,Joe Garland,Billy Moore,3rd Trombone,Swing
```

## Common Patterns Recognized

### Brass Section
- `1st Bb Trumpet`
- `2nd Bb Trumpet`
- `3rd Bb Trumpet`
- `4th Bb Trumpet`
- `1st Trombone`
- `2nd Trombone`
- `3rd Trombone`
- `4th Trombone`
- `Bass Trombone`

### Saxophone Section
- `1st Alto Saxophone`
- `2nd Alto Saxophone`
- `1st Tenor Saxophone`
- `2nd Tenor Saxophone`
- `Baritone Saxophone`

### Woodwinds
- `1st Clarinet`
- `2nd Clarinet`
- `3rd Clarinet`
- `1st Flute`
- `2nd Flute`

### Rhythm Section (usually no part numbers)
- `Piano`
- `Bass`
- `Guitar`
- `Drums`
- `Piano Conductor`

### Strings
- `1st Violin`
- `2nd Violin`
- `Viola`
- `Cello`
- `Bass`

## Examples

### Example 1: Big Band Chart
**OCR Text:**
```
SKYLINER
1st Alto Saxophone
Charlie Barnet
Arr. Billy Moore Jnr
Medium Swing
```

**Extracted Metadata:**
```json
{
  "title": "Skyliner",
  "composer": "Charlie Barnet",
  "arranger": "Billy Moore Jnr",
  "instrument": "1st Alto Saxophone",
  "style": "Swing",
  "confidence": "high"
}
```

**Saved As:**
```
SheetMusic/Skyliner/Skyliner - 1st Alto Saxophone.pdf
```

### Example 2: Trumpet Section
**Scan all trumpet parts, each saves with part number:**

```
SheetMusic/In the Mood/
├── In the Mood - 1st Bb Trumpet.pdf
├── In the Mood - 2nd Bb Trumpet.pdf
├── In the Mood - 3rd Bb Trumpet.pdf
└── In the Mood - 4th Bb Trumpet.pdf
```

### Example 3: No Part Number
**OCR Text:**
```
Moonlight Sonata
Piano
Ludwig van Beethoven
Classical
```

**Extracted Metadata:**
```json
{
  "title": "Moonlight Sonata",
  "composer": "Ludwig van Beethoven",
  "instrument": "Piano",  ← No part number (not ensemble music)
  "style": "Classical"
}
```

**Saved As:**
```
SheetMusic/Moonlight Sonata/Moonlight Sonata - Piano.pdf
```

## Benefits

### ✅ Ensemble Organization
- Easy to identify which part you need
- All parts of same piece in one folder
- Clear distinction between different parts

### ✅ Complete Library Management
Before: "I have 4 trumpet parts for 'In the Mood' but which is which?"
After: Clear files - `1st Bb Trumpet.pdf`, `2nd Bb Trumpet.pdf`, etc.

### ✅ Searchable Catalog
Filter catalog by:
- All 1st Alto Sax parts
- All 2nd Trumpet parts
- All Trombone parts (any position)

### ✅ Band Folder Preparation
When preparing folders for ensemble:
```
Band Folder - In the Mood/
├── Saxophones/
│   ├── In the Mood - 1st Alto Saxophone.pdf
│   ├── In the Mood - 2nd Alto Saxophone.pdf
│   ├── In the Mood - 1st Tenor Saxophone.pdf
│   └── In the Mood - 2nd Tenor Saxophone.pdf
├── Trumpets/
│   ├── In the Mood - 1st Bb Trumpet.pdf
│   ├── In the Mood - 2nd Bb Trumpet.pdf
│   ├── In the Mood - 3rd Bb Trumpet.pdf
│   └── In the Mood - 4th Bb Trumpet.pdf
└── Trombones/
    ├── In the Mood - 1st Trombone.pdf
    ├── In the Mood - 2nd Trombone.pdf
    └── In the Mood - 3rd Trombone.pdf
```

## Edge Cases

### Multiple Part Numbers in Text
If the OCR sees "1st & 2nd Alto Saxophone", the LLM should extract:
```
"instrument": "1st & 2nd Alto Saxophone"
```

### Abbreviated Instruments
The LLM understands abbreviations:
- `1st Alto Sax` → Extracted as is
- `2nd Bb Tpt` → May expand to `2nd Bb Trumpet`
- `3rd Tbn` → May expand to `3rd Trombone`

### Concert vs Transposed
The LLM preserves the transposition information:
- `1st Bb Trumpet` (not just "Trumpet")
- `Eb Alto Saxophone` (not just "Alto Saxophone")
- `F Horn` (not just "Horn")

## Technical Details

### Enhanced Prompt Section
```python
4. For instrument: IMPORTANT - Include the part number if specified!
   - "1st Alto Saxophone" (not just "Alto Saxophone")
   - "2nd Bb Trumpet" (not just "Bb Trumpet")
   - Common patterns: "1st", "2nd", "3rd", "4th", "First", "Second"
   - Examples: "1st Alto Sax", "2nd Bb Trumpet", "Alto Saxophone 1"
```

### LLM Processing
The LLM is instructed to:
1. Look for part number indicators
2. Keep them attached to instrument name
3. Use full designation (e.g., `1st Bb Trumpet`)
4. Only omit if not present in the text

### Confidence Scoring
Part number extraction doesn't affect confidence:
- Still based on total fields found (3+ = high, 2 = medium, ≤1 = low)
- `"instrument": "1st Alto Saxophone"` counts as 1 field found

## Editing Metadata

If the LLM gets the part number wrong, you can edit it:

**Before save:**
1. LLM extracts: `"instrument": "Alto Saxophone"`
2. You edit field to: `1st Alto Saxophone`
3. Click Save PDF
4. File saved as: `Title - 1st Alto Saxophone.pdf`

The instrument field is fully editable in the UI!

## Comparison

### Traditional Workflow (Manual)
1. Scan part → Save as "Sheet123.pdf"
2. Remember it's the 2nd trumpet part
3. Manually rename: "Song - 2nd Trumpet.pdf"
4. Repeat for all parts
5. Easy to make mistakes or forget

### New Workflow (Automatic)
1. Scan part → OCR extracts "2nd Bb Trumpet"
2. LLM includes part number in extraction
3. Auto-saved as: "Song - 2nd Bb Trumpet.pdf"
4. Catalog updated with correct part info
5. All automatic! ✨

## Summary

The enhanced LLM prompt ensures:
- ✅ Part numbers are captured (1st, 2nd, 3rd, etc.)
- ✅ Full instrument designation maintained
- ✅ Files named clearly with part info
- ✅ Catalog includes complete information
- ✅ Easy organization for ensemble music
- ✅ No manual editing needed (usually)

Perfect for organizing big band, orchestra, and ensemble parts! 🎺🎷🎻🎹
