# Instrument-Based Catalog System

## Overview

The catalog system has been completely redesigned to use a **row-per-piece** format with **columns for each instrument**, making it easy to track which parts are available for each piece of music.

## New Catalog Format

### Example: catalog.md (Markdown)

```markdown
# Sheet Music Catalog

| Title | Composer | Arranger | Style | 1st Alto Saxophone | 2nd Alto Saxophone | 1st Tenor Saxophone | 2nd Tenor Saxophone | Baritone Saxophone | 1st Bb Trumpet | 2nd Bb Trumpet | 3rd Bb Trumpet | 4th Bb Trumpet | 1st Trombone | 2nd Trombone | 3rd Trombone | Bass Trombone | Piano | Bass | Guitar | Drums | Notes |
|-------|----------|----------|-------|-------------------|-------------------|--------------------|--------------------|-------------------|---------------|---------------|---------------|---------------|-------------|-------------|-------------|--------------|-------|------|--------|-------|-------|
| In the Mood | Joe Garland | Billy Moore | Swing | ✓ | ✓ |  | ✓ |  | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |  | ✓ | ✓ | ✓ | ✓ |  |
| Skyliner | Charlie Barnet |  | Big Band | ✓ |  | ✓ |  | ✓ | ✓ | ✓ |  |  | ✓ |  |  |  | ✓ | ✓ |  | ✓ |  |
| Blue Rondo | Dave Brubeck |  | Jazz |  |  |  |  |  |  |  |  |  |  |  |  |  | ✓ |  |  | ✓ | Vibraphone |
```

### Example: catalog.csv (CSV for Excel)

```csv
Title,Composer,Arranger,Style,1st Alto Saxophone,2nd Alto Saxophone,1st Tenor Saxophone,2nd Tenor Saxophone,Baritone Saxophone,1st Bb Trumpet,2nd Bb Trumpet,3rd Bb Trumpet,4th Bb Trumpet,1st Trombone,2nd Trombone,3rd Trombone,Bass Trombone,Piano,Bass,Guitar,Drums,Notes
In the Mood,Joe Garland,Billy Moore,Swing,✓,✓,,✓,,✓,✓,✓,✓,✓,✓,✓,,✓,✓,✓,✓,
Skyliner,Charlie Barnet,,Big Band,✓,,✓,,✓,✓,✓,,,✓,,,,,✓,✓,,✓,
Blue Rondo,Dave Brubeck,,Jazz,,,,,,,,,,,,,,,✓,,,✓,Vibraphone
```

## How It Works

### 1. Configurable Instrument List

Edit `config.json` to define your instrument list:

```json
{
  "catalog": {
    "instruments": [
      "1st Alto Saxophone",
      "2nd Alto Saxophone",
      "1st Tenor Saxophone",
      "2nd Tenor Saxophone",
      "Baritone Saxophone",
      "1st Bb Trumpet",
      "2nd Bb Trumpet",
      "3rd Bb Trumpet",
      "4th Bb Trumpet",
      "1st Trombone",
      "2nd Trombone",
      "3rd Trombone",
      "Bass Trombone",
      "Piano",
      "Bass",
      "Guitar",
      "Drums"
    ]
  }
}
```

### 2. Automatic Row Management

When you save a PDF:
- **Title matches existing row?** → Updates that row with instrument checkmark (✓)
- **New title?** → Creates a new row with composer, arranger, style info
- **Instrument not in list?** → Adds to "Notes" column

### 3. Smart Updates

**Example workflow:**
```
1. Scan "In the Mood - 1st Alto Sax" → Save
   Result: New row created, "1st Alto Saxophone" column marked ✓

2. Scan "In the Mood - 2nd Trumpet" → Save
   Result: Same row updated, "2nd Bb Trumpet" column marked ✓

3. Scan "In the Mood - Vibraphone" → Save
   Result: Same row updated, "Vibraphone" added to Notes column
```

## Configuration

### Default Instrument List

The default config includes typical big band instruments:
- **Saxophones**: 1st/2nd Alto, 1st/2nd Tenor, Baritone
- **Trumpets**: 1st, 2nd, 3rd, 4th Bb Trumpet
- **Trombones**: 1st, 2nd, 3rd, Bass Trombone
- **Rhythm**: Piano, Bass, Guitar, Drums

