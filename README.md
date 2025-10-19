# Sheet Music Scanner

A Python application for bulk scanning sheet music using a webcam. The application automatically detects page edges, corrects perspective distortion, and combines multiple pages into a single PDF document.

## Features

- **Real-time Edge Detection**: Automatically detects the edges of sheet music pages using computer vision
- **Perspective Correction**: Corrects skew and perspective distortion for perfectly aligned scans
- **Auto-Rotation**: Automatically rotates landscape pages to portrait orientation
- **Live Preview**: See detected edges in real-time before capturing
- **Page Management**: Review, delete, and reorder captured pages
- **PDF Generation**: Combine all scanned pages into a single high-quality PDF document
- **Text Extraction (OCR)**: Extract text from the first page using Tesseract OCR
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

3. (Optional) Install Tesseract OCR for text extraction:
   - **Windows**: Download and install from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`
   
   After installation, if Tesseract is not in your PATH, add the path to `config.json`:
   ```json
   "ocr": {
     "tesseract_path": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
   }
   ```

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

If you have Tesseract OCR installed, you can extract text from your scanned pages:

1. Capture at least one page
2. Click "Extract Text from First Page" button in the right panel
3. The extracted text will appear in a new window
4. You can copy the text to clipboard or save it to a file

**Note**: OCR works best with:
- Clear, high-contrast text (titles, composer names, lyrics)
- Printed text (not handwritten)
- Good quality scans with proper lighting

OCR may not work well with musical notation itself, but is excellent for extracting metadata like:
- Song titles
- Composer names
- Lyrics
- Performance notes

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
    "enhance_contrast": true      // Enhance image contrast
  }
}
```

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
- Enable `enhance_contrast` for better readability
- Increase `pdf_quality` for better PDF output (at cost of file size)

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
