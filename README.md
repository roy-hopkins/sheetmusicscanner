# Sheet Music Scanner

A Python application for bulk scanning sheet music using a webcam. The application automatically detects page edges, corrects perspective distortion, and combines multiple pages into a single PDF document.

## Features

- **🎯 Improved Edge Detection**: Smart boundary detection finds actual page edges (not content) and handles frayed/folded corners - see [IMPROVED_EDGE_DETECTION.md](IMPROVED_EDGE_DETECTION.md)
- **Real-time Edge Detection**: Automatically detects the edges of sheet music pages using computer vision
- **Perspective Correction**: Corrects skew and perspective distortion for perfectly aligned scans
- **Auto-Rotation**: Automatically rotates landscape pages to portrait orientation
- **Advanced Image Processing**: Denoise, contrast enhancement, white balance, brightness adjustment, and sharpening
- **Monochrome Conversion**: Convert to pure black & white for 90%+ smaller file sizes (perfect for sheet music)
- **Adjustable Settings**: Fine-tune image processing parameters with an intuitive dialog
- **Live Preview**: See detected edges in real-time before capturing
- **Page Management**: Review, delete, and reorder captured pages
- **PDF Generation**: Combine all scanned pages into a single high-quality PDF document
- **Text Extraction (OCR)**: Extract text using Tesseract, EasyOCR, or Azure AI Vision - choose the best engine for your needs
- **🤖 AI-Powered Automatic Metadata Extraction**: When you scan the first page, AI automatically extracts title, composer, arranger, instrument, and style
- **📝 Interactive Metadata Editing**: Review and edit AI-extracted metadata directly in the UI before saving
- **📁 Smart Filename Suggestions**: Automatically suggests filenames in "Title - Instrument" format based on metadata
- **📚 Automatic Catalog Generation**: Maintains a searchable catalog (Markdown + CSV) of your entire sheet music library
- **High Resolution**: Automatically detects and uses maximum camera resolution
- **Customizable Settings**: Adjust camera settings, edge detection parameters, and output quality
- **User-Friendly GUI**: Easy-to-use graphical interface built with Tkinter

## Requirements

- Python 3.7 or higher
- Webcam (built-in or external)
- Windows/Linux/macOS

## Installation

1. Clone or download this repository:
```bash
git clone <repository-url>
cd SheetMusicCatalogue
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Install OCR for text extraction - Choose ONE of the following:

   **Option 1: Tesseract OCR** (Good accuracy, easy setup)
   - **Windows**: Download and install from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`
   - Install Python library: `pip install pytesseract`
   
   **Option 2: EasyOCR** (Better accuracy - Linux/Mac only)
   - Install: `pip install easyocr`
   - Models download automatically on first use (~100MB)
   - ⚠️ **Windows users**: EasyOCR requires C++ build tools. Use Tesseract or Azure instead.
   
   **Option 3: Azure Computer Vision** (Best accuracy, requires Azure account)
   - Install: `pip install requests` (you likely have this already)
   - Create Azure Computer Vision resource (free tier available)
   - Set environment variables: `AZURE_VISION_ENDPOINT` and `AZURE_VISION_KEY`
   
   📖 **For detailed installation instructions, see**: [docs/ocr_installation.md](docs/ocr_installation.md)

## Usage

### Quick Start

1. Run the application:
```bash
python sheet_music_scanner.py
```

2. Click "Start Scanning" to activate the webcam

3. Position your sheet music page under the camera until the edges are detected (shown in green)

4. Press **Space** or click "Capture Page" to scan the page

5. Repeat for additional pages

6. When finished, press **Ctrl+S** or click "Save PDF" to generate your PDF document

7. (Optional) Click "Extract Text from First Page" to use OCR on the first captured page

### Keyboard Shortcuts

- **Space**: Capture current page
- **Ctrl+S**: Save PDF
- **Escape**: Stop scanning
- **Delete**: Delete selected page

### Text Extraction (OCR)

The application supports **three OCR engines** for extracting text from sheet music:

**🔧 Selecting OCR Engine:**
1. Click the **"OCR Settings"** button in the main window
2. Choose your preferred engine:
   - **Tesseract**: Good accuracy, fast, local processing
   - **EasyOCR**: Better accuracy, deep learning, local processing (recommended)
   - **Azure AI Vision**: Best accuracy, cloud-based, requires Azure account
3. Click "Test" to verify your setup
4. Click "Apply" to save your choice

**📄 Extracting Text:**
1. Capture at least one page
2. Click "Extract Text from First Page" button in the right panel
3. The extracted text will appear in a new window
4. You can copy the text to clipboard or save it to a file

**✨ OCR works best with:**
- Clear, high-contrast text (titles, composer names, lyrics)
- Printed text (not handwritten)
- Good quality scans with proper lighting
- Background whitening enabled (removes brown/yellow tint)
- Monochrome conversion for cleaner text

**📊 OCR Engine Comparison:**
| Engine | Accuracy | Speed | Setup | Cost |
|--------|----------|-------|-------|------|
| Tesseract | Good | Fast | Easy | Free |
| EasyOCR | Very Good | Moderate | Easy | Free |
| Azure | Excellent | Fast | Moderate | Free tier available |

