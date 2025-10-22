# Building Sheet Music Scanner Executable

This guide explains how to build a standalone Windows executable (.exe) for distribution.

## Prerequisites

- Python 3.8 or higher installed
- All dependencies installed (`pip install -r requirements.txt`)
- PyInstaller will be automatically installed by the build script

## Quick Build

### Option 1: PowerShell Script (Recommended)

```powershell
.\build.ps1
```

### Option 2: Batch File

```cmd
build.bat
```

Both scripts will:
1. Install PyInstaller if needed
2. Clean previous builds
3. Build the executable
4. Copy documentation
5. Create a distribution package

## Build Output

After building, you'll find:

```
dist/
└── SheetMusicScanner/
    ├── SheetMusicScanner.exe    # Main executable
    ├── config.example.json       # Configuration template
    ├── START_HERE.txt            # Quick start guide
    ├── README.md                 # Full documentation
    ├── user-docs/                # User guides
    ├── src/                      # Source modules (bundled)
    └── _internal/                # Python runtime & dependencies
```

## Distribution

To distribute the application:

1. **Create a ZIP file** of the entire `dist/SheetMusicScanner` folder

2. **Include these instructions** for end users:
   - Extract the ZIP file
   - Copy `config.example.json` to `config.json`
   - Edit `config.json` with their settings
   - Run `SheetMusicScanner.exe`

## End User Requirements

The executable is standalone, but users need:

### Required:
- Windows 10 or higher (64-bit)
- A webcam or USB camera

### Optional:
- **Tesseract OCR** - For text extraction
  - Download: https://github.com/UB-Mannheim/tesseract/wiki
  - Install and note the path (e.g., `C:\Program Files\Tesseract-OCR\tesseract.exe`)
  - Add path to `config.json`

- **Azure OpenAI API** - For AI metadata extraction
  - Obtain API credentials from Azure Portal
  - Add credentials to `config.json`

## Build Configuration

The build scripts use these PyInstaller options:

- `--onedir` - Creates a folder with exe and dependencies (faster startup than --onefile)
- `--windowed` - No console window (GUI only)
- `--add-data "src;src"` - Includes source modules
- `--add-data "config.example.json;."` - Includes config template
- `--hidden-import` - Explicitly includes modules PyInstaller might miss
- `--collect-submodules` - Includes Azure/OpenAI packages
- `--collect-all cv2` - Includes all OpenCV components

## Customizing the Build

### Change Application Name

Edit `build.ps1` or `build.bat` and change:
```powershell
--name "SheetMusicScanner"
```

### Add an Icon

1. Create or obtain a `.ico` file (256x256 recommended)
2. Add to the build command:
```powershell
--icon "path\to\icon.ico"
```

### Single File Executable (Slower)

Change `--onedir` to `--onefile` for a single .exe (takes longer to start):
```powershell
pyinstaller --onefile --windowed ...
```

## Troubleshooting

### Build Fails - Missing Module

Add the module to hidden imports:
```powershell
--hidden-import module_name
```

### Executable Doesn't Start

1. Test from command line first:
   ```cmd
   cd dist\SheetMusicScanner
   SheetMusicScanner.exe
   ```
2. Check for error messages
3. Verify all dependencies in `_internal` folder

### Camera Doesn't Work

- Ensure camera permissions are granted in Windows Settings
- Try different camera_index values in config.json (0, 1, 2)

### Large File Size

The executable is large (200-400MB) because it includes:
- Python runtime
- OpenCV library
- NumPy
- All dependencies

This is normal and expected.

## Advanced: Manual Build

If you need more control:

```bash
pyinstaller SheetMusicScanner.spec
```

Edit `SheetMusicScanner.spec` file for custom configuration after first build.

## Testing the Build

After building:

1. **Test locally** in the dist folder
2. **Copy to a different machine** without Python installed
3. **Verify all features work**:
   - Camera capture
   - Edge detection
   - Manual corner adjustment
   - Page capture and preview
   - Metadata extraction (if configured)
   - PDF generation
   - All dialogs and settings

## Build Environment

For consistent builds:

1. Use a clean Python environment
2. Install exact versions from requirements.txt
3. Test on target Windows version
4. Document any system-specific configurations

## Continuous Integration

For automated builds, create a GitHub Action or similar:

```yaml
- name: Build Executable
  run: |
    pip install -r requirements.txt
    pip install pyinstaller
    pyinstaller --onedir --windowed --name "SheetMusicScanner" ...
```

## Updates and Maintenance

When updating the application:

1. Update version in code
2. Update CHANGELOG.md in dev-docs
3. Rebuild executable
4. Test thoroughly
5. Create new distribution ZIP
6. Provide release notes

## License and Distribution

Ensure compliance with:
- Python license
- OpenCV license
- All dependency licenses
- Your own application license

Include license information in the distribution package.
