# Base Folder Configuration Feature

## Overview

The Sheet Music Scanner now includes automatic folder organization that creates a subfolder for each piece of sheet music based on the title, making it easy to organize your library.

## How It Works

### 1. Base Folder Configuration

In the UI, you'll find a **Base Folder** section below the metadata fields:

```
📁 Base Folder: [C:\Users\...\Documents\SheetMusic] [Browse...]
```

- **Default location**: `~/Documents/SheetMusic`
- **Browse button**: Change to any folder you prefer
- **Persistent**: Choice is saved to `config.json`

### 2. Automatic Folder Creation

When you click **Save PDF**, the application:

1. **Gets the title** from the metadata field (e.g., "Moonlight Sonata")
2. **Creates a subfolder** named after the title inside the base folder
3. **Saves the PDF** with the format: `Title - Instrument.pdf`

### 3. File Organization Structure

```
Base Folder (e.g., C:\Users\YourName\Documents\SheetMusic)
│
├── Moonlight Sonata/
│   ├── Moonlight Sonata - Piano.pdf
│   └── Moonlight Sonata - Violin.pdf
│
├── Für Elise/
│   └── Für Elise - Piano.pdf
│
└── Canon in D/
    ├── Canon in D - Cello.pdf
    └── Canon in D - Piano.pdf
```

## Example Workflow

### Step 1: Scan Pages
1. Application starts with camera preview
2. Press **Space** to capture each page
3. Pages appear in the gallery

### Step 2: Metadata Extraction
- First page is automatically OCR'd
- AI extracts metadata (title, composer, etc.)
- Fields are populated in the UI

### Step 3: Edit Metadata (Optional)
- Review the extracted metadata
- Edit any fields if needed
- Title field determines the folder name

### Step 4: Configure Base Folder (One Time)
- Click **Browse...** next to Base Folder
- Select your preferred location
- This setting is saved for future sessions

### Step 5: Save PDF
1. Click **Save PDF** (or press Ctrl+S)
2. Application automatically:
   - Creates folder: `BaseFolder/Title/`
   - Saves PDF as: `Title - Instrument.pdf`
   - Updates catalog
3. Success message shows the full path

## Configuration

### Default Base Folder

Set in `config.json`:

```json
{
  "output": {
    "base_folder": "C:\\Users\\YourName\\Documents\\SheetMusic",
    "pdf_quality": 95
  }
}
```

### Changing Base Folder

**Option 1 - UI (Recommended):**
1. Click **Browse...** next to Base Folder
2. Select new folder
3. Automatically saved to config

**Option 2 - Edit config.json:**
```json
{
  "output": {
    "base_folder": "D:\\MyMusic\\SheetMusic"
  }
}
```

## Special Characters Handling

Invalid folder name characters are automatically replaced:

| Character | Replaced With |
|-----------|---------------|
| `<>:"/\|?*` | `_` (underscore) |

**Example:**
- Title: `"Amazing" Grace`
- Folder: `_Amazing_ Grace`

## Benefits

### ✅ Automatic Organization
- No manual folder creation needed
- Consistent structure across your library
- Easy to find pieces by title

### ✅ Multiple Arrangements
- Save different instruments of same piece in one folder
- Example: `Canon in D - Piano.pdf`, `Canon in D - Cello.pdf`

### ✅ Flexible Location
- Store on any drive (C:, D:, network drives)
- Easy to backup entire library (one folder)
- Compatible with cloud sync (Dropbox, OneDrive, etc.)

### ✅ No Dialog Needed
- No "Save As" dialog every time
- Automatic naming based on metadata
- Faster workflow

## File Naming

PDF files are named using the pattern:
```
{Title} - {Instrument}.pdf
```

**Examples:**
- `Moonlight Sonata - Piano.pdf`
- `Canon in D - Violin.pdf`
- `Für Elise - Piano.pdf`
- `Unknown - Piano.pdf` (if title is blank)

## Error Handling

### Folder Creation Failed
If the folder cannot be created:
- Error dialog shows the path and reason
- PDF is not saved
- Check folder permissions

### Invalid Base Folder
If base folder doesn't exist:
- It will be created automatically
- Parent directories are created as needed
- Similar to `mkdir -p` behavior

## Migration from Previous Version

If you were previously using the file dialog:

**Old workflow:**
1. Click Save PDF
2. Choose location in dialog
3. Type filename manually

**New workflow:**
1. Set base folder once (Browse button)
2. Click Save PDF
3. Done! (auto-creates folder + saves)

**Your existing PDFs** are not affected - they stay where they are.

## Tips

### 💡 Tip 1: Use Descriptive Titles
The title becomes the folder name, so use clear, searchable titles:
- ✅ Good: "Moonlight Sonata"
- ❌ Avoid: "Piece 1", "Untitled"

### 💡 Tip 2: Multiple Instruments
Save different arrangements in the same folder:
1. Scan piano version → Save as "Title - Piano.pdf"
2. Scan violin version → Save as "Title - Violin.pdf"
3. Both appear in `Title/` folder

### 💡 Tip 3: Cloud Sync
Set base folder to cloud-synced location:
- Dropbox: `C:\Users\...\Dropbox\SheetMusic`
- OneDrive: `C:\Users\...\OneDrive\SheetMusic`
- Automatic backup + access from all devices

### 💡 Tip 4: Network Storage
Use UNC paths for network drives:
```
\\NAS\Music\SheetMusic
```

## Troubleshooting

### "Could not create folder" Error

**Cause**: Insufficient permissions or invalid path

**Solution**:
1. Check base folder path is valid
2. Ensure you have write permissions
3. Try a different location (e.g., Documents folder)

### Folder Created but Empty

**Cause**: PDF generation failed after folder creation

**Solution**:
1. Check the error message
2. Verify pages were captured
3. Check disk space

### Special Characters in Title

**Cause**: Title contains `<>:"/\|?*`

**Solution**:
- Characters are automatically replaced with `_`
- Or edit title to remove special characters

## Technical Details

### Folder Creation
```python
# Sanitize title for folder name
title_folder = metadata["title"]
invalid_chars = '<>:"/\\|?*'
for char in invalid_chars:
    title_folder = title_folder.replace(char, '_')

# Create full path
output_folder = os.path.join(base_folder, title_folder)
os.makedirs(output_folder, exist_ok=True)
```

### Path Construction
```python
filename = f"{title} - {instrument}.pdf"
full_path = os.path.join(output_folder, filename)
```

### Config Persistence
```python
self.config["output"]["base_folder"] = new_folder
with open("config.json", 'w') as f:
    json.dump(self.config, f, indent=4)
```

## Summary

The base folder feature provides:
- 📁 Automatic folder organization
- 🚀 Faster save workflow (no dialogs)
- 🎯 Consistent file structure
- 🔧 Easy configuration
- ☁️ Cloud sync compatible

Your sheet music library stays organized automatically! 🎼✨