**🎵 Best For:**
- Song titles and composer names
- Performance instructions (Allegro, Andante, etc.)
- Lyrics and vocal text
- Publisher information and edition details

**ℹ️ Note**: OCR extracts text from the top region only (metadata area above first staff line). Musical notation itself is not extracted.

📖 **For detailed OCR information, see**:
- [OCR Engines Documentation](docs/ocr_engines.md)
- [OCR Installation Guide](docs/ocr_installation.md)

### 🤖 AI-Powered Automatic Metadata Extraction

The application features **intelligent, automatic metadata extraction** that happens as soon as you scan the first page, with an interactive UI for reviewing and editing.

**✨ How It Works:**
1. **Scan first page** → AI automatically extracts metadata (2-3 seconds)
2. **Review in UI** → Five editable fields show extracted information:
   - **Title**: Song/piece name
   - **Composer**: Original composer
   - **Arranger**: Who arranged it
   - **Instrument**: What instrument this part is for
   - **Style**: Musical style (Swing, Cha Cha, Ballad, Tango, etc.)
3. **Edit if needed** → All fields are editable in the UI
4. **Scan remaining pages** → Metadata stays populated
5. **Save PDF** → Filename suggested, catalog auto-updated

**🎯 Workflow Example:**
```
1. Scan Page 1 → 🤖 AI analyzes automatically
2. UI shows:
   Title:      Skyliner
   Composer:   Charlie Barnet
   Arranger:   Billy Moore Jnr
   Instrument: Piano Conductor
   Style:      Swing
   ✅ Confidence: HIGH

3. Review/edit if needed (usually perfect!)
4. Scan remaining pages
5. Save → Catalog updated automatically
```

**🔧 Quick Setup (OpenAI - Recommended):**
1. Get API key from https://platform.openai.com/api-keys
2. Set environment variable (Windows PowerShell):
   ```powershell
   [System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key-here', 'User')
   ```
3. Restart PowerShell/Terminal
4. Scan your first sheet - metadata extracts automatically!

**💰 Cost**: About **$0.0001 per sheet** (scanning 1000 sheets costs ~$0.10)

**📚 Catalog Files** (in your output directory):

`catalog.md` (Markdown table):
```markdown
| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
| In the Mood | Joe Garland | Jerry Gray | 1st Alto Saxophone | Swing |
```

`catalog.csv` (Import into Excel/Sheets):
```csv
Title,Composer,Arranger,Instrument,Style
Skyliner,Charlie Barnet,Billy Moore Jnr,Piano Conductor,Swing
In the Mood,Joe Garland,Jerry Gray,1st Alto Saxophone,Swing
```

**🎯 Benefits:**
- ✅ Automatic extraction on first page scan
- ✅ Interactive UI for reviewing/editing metadata
- ✅ Consistent, professional naming
- ✅ Searchable catalog of entire library
- ✅ Track composers, arrangers, styles, instruments
- ✅ Sort/filter by any field in Excel

**📖 For complete guides, see**: 
- [Automatic Metadata Workflow](docs/automatic_metadata_workflow.md) - **Start here!**
- [LLM Quick Start (5 minutes)](docs/llm_quick_start.md)
- [Complete LLM Documentation](docs/llm_metadata_extraction.md)

**Supported LLM Providers:**
- OpenAI (GPT-4o-mini) - Recommended
- Anthropic (Claude 3 Haiku)
- Azure OpenAI (Your deployed model)

**Note**: If no LLM is configured, falls back to basic heuristic extraction (lower accuracy).

### Setting Up Your Scanning Station

For best results:

1. **Camera Position**: Mount your webcam directly above the scanning surface, pointing straight down
2. **Lighting**: Use even, diffused lighting to avoid shadows and glare
3. **Background**: Use a contrasting background color (dark surface for white paper works well)
4. **Distance**: Position the camera so the full page fits in view with some margin around the edges

## Configuration

The application can be customized by editing `config.json`:

### Camera Settings
```json
{
  "camera_index": 0,              // Camera device index (0 for default)
  "camera_resolution": {
    "width": 1920,                // Camera resolution width
    "height": 1080                // Camera resolution height
  }
}
```

### Edge Detection Settings
```json
{
  "edge_detection": {
    "canny_threshold1": 50,       // Lower threshold for edge detection
    "canny_threshold2": 150,      // Upper threshold for edge detection
    "min_contour_area": 50000,    // Minimum area to detect as a page
    "epsilon_factor": 0.02        // Contour approximation accuracy
  }
}
```

### Image Processing Settings
```json
{
  "image_processing": {
    "target_width": 2480,         // Output width (A4 at 300 DPI)
    "target_height": 3508,        // Output height (A4 at 300 DPI)
    "apply_adaptive_threshold": false,  // B&W conversion
    "enhance_contrast": true,     // Enhance image contrast
    "denoise_strength": 5,        // Noise reduction (0-20, 0=off)
    "contrast_clip_limit": 2.0,   // CLAHE contrast limit (1.0-4.0)
    "white_balance_auto": true,   // Auto white balance correction
    "brightness_adjustment": 0,   // Brightness (-100 to +100)
    "sharpness": 0                // Sharpening strength (0-10)
  }
}
```

