# Build Script for Sheet Music Scanner
# Creates a standalone Windows executable

Write-Host "Building Sheet Music Scanner..." -ForegroundColor Green

# Install PyInstaller if not already installed
Write-Host "`nChecking for PyInstaller..." -ForegroundColor Cyan
$pyinstallerInstalled = python -m pip show pyinstaller 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing PyInstaller..." -ForegroundColor Yellow
    python -m pip install pyinstaller
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Failed to install PyInstaller!" -ForegroundColor Red
        exit 1
    }
}

# Clean previous builds
Write-Host "`nCleaning previous builds..." -ForegroundColor Cyan
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
if (Test-Path "SheetMusicScanner.spec") { Remove-Item -Force "SheetMusicScanner.spec" }

# Build the executable
Write-Host "`nBuilding executable..." -ForegroundColor Cyan
python -m PyInstaller --onedir `
    --windowed `
    --name "SheetMusicScanner" `
    --add-data "src;src" `
    --add-data "config.example.json;." `
    --hidden-import cv2 `
    --hidden-import PIL `
    --hidden-import PIL._tkinter_finder `
    --hidden-import numpy `
    --hidden-import tkinter `
    --hidden-import tkinter.ttk `
    --hidden-import tkinter.messagebox `
    --hidden-import tkinter.filedialog `
    --hidden-import tkinter.simpledialog `
    --collect-submodules azure `
    --collect-submodules openai `
    --collect-all cv2 `
    --noconfirm `
    sheet_music_scanner.py

if ($LASTEXITCODE -ne 0) {
    Write-Host "`nBuild failed!" -ForegroundColor Red
    exit 1
}

# Create distribution package
Write-Host "`nCreating distribution package..." -ForegroundColor Cyan
$distDir = "dist\SheetMusicScanner"

# Copy documentation
Write-Host "Copying documentation..." -ForegroundColor Yellow
Copy-Item -Path "README.md" -Destination $distDir
Copy-Item -Path "user-docs" -Destination $distDir -Recurse -Force

# Create a startup README for users
$startupReadme = @"
# Sheet Music Scanner

## Quick Start

1. Copy 'config.example.json' to 'config.json'
2. Edit 'config.json' with your settings:
   - Camera settings
   - Azure OpenAI credentials (if using AI metadata extraction)
   - Tesseract path (if using OCR)
3. Run 'SheetMusicScanner.exe'

## Documentation

See README.md and the user-docs folder for complete documentation.

## First Time Setup

### Required:
- A webcam or USB camera

### Optional:
- Tesseract OCR for text extraction
  Download: https://github.com/UB-Mannheim/tesseract/wiki
  
- Azure OpenAI API key for AI metadata extraction
  See user-docs/CATALOG_QUICK_START.md for setup

## Support

For detailed instructions, see README.md
For configuration help, see user-docs/SETTINGS_GUIDE.md
"@

Set-Content -Path "$distDir\START_HERE.txt" -Value $startupReadme

# Verify the build was successful
if (Test-Path "$distDir\SheetMusicScanner.exe") {
    Write-Host "`nBuild complete!" -ForegroundColor Green
    Write-Host "`nDistribution package location:" -ForegroundColor Cyan
    Write-Host "  $((Resolve-Path $distDir).Path)" -ForegroundColor White
    Write-Host "`nExecutable location:" -ForegroundColor Cyan
    Write-Host "  $((Resolve-Path "$distDir\SheetMusicScanner.exe").Path)" -ForegroundColor White
    Write-Host "`nTo distribute, zip the entire 'SheetMusicScanner' folder." -ForegroundColor Yellow
} else {
    Write-Host "`nBuild failed - executable not created!" -ForegroundColor Red
    Write-Host "Check the error messages above for details." -ForegroundColor Yellow
    Write-Host "`nCommon issues:" -ForegroundColor Cyan
    Write-Host "  1. Missing dependencies - run: pip install -r requirements.txt" -ForegroundColor White
    Write-Host "  2. PyInstaller errors - check the build output above" -ForegroundColor White
    Write-Host "  3. Import errors - some modules may not be found" -ForegroundColor White
    exit 1
}
Write-Host ""
