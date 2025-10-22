# OCR Feature - Quick Setup Guide

## What You Need

1. **Python package** (already installed): `pytesseract`
2. **Tesseract OCR engine**: Needs to be installed separately

## Installation Steps

### Windows

1. Download the Tesseract installer:
   - Go to: https://github.com/UB-Mannheim/tesseract/wiki
   - Download the latest Windows installer (e.g., `tesseract-ocr-w64-setup-x.x.x.exe`)

2. Run the installer:
   - Use default installation location: `C:\Program Files\Tesseract-OCR`
   - Check "Additional language data" if you need non-English languages
   - Complete the installation

3. Configure the application:
   
   **Option A**: Add Tesseract to your PATH (system-wide)
   - Search "Environment Variables" in Windows
   - Edit "Path" system variable
   - Add: `C:\Program Files\Tesseract-OCR`
   
   **Option B**: Configure in config.json (application-specific)
   - Open `config.json`
   - Add/update the OCR section:
   ```json
   "ocr": {
     "tesseract_path": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
   }
   ```
   Note: Use double backslashes in JSON!

4. Verify installation:
   ```bash
   python check_tesseract.py
   ```

5. Restart the Sheet Music Scanner application

### Linux

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

### macOS

```bash
brew install tesseract
```

## Using OCR

1. **Capture pages** as normal using the scanner
2. Click **"Extract Text from First Page"** button
3. Wait for OCR processing (may take a few seconds)
4. View extracted text in the popup window
5. **Copy to clipboard** or **Save to file**

## Tips for Best Results

### What OCR Works Well For:
- ✓ Song titles
- ✓ Composer names
- ✓ Lyrics and text annotations
- ✓ Performance instructions (tempo, dynamics)
- ✓ Copyright information

### What OCR Doesn't Work Well For:
- ✗ Musical notation (notes, clefs, etc.)
- ✗ Handwritten text
- ✗ Very small or stylized fonts
- ✗ Text with heavy shadows or poor lighting

### Improving OCR Accuracy:
1. Use good lighting when scanning
2. Ensure pages are flat and in focus
3. Use higher camera resolution (already configured!)
4. Make sure detected edges are accurate before capturing

## Troubleshooting

### "OCR not available" message in the UI

**Problem**: Tesseract is not installed or not found

**Solutions**:
1. Check if Tesseract is installed: `python check_tesseract.py`
2. Verify the path in config.json
3. Make sure pytesseract is installed: `pip install pytesseract`

### "tesseract is not installed or it's not in your PATH"

**Problem**: Application can't find Tesseract executable

**Solutions**:
1. Add Tesseract to PATH (see installation steps above)
2. OR specify full path in config.json

### Poor OCR Results

**Problem**: Extracted text is garbled or incomplete

**Solutions**:
1. Rescan with better lighting
2. Ensure page is flat and edges are detected correctly
3. Try rescanning at higher resolution
4. Check that the first page has readable printed text

## Testing OCR

To quickly test if OCR is working:

```bash
python check_tesseract.py
```

Expected output:
```
✓ pytesseract Python package is installed
✓ Tesseract OCR engine is installed (version X.X.X)
  Tesseract path: C:\Program Files\Tesseract-OCR\tesseract.exe
✓ Available OCR languages: eng, ...

✅ OCR is ready to use!
```

## Additional Languages

By default, Tesseract includes English. To add more languages:

1. During installation, select "Additional language data"
2. OR download language files from: https://github.com/tesseract-ocr/tessdata
3. Place `.traineddata` files in: `C:\Program Files\Tesseract-OCR\tessdata\`
4. Available languages include: deu (German), fra (French), spa (Spanish), ita (Italian), etc.
