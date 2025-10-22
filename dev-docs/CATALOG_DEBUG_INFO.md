# Catalog Update Debugging

## Issue
The catalog file (catalog.md and catalog.csv) was not being updated when using the "Save and Clear" (Ctrl+S) function.

## Investigation
Added debug logging to trace the catalog update process and identify any issues.

## Debug Output Added

### In `save_and_clear_pdf()` method:
```python
print(f"DEBUG: Updating catalog with metadata: {metadata}")
self._update_catalog(metadata)
print(f"DEBUG: Catalog update completed")
```

### In `_update_catalog()` method:
```python
print(f"DEBUG: Catalog directory: {catalog_dir}")
print(f"DEBUG: Markdown catalog path: {md_catalog_path}")
print(f"DEBUG: Appended to existing markdown catalog")  # or "Created new markdown catalog"
print(f"DEBUG: CSV catalog path: {csv_catalog_path}")
print(f"DEBUG: Appended to existing CSV catalog")  # or "Created new CSV catalog"
print(f"✅ Catalog updated: {md_catalog_path}")
```

### Enhanced Error Handling:
```python
except Exception as e:
    print(f"❌ ERROR: Failed to update catalog: {e}")
    import traceback
    traceback.print_exc()
    raise  # Re-raise to make error visible
```

## How to Test

1. **Run the application** from the terminal:
   ```powershell
   python sheet_music_scanner.py
   ```

2. **Scan a page** (press Space or let auto-capture work)

3. **Press Ctrl+S** to save and clear

4. **Check the terminal output** for debug messages:
   ```
   DEBUG: Updating catalog with metadata: {'title': '...', 'composer': '...', ...}
   DEBUG: Catalog directory: C:\Users\...\Documents\SheetMusic
   DEBUG: Markdown catalog path: C:\Users\...\Documents\SheetMusic\catalog.md
   DEBUG: Appended to existing markdown catalog
   DEBUG: CSV catalog path: C:\Users\...\Documents\SheetMusic\catalog.csv
   DEBUG: Appended to existing CSV catalog
   ✅ Catalog updated: C:\Users\...\Documents\SheetMusic\catalog.md
   DEBUG: Catalog update completed
   ```

5. **Check for errors** in the terminal - any exceptions will be printed with full stack trace

## Expected Catalog Location

The catalog files should be saved to the folder shown in the **"📊 Catalog Folder"** field in the UI.

Default location: `C:\Users\[YourUsername]\Documents\SheetMusic\`

Files created:
- `catalog.md` - Markdown format table
- `catalog.csv` - CSV format for Excel/spreadsheet programs

## Common Issues

### Issue 1: Catalog Folder Not Set
**Symptom**: No debug output or files not created
**Solution**: Check the "📊 Catalog Folder" field in the UI - make sure it points to a valid directory

### Issue 2: Permission Denied
**Symptom**: Error message about permissions
**Solution**: Make sure the catalog folder is writable, or choose a different folder (like Documents)

### Issue 3: Metadata Empty
**Symptom**: Catalog created but entries are "Unknown"
**Solution**: Make sure metadata fields are filled in before saving, or use the OCR extraction feature

### Issue 4: LLM Methods Not Found
**Symptom**: Error like "AttributeError: 'LLMMetadataExtractor' object has no attribute 'format_catalog_entry_markdown'"
**Solution**: Check that llm_metadata_extractor.py has the required methods:
- `format_catalog_entry_markdown(metadata)`
- `format_catalog_entry_csv(metadata)`
- `get_catalog_header_markdown()`
- `get_catalog_header_csv()`

## Viewing Debug Output

### Windows PowerShell:
When you run `python sheet_music_scanner.py`, all `print()` statements will appear in the PowerShell window.

### Redirecting Output to File:
```powershell
python sheet_music_scanner.py 2>&1 | Tee-Object -FilePath debug.log
```
This saves all output to `debug.log` file while still showing it on screen.

## Verifying Catalog Files

### Check if catalog.md exists:
```powershell
Get-Content "$env:USERPROFILE\Documents\SheetMusic\catalog.md"
```

### Check if catalog.csv exists:
```powershell
Get-Content "$env:USERPROFILE\Documents\SheetMusic\catalog.csv"
```

### List all files in catalog folder:
```powershell
Get-ChildItem "$env:USERPROFILE\Documents\SheetMusic" | Select-Object Name, LastWriteTime, Length
```

## Catalog Format

### catalog.md (Markdown Table):
```markdown
# Sheet Music Catalog

| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| In the Mood | Joe Garland | Billy Moore | 1st Alto Saxophone | Swing |
| Skyliner | Charlie Barnet | Billy Moore Jnr | 2nd Bb Trumpet | Big Band |
```

### catalog.csv (CSV Format):
```csv
Title,Composer,Arranger,Instrument,Style
In the Mood,Joe Garland,Billy Moore,1st Alto Saxophone,Swing
Skyliner,Charlie Barnet,Billy Moore Jnr,2nd Bb Trumpet,Big Band
```

## Next Steps

1. **Run the app** with debug logging enabled
2. **Try "Save and Clear"** function
3. **Look at terminal output** for debug messages
4. **Share any error messages** if the catalog still doesn't update
5. **Check catalog folder location** in the UI

## Removing Debug Output Later

Once the issue is resolved, you can remove the debug print statements by searching for:
- `print(f"DEBUG:`
- And removing those lines

The `✅ Catalog updated` message can stay as it's useful confirmation.

## Summary

✅ Added comprehensive debug logging  
✅ Enhanced error handling with stack traces  
✅ Catalog update is now traceable through console output  
✅ Errors will no longer be silently swallowed  

**Next action**: Run the app and check the terminal output when using "Save and Clear" to see exactly what's happening with the catalog update process.
