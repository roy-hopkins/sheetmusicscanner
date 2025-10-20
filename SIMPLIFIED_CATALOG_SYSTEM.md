# Simplified Catalog System - Parts Column

## Overview

The catalog uses a simple **row-per-piece** format with a **comma-separated "Parts" column** listing all instruments scanned for each piece.

## New Catalog Format

### Example: catalog.md (Markdown)

```markdown
# Sheet Music Catalog

| Title | Composer | Arranger | Style | Parts |
|-------|----------|----------|-------|-------|
| In the Mood | Joe Garland | Billy Moore | Swing | 1st Alto Saxophone, 2nd Alto Saxophone, 1st Tenor Saxophone, 1st Bb Trumpet, 2nd Bb Trumpet, 3rd Bb Trumpet, 4th Bb Trumpet, 1st Trombone, 2nd Trombone, 3rd Trombone, Piano, Bass, Guitar, Drums |
| Skyliner | Charlie Barnet |  | Big Band | 1st Alto Saxophone, 1st Tenor Saxophone, Baritone Saxophone, 1st Bb Trumpet, 2nd Bb Trumpet, 1st Trombone, Piano, Bass, Drums |
| Blue Rondo | Dave Brubeck |  | Jazz | Piano, Drums, Vibraphone |
```

### Example: catalog.csv (CSV for Excel)

```csv
Title,Composer,Arranger,Style,Parts
In the Mood,Joe Garland,Billy Moore,Swing,"1st Alto Saxophone, 2nd Alto Saxophone, 1st Tenor Saxophone, 1st Bb Trumpet, 2nd Bb Trumpet, 3rd Bb Trumpet, 4th Bb Trumpet, 1st Trombone, 2nd Trombone, 3rd Trombone, Piano, Bass, Guitar, Drums"
Skyliner,Charlie Barnet,,Big Band,"1st Alto Saxophone, 1st Tenor Saxophone, Baritone Saxophone, 1st Bb Trumpet, 2nd Bb Trumpet, 1st Trombone, Piano, Bass, Drums"
Blue Rondo,Dave Brubeck,,Jazz,"Piano, Drums, Vibraphone"
```

## How It Works

### Automatic Row Management

When you save a PDF:
- **Title matches existing row?** → Adds instrument to the Parts list (if not already there)
- **New title?** → Creates a new row with composer, arranger, style, and instrument
- **All instruments** → Added to comma-separated Parts column

### Smart Updates

**Example workflow:**
```
1. Scan "In the Mood - 1st Alto Sax" → Save
   Result: New row created, Parts = "1st Alto Saxophone"

2. Scan "In the Mood - 2nd Trumpet" → Save
   Result: Same row updated, Parts = "1st Alto Saxophone, 2nd Bb Trumpet"

3. Scan "In the Mood - Piano" → Save
   Result: Same row updated, Parts = "1st Alto Saxophone, 2nd Bb Trumpet, Piano"
```

## No Configuration Required

- ✅ **No instrument list to maintain** - All instruments are automatically captured
- ✅ **No column management** - Just one "Parts" column
- ✅ **Flexible** - Any instrument name works (Piano, Vibraphone, Kazoo, etc.)
- ✅ **Simple** - Easy to read and understand

## Benefits

### ✅ At-a-Glance Inventory
See all parts you have for each piece:
```
In the Mood: 1st Alto Sax, 2nd Alto Sax, Piano, Bass, Drums
Skyliner: Alto Sax, Trumpet, Trombone, Piano
```

### ✅ Excel Compatible
Open `catalog.csv` in Excel to:
- Sort by title, composer, style
- Search for specific instruments (e.g., find all pieces with "Alto Saxophone")
- Count parts per piece
- Filter to show pieces with certain instruments

### ✅ Easy Editing
Both files are plain text:
- Add missing composer/arranger info
- Correct instrument spellings
- Merge duplicate rows

### ✅ Search Friendly
Find all pieces for an instrument:
```powershell
# Find all pieces with Alto Saxophone
Select-String "Alto Saxophone" "$env:USERPROFILE\Documents\SheetMusic\catalog.csv"
```

## Example Use Cases

### Use Case 1: Big Band Chart Collection

**Scanning "In the Mood" (17 parts):**
```
Save 1st Alto Sax     → Parts: "1st Alto Saxophone"
Save 2nd Alto Sax     → Parts: "1st Alto Saxophone, 2nd Alto Saxophone"
Save 1st Tenor Sax    → Parts: "1st Alto Saxophone, 2nd Alto Saxophone, 1st Tenor Saxophone"
...continue for all 17 parts...
```

**Final result:** One row with all 17 parts in comma-separated list

### Use Case 2: Quick Inventory Check

**Looking at the catalog:**
```markdown
| Title       | Parts |
| In the Mood | 1st Alto Sax, 2nd Alto Sax, Piano, Bass, Drums |
```

**Quick count:** 5 parts available for "In the Mood"

### Use Case 3: Finding Pieces for Your Instrument

**Open catalog.csv in Excel:**
1. Click on "Parts" column
2. Filter → Contains → "Piano"
3. See all pieces with Piano parts

