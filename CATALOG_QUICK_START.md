# Quick Start: New Catalog System

## What Changed

The catalog now uses **one row per piece** with **columns for each instrument**, making it easy to see which parts you have at a glance!

## Example

**Old Format (one row per part):**
```
| Title       | Instrument        |
|-------------|-------------------|
| In the Mood | 1st Alto Sax      |
| In the Mood | 2nd Alto Sax      |
| In the Mood | 1st Trumpet       |
```

**New Format (one row per piece):**
```
| Title       | 1st Alto Sax | 2nd Alto Sax | 1st Trumpet | ... |
|-------------|--------------|--------------|-------------|-----|
| In the Mood | ✓            | ✓            | ✓           | ... |
```

## Setup (First Time)

1. **Copy example config:**
   ```powershell
   Copy-Item config.example.json config.json
   ```

2. **Edit `config.json`** - Customize the instrument list:
   ```json
   "catalog": {
     "instruments": [
       "1st Alto Saxophone",
       "2nd Alto Saxophone",
       "Piano",
       "Bass",
       "Drums"
     ]
   }
   ```

3. **Run the app:**
   ```powershell
   python sheet_music_scanner.py
   ```

## How It Works

### Scanning Multiple Parts of Same Piece

```
1. Scan "In the Mood - 1st Alto Sax" → Ctrl+S
   ✅ New row created: "In the Mood" with ✓ in "1st Alto Saxophone" column

2. Scan "In the Mood - 2nd Trumpet" → Ctrl+S  
   ✅ Same row updated: ✓ added to "2nd Bb Trumpet" column

3. Scan "In the Mood - Piano" → Ctrl+S
   ✅ Same row updated: ✓ added to "Piano" column
```

**Result:** One row shows all parts you have for "In the Mood"!

### Instruments Not in Your List

If you scan an instrument not in your config (e.g., "Vibraphone"):
- It goes to the **"Notes"** column
- You can add it to config.json later if needed

## Catalog Files

Two files are created in your catalog folder:

### catalog.md (Markdown - Human Readable)
```markdown
| Title       | Composer    | 1st Alto Sax | 2nd Alto Sax | Piano | Notes      |
|-------------|-------------|--------------|--------------|-------|------------|
| In the Mood | Joe Garland | ✓            | ✓            | ✓     |            |
| Skyliner    | C. Barnet   | ✓            |              | ✓     | Vibraphone |
```

### catalog.csv (CSV - Excel Compatible)
```csv
Title,Composer,1st Alto Sax,2nd Alto Sax,Piano,Notes
In the Mood,Joe Garland,✓,✓,✓,
Skyliner,C. Barnet,✓,,✓,Vibraphone
```

## Customizing for Your Ensemble

### Big Band (17 pieces)
```json
"instruments": [
  "1st Alto Sax", "2nd Alto Sax", "1st Tenor Sax", "2nd Tenor Sax", "Bari Sax",
  "1st Trumpet", "2nd Trumpet", "3rd Trumpet", "4th Trumpet",
  "1st Trombone", "2nd Trombone", "3rd Trombone", "Bass Trombone",
  "Piano", "Bass", "Guitar", "Drums"
]
```

### Jazz Combo (5 pieces)
```json
"instruments": [
  "Alto Sax", "Tenor Sax", "Piano", "Bass", "Drums"
]
```

### Orchestra (14 sections)
```json
"instruments": [
  "1st Violin", "2nd Violin", "Viola", "Cello", "Bass",
  "Flute", "Oboe", "Clarinet", "Bassoon",
  "French Horn", "Trumpet", "Trombone", "Timpani", "Piano"
]
```

## Benefits

✅ **Quick inventory**: See what parts you have at a glance  
✅ **Missing parts visible**: Empty columns = need to find/scan  
✅ **Excel-ready**: Open CSV for sorting, filtering, analysis  
✅ **Ensemble prep**: One row shows all available parts  
✅ **Flexible**: Unusual instruments go to Notes column  

## Tips

🎯 **Use consistent titles**: "In the Mood" for all parts (not "In The Mood" or "In the mood")  
📝 **LLM helps**: The AI extraction usually gets titles consistent  
🔧 **Edit anytime**: Both files are plain text, safe to edit manually  
📊 **Excel power**: Open CSV to highlight missing parts, create reports  

## Old Catalog Migration

If you have an old catalog:
1. **Rename it**: `catalog_old.md`, `catalog_old.csv`
2. **Start fresh**: Let the app create new format
3. **Or merge manually**: Open both in Excel and combine

## Example Workflow

```
Monday: Scan all "In the Mood" parts (17 parts)
Result: One row with 17 checkmarks

Tuesday: Scan all "Skyliner" parts (15 parts, missing 2)
Result: One row with 15 checkmarks, 2 empty columns show what's missing

Wednesday: Check catalog.csv in Excel
Filter: Show only pieces with missing parts
Output: Shopping list for missing parts!
```

## Questions?

- See `INSTRUMENT_CATALOG_SYSTEM.md` for full documentation
- Edit `config.json` → "catalog" → "instruments" to customize
- Open `catalog.csv` in Excel to view and analyze

**Happy cataloging!** 🎺🎷🎹
