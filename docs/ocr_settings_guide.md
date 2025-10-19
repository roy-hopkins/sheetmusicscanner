# OCR Settings Quick Reference

## Accessing OCR Settings

1. Open Sheet Music Scanner application
2. Look for the **"OCR Settings"** button in the control panel (next to "Image Settings")
3. Click to open the OCR configuration dialog

## OCR Settings Dialog Layout

```
┌─────────────────────────────────────────────────────────┐
│                    OCR Settings                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  About OCR Engines                                      │
│  ─────────────────────────────────────────────────     │
│  Choose the OCR engine to use for text extraction      │
│  from sheet music. Different engines have different     │
│  accuracy levels and requirements.                      │
│                                                         │
│  Select OCR Engine                                      │
│  ─────────────────────────────────────────────────     │
│                                                         │
│  ○ Tesseract OCR (Local)                               │
│     • Free and open-source OCR engine                   │
│     • Runs locally on your computer                     │
│     • Good for basic text extraction                    │
│     • Requires Tesseract installation                   │
│                                                         │
│  ○ EasyOCR (Deep Learning)                             │
│     • Deep learning-based OCR (more accurate)          │
│     • Runs locally on your computer                     │
│     • Better for decorative fonts in sheet music       │
│     • Requires: pip install easyocr                     │
│     • Downloads models on first use (~100MB)           │
│                                                         │
│  ○ Azure AI Vision (Cloud)                             │
│     • Microsoft Azure cloud-based OCR (most accurate)  │
│     • Best accuracy for complex fonts                   │
│     • Requires Azure subscription and API keys         │
│     • Requires: pip install azure-ai-vision             │
│     • Set environment variables:                        │
│       - AZURE_VISION_ENDPOINT                          │
│       - AZURE_VISION_KEY                               │
│                                                         │
│  Tesseract Path (Optional)                             │
│  ─────────────────────────────────────────────────     │
│  Custom Tesseract executable path:                      │
│  [____________________________________] [Browse...]     │
│  Leave empty to use system default                      │
│                                                         │
│  [Apply]  [Test]  [Cancel]                             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Button Functions

### Apply
- Saves your OCR engine selection
- Updates configuration file
- Reinitializes OCR with new engine
- Shows success message with installation reminders

### Test
- Tests the selected OCR engine
- Verifies libraries are installed
- Checks environment variables (for Azure)
- Shows success/error message
- **Use this before applying** to verify setup

### Cancel
- Closes dialog without saving changes
- Current engine remains active

### Browse (Tesseract Path)
- Opens file browser
- Select custom Tesseract executable
- Only needed if Tesseract not in system PATH
- Optional for most users

## Quick Selection Guide

### Choose Tesseract if:
- ✓ You want simple setup
- ✓ You need fast processing
- ✓ You're processing simple fonts
- ✓ You want offline processing
- ✓ You're just testing OCR

### Choose EasyOCR if:
- ✓ You want better accuracy
- ✓ You have decorative fonts (common in sheet music)
- ✓ You want offline processing
- ✓ You have adequate RAM (2GB+)
- ✓ You don't mind slower processing
- ✓ **Recommended for most users**

### Choose Azure AI Vision if:
- ✓ You need best possible accuracy
- ✓ You have Azure subscription
- ✓ You can accept API costs (free tier available)
- ✓ You have reliable internet connection
- ✓ You're processing professional/historical documents
- ✓ Speed is important (fast cloud processing)

## Configuration File

Your selection is saved in `config.json`:

```json
{
  "ocr": {
    "ocr_engine": "easyocr",  // Your selected engine
    "tesseract_path": ""      // Optional custom path
  }
}
```

## Testing Your Setup

### Option 1: Use Test Button
1. Open "OCR Settings"
2. Select an engine
3. Click "Test"
4. Check for success message

### Option 2: Use Comparison Script
```bash
python test_ocr_comparison.py
```

This will:
- Test all three engines
- Compare accuracy and speed
- Generate comparison report
- Provide recommendations

## Troubleshooting Quick Tips

### Tesseract Not Found
```
Problem: "Tesseract is not installed"
Solution: Install Tesseract from GitHub, or specify path
```

### EasyOCR Not Working
```
Problem: "No module named 'easyocr'"
Solution: pip install easyocr
```

### Azure Authentication Failed
```
Problem: "Environment variables not set"
Solution: Set AZURE_VISION_ENDPOINT and AZURE_VISION_KEY
         Restart application after setting
```

### Out of Memory (EasyOCR)
```
Problem: "Out of memory"
Solution: Close other applications
         EasyOCR uses ~2GB RAM
```

## Environment Variables for Azure

### Windows (Permanent)
1. Press `Win + R`
2. Type `sysdm.cpl`
3. Advanced → Environment Variables
4. Add:
   - `AZURE_VISION_ENDPOINT` = Your endpoint URL
   - `AZURE_VISION_KEY` = Your API key

### Windows PowerShell (Temporary)
```powershell
$env:AZURE_VISION_ENDPOINT = "https://your-resource.cognitiveservices.azure.com/"
$env:AZURE_VISION_KEY = "your-api-key-here"
```

### Linux/Mac
Add to `~/.bashrc`:
```bash
export AZURE_VISION_ENDPOINT="https://your-resource.cognitiveservices.azure.com/"
export AZURE_VISION_KEY="your-api-key-here"
```

## Next Steps After Configuration

1. **Capture a page** in the main application
2. Click **"Extract Text from First Page"**
3. Review the extracted text
4. Compare results with different engines
5. Choose the engine that works best for your sheet music

## Documentation Links

- **Detailed Engine Info**: `docs/ocr_engines.md`
- **Installation Guide**: `docs/ocr_installation.md`
- **Implementation Details**: `docs/ocr_multi_engine_summary.md`

## Tips for Best OCR Results

1. **Image Processing**:
   - Enable "Background Whitening" to remove brown/yellow tint
   - Use "Monochrome Conversion" for cleaner text
   - Adjust contrast if needed

2. **Lighting**:
   - Even, diffused lighting
   - No shadows or glare
   - High resolution (300+ DPI)

3. **Engine Selection**:
   - Test multiple engines on your specific sheet music
   - Different fonts may work better with different engines
   - Use comparison script to evaluate

4. **Text Region**:
   - OCR extracts top region only (titles, composer, etc.)
   - Make sure text is in focus
   - Clean, high-contrast scans work best