#### Adjusting Image Processing Settings

You can adjust these settings using the **Image Settings** button in the main window:

- **Denoise Strength (0-20)**: Reduces image noise and grain
  - 0 = No denoising
  - 5 = Light denoising (recommended for most scans)
  - 10-15 = Medium denoising (for noisy cameras)
  - 20 = Strong denoising (may blur fine details)

- **Contrast Enhancement**: Enhances differences between light and dark areas
  - Uses CLAHE (Contrast Limited Adaptive Histogram Equalization)
  - Clip Limit controls the strength (1.0-4.0)

- **Auto White Balance**: Corrects color temperature
  - Removes color casts from lighting
  - Makes white paper appear neutral white

- **Brightness Adjustment (-100 to +100)**: Overall image brightness
  - Negative values darken the image
  - Positive values brighten the image
  - Use for under/over-exposed scans

- **Sharpness (0-10)**: Enhances edges and fine details
  - 0 = No sharpening
  - 3-5 = Light sharpening (recommended)
  - 10 = Maximum sharpening (may create artifacts)

- **Monochrome Conversion**: Convert to pure black & white
  - Perfect for sheet music (naturally monochrome content)
  - 90%+ file size reduction
  - Cleaner appearance with no paper texture or color variations
  - Threshold (0-255): Controls the B&W cutoff point
    - Lower values (150-180): More black (darker appearance)
    - Default (200): Balanced for most sheet music
    - Higher values (220-240): More white (lighter appearance)

**Tips**:
- **For sheet music**: Enable monochrome conversion for best results
- Start with default settings and adjust only if needed
- Too much denoising can blur text
- Too much sharpening can create halos around edges
- Adjust brightness if your lighting is too dim or too bright
- Monochrome mode skips white balance (not needed for B&W)

### Output Settings
```json
{
  "output": {
    "default_output_dir": "scanned_sheets",  // Output directory
    "image_format": "jpg",        // Temporary image format
    "pdf_quality": 95,            // PDF image quality (0-100)
    "pdf_compression": true       // Enable PDF compression
  }
}
```

## Troubleshooting

### Camera Not Detected
- Make sure your webcam is connected and not being used by another application
- Try changing the `camera_index` in `config.json` (try 0, 1, 2, etc.)
- Check camera permissions in your operating system settings

### Edge Detection Not Working
- Ensure good lighting conditions
- Use a contrasting background
- Adjust `canny_threshold1` and `canny_threshold2` values in config
- Increase `min_contour_area` if detecting too many false positives
- Decrease `min_contour_area` if not detecting pages

### Poor Scan Quality
- Increase camera resolution in config
- Adjust `target_width` and `target_height` for higher output resolution
- Use the **Image Settings** button to adjust:
  - Denoise strength for noisy images
  - Contrast enhancement for better readability
  - White balance to correct color casts
  - Brightness for under/over-exposed scans
  - Sharpness to enhance text clarity
- Increase `pdf_quality` for better PDF output (at cost of file size)
- Ensure good, even lighting without shadows or glare

### Performance Issues
- Lower the camera resolution
- Close other applications using the camera
- Reduce the target output resolution

## Project Structure

```
SheetMusicCatalogue/
├── sheet_music_scanner.py    # Main application with GUI
├── webcam_capture.py          # Webcam handling module
├── image_processor.py         # Edge detection and image processing
├── page_manager.py            # Page storage and organization
├── pdf_generator.py           # PDF creation module
├── config.json                # Configuration file
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Technical Details

### Image Processing Pipeline

1. **Capture**: Frame is captured from webcam
2. **Preprocessing**: Convert to grayscale and apply Gaussian blur
3. **Edge Detection**: Use Canny edge detection to find edges
4. **Contour Detection**: Find contours and identify the largest quadrilateral
5. **Perspective Transform**: Apply perspective correction to create a straight-on view
6. **Enhancement**: Apply contrast enhancement and optional adaptive thresholding
7. **Storage**: Save processed image for PDF generation

### Edge Detection Algorithm

The application uses a multi-step process:
- Canny edge detection for robust edge finding
- Morphological operations to close gaps
- Contour detection and filtering by area
- Polygon approximation to find quadrilaterals
- Corner ordering for consistent perspective transform

## Tips for Best Results

1. **Consistency**: Keep the same camera position throughout a scanning session
2. **Page Alignment**: Place pages in roughly the same position for faster detection
3. **Lighting**: Avoid shadows falling across the page
4. **Focus**: Ensure your camera auto-focuses or is properly focused
5. **Preview**: Always check the preview to ensure edges are detected before capturing
6. **Review**: Use the preview function to verify scans before saving to PDF

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## License

This project is provided as-is for educational and personal use.

## Acknowledgments

- OpenCV for computer vision functionality
- Pillow for image processing
- ReportLab for PDF generation