### Customizing the Instrument List

Edit `config.json` to match your ensemble:

#### Orchestra Example:
```json
"catalog": {
  "instruments": [
    "1st Violin",
    "2nd Violin",
    "Viola",
    "Cello",
    "Bass",
    "Flute",
    "Oboe",
    "Clarinet",
    "Bassoon",
    "French Horn",
    "Trumpet",
    "Trombone",
    "Timpani",
    "Piano"
  ]
}
```

#### Small Jazz Combo Example:
```json
"catalog": {
  "instruments": [
    "Alto Saxophone",
    "Tenor Saxophone",
    "Trumpet",
    "Trombone",
    "Piano",
    "Bass",
    "Drums"
  ]
}
```

#### Concert Band Example:
```json
"catalog": {
  "instruments": [
    "Piccolo",
    "Flute",
    "Oboe",
    "Bassoon",
    "Eb Clarinet",
    "1st Bb Clarinet",
    "2nd Bb Clarinet",
    "3rd Bb Clarinet",
    "Bass Clarinet",
    "Alto Saxophone",
    "Tenor Saxophone",
    "Baritone Saxophone",
    "Trumpet",
    "French Horn",
    "Trombone",
    "Euphonium",
    "Tuba",
    "Percussion"
  ]
}
```

## Benefits

### ✅ At-a-Glance Inventory
See which parts you have for each piece instantly:
```
In the Mood: Have 1st Alto ✓, 2nd Alto ✓, Missing Baritone
Skyliner: Have all saxes ✓, Missing 3rd/4th Trumpets
```

### ✅ Easy Missing Parts Identification
Empty columns = missing parts you need to acquire or scan

### ✅ Ensemble Preparation
When preparing for rehearsal, one row shows all available parts

### ✅ Excel Compatible
Open `catalog.csv` in Excel to:
- Sort by title, composer, style
- Filter to show only pieces with full instrumentation
- Highlight missing parts
- Create set lists

### ✅ Flexible Notes Column
Instruments not in your list go to Notes:
- Special instruments: "Vibraphone", "Accordion", "Harmonica"
- Multiple versions: "Original arrangement", "Vocal parts"
- Custom info: "Full score available", "Missing pages 3-4"

## Viewing the Catalog

### Markdown Viewer
Open `catalog.md` in:
- **VS Code**: Preview with Ctrl+Shift+V
- **GitHub**: Renders beautifully as a table
- **Obsidian**: Perfect for music library notes

### Spreadsheet
Open `catalog.csv` in:
- **Excel**: Full spreadsheet features
- **Google Sheets**: Cloud-based collaboration
- **LibreOffice Calc**: Free alternative

## Example Use Cases

### Use Case 1: Big Band Chart Collection

**Scanning "In the Mood" (17 parts):**
```
Save 1st Alto Sax     → Row created: "In the Mood" | ✓ in 1st Alto column
Save 2nd Alto Sax     → Same row:   ✓ in 2nd Alto column
Save 1st Tenor Sax    → Same row:   ✓ in 1st Tenor column
...continue for all 17 parts...
```

**Result:** One row with checkmarks in all 17 instrument columns

### Use Case 2: Multiple Arrangements

**Scanning two versions of "Skyliner":**
```
Save "Skyliner - Alto Sax"           → Row: Skyliner | ✓ in Alto Sax
Save "Skyliner (Modern) - Alto Sax"  → Row: Skyliner (Modern) | ✓ in Alto Sax
```

**Tip:** Include arrangement name in title to keep separate rows

### Use Case 3: Mixed Ensembles

**Scanning a jazz piece with unusual instruments:**
```
Save "Blue Rondo - Piano"      → ✓ in Piano column
Save "Blue Rondo - Vibraphone" → "Vibraphone" added to Notes column
Save "Blue Rondo - Drums"      → ✓ in Drums column
```

**Result:** Standard instruments get checkmarks, special instruments in Notes

## Catalog Updates

### Automatic Matching

