# Sheet Music Scanner

A fast and efficient desktop application for digitizing your entire sheet music library. Scan single or multi-page scores from any webcam, auto-correct perspective, extract metadata (title, composer, instrument, etc.) with OCR/AI, and export a well-organized, high-quality PDF—optimized for bulk workflows.

---

## Table of Contents
- [Sheet Music Scanner](#sheet-music-scanner)
  - [Table of Contents](#table-of-contents)
  - [Features](#features)
  - [Requirements](#requirements)
  - [Installation](#installation)
  - [Quick Start](#quick-start)
  - [How to Use](#how-to-use)
  - [Bulk Scanning Tips](#bulk-scanning-tips)
  - [Text Extraction (OCR)](#text-extraction-ocr)
  - [AI-Powered Metadata Extraction](#ai-powered-metadata-extraction)
  - [Configuration](#configuration)
  - [Troubleshooting](#troubleshooting)
  - [Project Structure](#project-structure)
  - [Contributing](#contributing)
  - [License](#license)

---

## Features
- **Real-time Edge Detection** with live camera preview
- **Manual Corner Adjustment** for precise cropping
- **Perspective Correction** for perfectly aligned scans
- **Image Processing**: Contrast, brightness, sharpness, denoise, white balance
- **Monochrome Conversion** for smaller file sizes
- **OCR Support**: Tesseract, EasyOCR, Azure AI Vision
- **AI Metadata Extraction**: Title, Composer, Arranger, Instrument, Style
- **Smart Organization**: Auto filenames and instrument-based folders
- **PDF Generation**: Combine pages into a single high-quality PDF
- **Bulk Workflow**: Optimized for large collections

---

## Requirements
- Python 3.8+
- Webcam or USB camera
- (Optional) Tesseract OCR or EasyOCR
- (Optional) Azure/OpenAI API key for metadata extraction

---

## Installation
```bash
git clone <repository-url>
cd SheetMusicCatalogue
pip install -r requirements.txt
cp config.example.json config.json
```
Edit `config.json` for your camera and OCR settings.

---

## Quick Start
```bash
python sheet_music_scanner.py
```
1. Click **Start Camera**
2. Position sheet music under the camera
3. Capture pages (Space key or button)
4. Save as PDF or export images

**Alternative**: Drag and drop a JPG or PDF file onto the live camera preview to process an existing file with edge detection.

---

## How to Use
- **Drag & Drop Files**: Drop JPG/PDF files onto the camera preview to process them with edge detection
- **Adjust Edges**: Drag red corner handles or click Refresh Edges
- **Preview Pages**: Zoom/pan with mouse wheel and drag
- **Keyboard Shortcuts**:
  - Space: Capture page
  - Ctrl+S: Save PDF
  - Delete: Remove page
  - Click "Detect Edges" to return to camera mode after dropping a file

---

## Bulk Scanning Tips
- Good lighting and stable camera mount
- Configure image settings once
- Use **Save & Clear All Pages** between pieces

---

## Text Extraction (OCR)
Supports Tesseract, EasyOCR, and Azure AI Vision.
- Configure in **OCR Settings**
- Extract text from first page for titles and metadata

---

## AI-Powered Metadata Extraction
- Automatically extracts metadata from the first page
- Editable fields: Title, Composer, Arranger, Instrument, Style
- Saves catalog in Markdown and CSV formats

---

## Configuration
Edit `config.json`:
```json
{
  "camera_index": 0,
  "camera_width": 1920,
  "camera_height": 1080,
  "ocr_engine": "tesseract",
  "output_format": "jpg"
}
```
See `user-docs/SETTINGS_GUIDE.md` for details.

---

## Troubleshooting
- **Camera not detected**: Check permissions and `camera_index`
- **Edge detection issues**: Improve lighting, use contrasting background
- **Poor image quality**: Adjust brightness, contrast, sharpness

---

## Project Structure
```
SheetMusicCatalogue/
├── sheet_music_scanner.py    # Main application
├── config.json               # Configuration
├── requirements.txt          # Dependencies
├── src/                      # Source modules
├── user-docs/                # User guides
├── dev-docs/                 # Developer docs
├── tests/                    # Test files
└── scanned_sheets/           # Output directory
```

---

## Contributing
Contributions welcome! See `dev-docs/` for guidelines.

---

## License
See LICENSE file for details.
