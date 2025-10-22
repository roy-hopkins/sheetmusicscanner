@echo off
REM Build Script for Sheet Music Scanner
REM Creates a standalone Windows executable

echo Building Sheet Music Scanner...
echo.

REM Install PyInstaller if needed
echo Checking for PyInstaller...
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Clean previous builds
echo.
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist SheetMusicScanner.spec del /q SheetMusicScanner.spec

REM Build the executable
echo.
echo Building executable...
pyinstaller --onedir ^
    --windowed ^
    --name "SheetMusicScanner" ^
    --add-data "src;src" ^
    --add-data "config.example.json;." ^
    --hidden-import cv2 ^
    --hidden-import PIL ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import numpy ^
    --hidden-import tkinter ^
    --hidden-import tkinter.ttk ^
    --hidden-import tkinter.messagebox ^
    --hidden-import tkinter.filedialog ^
    --hidden-import tkinter.simpledialog ^
    --collect-submodules azure ^
    --collect-submodules openai ^
    --collect-all cv2 ^
    --noconfirm ^
    sheet_music_scanner.py

if %errorlevel% neq 0 (
    echo.
    echo Build failed!
    pause
    exit /b 1
)

REM Copy documentation
echo.
echo Copying documentation...
copy README.md dist\SheetMusicScanner\
xcopy /E /I /Y user-docs dist\SheetMusicScanner\user-docs

REM Create startup readme
echo.
echo Creating user guide...
(
echo # Sheet Music Scanner
echo.
echo ## Quick Start
echo.
echo 1. Copy 'config.example.json' to 'config.json'
echo 2. Edit 'config.json' with your settings
echo 3. Run 'SheetMusicScanner.exe'
echo.
echo ## Documentation
echo.
echo See README.md and the user-docs folder for complete documentation.
echo.
echo ## First Time Setup
echo.
echo Required: A webcam or USB camera
echo.
echo Optional:
echo - Tesseract OCR for text extraction
echo - Azure OpenAI API key for AI metadata extraction
echo.
echo See README.md for detailed instructions.
) > dist\SheetMusicScanner\START_HERE.txt

echo.
echo Build complete!
echo.
echo Distribution package: dist\SheetMusicScanner\
echo Executable: dist\SheetMusicScanner\SheetMusicScanner.exe
echo.
echo To distribute, zip the entire SheetMusicScanner folder.
echo.
pause