The catalog matches by **exact title**:
- ✅ "In the Mood" matches "In the Mood"
- ❌ "In The Mood" does NOT match "In the Mood" (different capitalization)
- ❌ "In the Mood (2023)" does NOT match "In the Mood"

**Best Practice:** Use consistent titles when scanning parts of the same piece

### Manual Editing

Both files are plain text and safe to edit:

**To merge duplicate rows:**
1. Open `catalog.csv` in Excel
2. Find duplicate titles (e.g., "In The Mood" vs "In the Mood")
3. Merge checkmarks into one row
4. Delete duplicate row
5. Save file

**To rename an instrument column:**
1. Edit `config.json` to change instrument name
2. Delete old `catalog.md` and `catalog.csv`
3. Let app regenerate catalog (or manually edit files)

## Tips & Best Practices

### 🎯 Consistent Naming
- Always use same title for all parts: "In the Mood" (not "In The Mood")
- Use exact instrument names from config: "1st Alto Saxophone" (not "Alto Sax 1")
- LLM extraction helps maintain consistency

### 📝 Notes Column Uses
- **Special instruments**: "Flute", "Vibraphone"
- **Versions**: "Vocal version", "Simplified arrangement"
- **Condition**: "Original has coffee stain", "Photocopied"
- **Source**: "From Miller collection", "Purchased 2025"

### 🔧 Instrument List Maintenance
- Add instruments as you acquire new pieces
- Order instruments by section (saxes, trumpets, trombones, rhythm)
- Use full names: "1st Bb Trumpet" not just "Trumpet 1"

### 📊 Excel Power Users
Open `catalog.csv` in Excel for:
- **Conditional formatting**: Highlight missing parts in red
- **Pivot tables**: Count pieces by style, composer
- **Filters**: Show only pieces with complete instrumentation
- **Charts**: Visualize collection size by composer

### 🔄 Backup Your Catalog
The catalog files are your inventory database:
```powershell
# Backup command
Copy-Item "$env:USERPROFILE\Documents\SheetMusic\catalog.*" "D:\Backups\SheetMusicCatalog\"
```

## Migration from Old Catalog

If you have the old format (one row per part), you can:

1. **Start Fresh**: Delete old catalog files, let new format rebuild
2. **Manual Merge**: Open old CSV in Excel, group by title, merge into new format
3. **Keep Both**: Rename old files (`catalog_old.md`) for reference

## Technical Details

### Parsing Logic
1. Read existing catalog file
2. Parse into dictionary keyed by title
3. Update/add entry for current title
4. Mark instrument column with ✓ (or add to Notes if not in list)
5. Write complete catalog back (sorted by title)

### File Handling
- Uses UTF-8 encoding for special characters (✓, accents in composer names)
- CSV uses proper escaping for commas in titles/notes
- Markdown uses pipe-separated tables

### Performance
- Small catalogs (<100 pieces): Instant updates
- Large catalogs (>500 pieces): May take 1-2 seconds to parse/write
- Handles thousands of rows efficiently

## Troubleshooting

### Issue: Duplicate Rows Created
**Cause**: Title capitalization differs ("in the mood" vs "In the Mood")  
**Solution**: Ensure LLM extraction uses consistent capitalization, or manually merge rows

### Issue: Instrument Not Showing in Column
**Cause**: Instrument name doesn't exactly match config list  
**Solution**: Check config.json spelling, or check Notes column (may be there)

### Issue: Catalog Not Updating
**Cause**: File permissions or path incorrect  
**Solution**: Check debug output for catalog path, ensure folder is writable

### Issue: Lost Composer/Arranger Info
**Cause**: Empty metadata fields when first part scanned  
**Solution**: Edit catalog file to add missing info, or re-scan first part with metadata

## Summary

The new catalog system provides:
- ✅ **Quick inventory**: See all parts at a glance
- ✅ **Configurable**: Match your ensemble's instrumentation
- ✅ **Smart updates**: Automatic row matching by title
- ✅ **Flexible**: Non-standard instruments go to Notes
- ✅ **Excel-ready**: CSV format for advanced analysis
- ✅ **Human-readable**: Markdown format for quick viewing

Perfect for managing sheet music collections from small combos to full orchestras! 🎺🎷🎻🎹
