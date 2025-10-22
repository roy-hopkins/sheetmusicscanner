# Drag and Drop File Processing Guide

## Overview
The Sheet Music Scanner now supports drag-and-drop functionality, allowing you to process existing image files and PDFs with the same edge detection and processing features used for live camera scanning.

## Supported File Types
- **Images**: JPG, JPEG, PNG, BMP, TIFF, TIF
- **PDFs**: First page will be extracted and processed

## How to Use

### 1. Drop a File
Simply drag a JPG or PDF file from your file explorer and drop it onto the **Live Camera Feed** window.

### 2. Edge Detection
Once dropped, the file will be:
- Displayed in the preview window
- Automatically processed with edge detection
- Ready for corner adjustment (just like a camera image)

### 3. Adjust and Capture
- **Drag corners** to adjust the detected edges
- Press **Space** or click **Capture Page** to save the page
- The processed page will be added to your PDF

### 4. Return to Camera
Click the **Detect Edges** button to:
- Clear the dropped file
- Return to live camera mode
- Resume normal camera scanning

## Use Cases

### Rescanning Existing PDFs
If you have PDFs that need to be cropped or straightened:
1. Drop the PDF onto the preview
2. Adjust the corners to select the sheet music area
3. Capture to create a properly cropped version

### Processing Photos
If you've taken photos with a phone or camera:
1. Drop the JPG onto the preview
2. Use edge detection to automatically find the sheet music
3. Adjust corners if needed
4. Capture to add to your PDF collection

### Batch Processing with Camera
Mix dropped files with live camera scanning:
1. Scan pages with the camera
2. Drop an existing file to include it
3. Continue scanning with the camera
4. Save everything as one PDF

## Tips

### Image Quality
- Higher resolution images produce better results
- Good lighting in the original photo helps edge detection
- Clear contrast between paper and background improves accuracy

### PDF Processing
- PDFs are converted to 200 DPI images for processing
- Only the first page is extracted from multi-page PDFs
- For multi-page PDFs, drop each page separately if needed

### Keyboard Shortcuts
- **Space**: Capture the current frame (dropped file or camera)
- **Ctrl+S**: Save and clear all pages
- **Delete**: Remove selected page from list

## Troubleshooting

### File Won't Load
- Check that the file extension is supported (.jpg, .jpeg, .png, .bmp, .tiff, .tif, .pdf)
- Ensure the file isn't corrupted
- Try opening the file in another program first

### Edge Detection Fails
- Click **Detect Edges** button to force a new detection
- Manually drag corners to the correct positions
- Improve contrast in the source image using an image editor

### PDF Loading Error
If you get an error about missing dependencies:
```
pip install pdf2image
```

You also need Poppler for Windows:
- Download from: https://github.com/oschwartz10612/poppler-windows/releases
- Extract and add the `bin` folder to your system PATH

### Can't Return to Camera
If stuck in dropped file mode:
1. Click the **Detect Edges** button
2. If that doesn't work, restart the application
3. Camera should start automatically on launch

## Requirements

### Python Packages
- `tkinterdnd2` - Enables drag and drop functionality
- `pdf2image` - Converts PDF pages to images

These are included in `requirements.txt`.

### System Requirements (for PDF support)
- **Windows**: Install Poppler (see troubleshooting above)
- **macOS**: `brew install poppler`
- **Linux**: `sudo apt-get install poppler-utils`

## Notes

- Dropped files are processed in memory - original files are not modified
- Multiple file drops will replace the previous file
- Camera feed is paused while viewing a dropped file
- All captured pages (camera or dropped) are treated equally in the final PDF