## Catalog Updates

### Automatic Matching

The catalog matches by **exact title**:
- ✅ "In the Mood" matches "In the Mood"
- ❌ "In The Mood" does NOT match "In the Mood" (different capitalization)
- ❌ "In the Mood (2023)" does NOT match "In the Mood"

**Best Practice:** Use consistent titles when scanning parts of the same piece

### Duplicate Prevention

The catalog automatically prevents duplicate instruments:
```
Current Parts: "Piano, Bass, Drums"
Scan: "Piano" again
Result: Parts still = "Piano, Bass, Drums" (no duplicate added)
```

### Manual Editing

Both files are plain text and safe to edit:

**To merge duplicate rows:**
1. Open `catalog.csv` in Excel
2. Find duplicate titles (e.g., "In The Mood" vs "In the Mood")
3. Copy parts from one row to the other
4. Delete duplicate row
5. Save file

**To reorder instruments in Parts column:**
1. Open file in text editor
2. Manually reorder the comma-separated list
3. Save file

## Excel Tips

### Find Pieces with Specific Instruments

Open `catalog.csv` in Excel:

**Find all pieces with Piano:**
1. Click "Parts" column header
2. Filter → Text Filters → Contains
3. Enter "Piano"
4. Click OK

**Find pieces with BOTH Piano AND Bass:**
1. Use Excel formula in new column:
   `=AND(ISNUMBER(SEARCH("Piano",E2)),ISNUMBER(SEARCH("Bass",E2)))`
2. Filter to show TRUE values

### Count Parts Per Piece

Add column in Excel:
```
=LEN(E2)-LEN(SUBSTITUTE(E2,",",""))+1
```
(Counts commas and adds 1)

### Sort by Number of Parts

1. Add formula column for part count (above)
2. Sort by that column descending
3. See which pieces have most/fewest parts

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

## Tips & Best Practices

### 🎯 Consistent Naming
- Always use same title for all parts: "In the Mood" (not "In The Mood")
- Use exact instrument names: "1st Alto Saxophone" (not "Alto Sax 1")
- LLM extraction helps maintain consistency

### 📝 Parts Column Format
- Comma-separated list
- Spaces after commas for readability
- Order doesn't matter (but consistent order is nice)
- Example: "Alto Sax, Tenor Sax, Piano, Bass, Drums"

### 🔧 Manual Maintenance
- Check catalog periodically for duplicates
- Standardize instrument names if needed
- Add missing composer/arranger info

### 📊 Excel Power Users
Open `catalog.csv` in Excel for:
- **Filters**: Show pieces by composer, style, or instrument
- **Pivot tables**: Count pieces by composer or style
- **Search**: Find all pieces with specific instruments
- **Conditional formatting**: Highlight pieces with many/few parts

### 🔄 Backup Your Catalog
The catalog files are your inventory database:
```powershell
# Backup command
Copy-Item "$env:USERPROFILE\Documents\SheetMusic\catalog.*" "D:\Backups\SheetMusicCatalog\"
```

## Technical Details

### Parsing Logic
1. Read existing catalog file
2. Parse into dictionary keyed by title
3. Update/add entry for current title
4. Add instrument to Parts list (if not already present)
5. Write complete catalog back (sorted by title)

### File Handling
- Uses UTF-8 encoding for special characters
- CSV properly escapes commas in Parts column
- Markdown uses pipe-separated tables

### Performance
- Small catalogs (<100 pieces): Instant updates
- Large catalogs (>500 pieces): May take 1-2 seconds
- Handles thousands of rows efficiently

## Troubleshooting

### Issue: Duplicate Rows Created
**Cause**: Title capitalization differs ("in the mood" vs "In the Mood")  
**Solution**: Ensure LLM extraction uses consistent capitalization, or manually merge rows

### Issue: Duplicate Instruments in Parts List
**Cause**: Slight spelling differences ("Piano" vs "piano")  
**Solution**: Check is case-sensitive; standardize instrument names manually if needed

### Issue: Parts List Gets Too Long
**Cause**: Many instruments (e.g., full orchestra with 40+ parts)  
**Solution**: This is normal! Excel handles long text in cells, or use text wrapping

### Issue: Catalog Not Updating
**Cause**: File permissions or path incorrect  
**Solution**: Check debug output for catalog path, ensure folder is writable

## Migration from Old Format

If you have the old format (one row per part), you can:

1. **Start Fresh**: Delete old catalog files, let new format rebuild
2. **Manual Convert**: Use Excel to group by title and merge Parts into comma-separated list
3. **Keep Both**: Rename old files (`catalog_old.md`) for reference

## Summary

The simplified catalog system provides:
- ✅ **Easy to understand**: One "Parts" column with comma-separated instruments
- ✅ **No configuration**: No instrument lists to maintain
- ✅ **Flexible**: Any instrument name works automatically
- ✅ **Quick inventory**: See all parts for each piece at a glance
- ✅ **Excel-ready**: CSV format for advanced filtering and analysis
- ✅ **Human-readable**: Markdown format for quick viewing

Perfect for managing sheet music collections of any size! 🎺🎷🎻🎹
