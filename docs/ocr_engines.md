# Multiple OCR Engine Support

## Overview
The Sheet Music Scanner now supports three different OCR (Optical Character Recognition) engines for extracting text from sheet music. Each engine has different strengths, accuracy levels, and requirements.

## Available OCR Engines

### 1. Tesseract OCR (Default)
**Type:** Local, Open-Source  
**Accuracy:** Good  
**Speed:** Fast  

**Pros:**
- Free and open-source
- Runs entirely on your computer (no internet required)
- Fast processing
- No API keys or subscriptions needed

**Cons:**
- Less accurate with decorative fonts
- May struggle with artistic typography common in sheet music titles

**Installation:**
1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install Tesseract on your system
3. The scanner will detect it automatically, or you can specify the path in OCR Settings

**Python Requirements:**
```bash
pip install pytesseract
```

### 2. EasyOCR (Recommended for Best Local Results)
**Type:** Local, Deep Learning  
**Accuracy:** Very Good  
**Speed:** Moderate  

**Pros:**
- Deep learning-based (more accurate than Tesseract)
- Runs entirely on your computer (no internet required)
- Better with decorative and artistic fonts
- GPU acceleration support (optional)
- No API keys or subscriptions needed

**Cons:**
- Downloads ~100MB of models on first use
- Slower than Tesseract (especially without GPU)
- Higher memory usage
- May require C++ build tools on Windows (see installation notes)

**Installation:**

**⚠️ Windows Users: Read This First!**

EasyOCR has complex dependencies that may fail to build on Windows. Try these methods in order:

**Method 1: Pre-built wheels (Recommended)**
```bash
# Install with pre-built binaries (avoids compilation)
pip install --only-binary :all: easyocr
```

**Method 2: If Method 1 fails**
```bash
# Install dependencies separately with pre-built wheels
pip install torch torchvision
pip install opencv-python-headless
pip install Pillow scikit-image scipy
pip install easyocr
```

**Method 3: If you still get compilation errors**

EasyOCR requires Visual C++ build tools. Either:

A. **Use Tesseract or Azure instead** (simpler, avoids build issues)

B. **Install Visual Studio Build Tools** (if you really want EasyOCR):
   1. Download Visual Studio Build Tools: https://visualstudio.microsoft.com/downloads/
   2. Install "Desktop development with C++" workload
   3. Restart your computer
   4. Try Method 1 or Method 2 again

**Linux/Mac Installation:**
```bash
pip install easyocr
```

**First Use:**
- Models will be downloaded automatically (~100MB)
- Downloaded models are cached for future use
- GPU support optional (uses CPU by default)

### 3. Azure AI Vision (Best Accuracy)
**Type:** Cloud-based, Microsoft Azure  
**Accuracy:** Excellent  
**Speed:** Fast (depends on internet connection)  

**Pros:**
- State-of-the-art accuracy
- Excellent with decorative fonts and complex layouts
- Fast processing on Microsoft's servers
- Regular improvements and updates

**Cons:**
- Requires Azure subscription (free tier available)
- Requires internet connection
- API costs after free tier limits
- Requires API key configuration

**Installation:**

**⚠️ Important:** The Azure AI Vision SDK has installation issues. **We recommend using Tesseract instead for Windows users** - it's much simpler and works perfectly.

If you still want to try Azure, use the REST API approach (no special SDK needed):

1. Install only the standard Azure packages:
```bash
pip install azure-core requests
```

2. Create Azure Computer Vision resource:
   - Go to Azure Portal: https://portal.azure.com
   - Create a "Computer Vision" resource
   - Choose pricing tier (F0 is free tier)
   - Note your endpoint URL and API key

3. Set environment variables:
   - **Windows (PowerShell):**
     ```powershell
     $env:AZURE_VISION_ENDPOINT = "https://your-resource.cognitiveservices.azure.com/"
     $env:AZURE_VISION_KEY = "your-api-key-here"
     ```
   
   - **Windows (Command Prompt):**
     ```cmd
     set AZURE_VISION_ENDPOINT=https://your-resource.cognitiveservices.azure.com/
     set AZURE_VISION_KEY=your-api-key-here
     ```
   
   - **Linux/Mac:**
     ```bash
     export AZURE_VISION_ENDPOINT="https://your-resource.cognitiveservices.azure.com/"
     export AZURE_VISION_KEY="your-api-key-here"
     ```

4. For permanent environment variables (Windows):
   - Search "Environment Variables" in Windows
   - Add new System variables:
     - Name: `AZURE_VISION_ENDPOINT`, Value: your endpoint URL
     - Name: `AZURE_VISION_KEY`, Value: your API key

## Changing OCR Engines

### Via GUI
1. Click the **"OCR Settings"** button in the main application
2. Select your preferred OCR engine:
   - **Tesseract OCR (Local)** - Default, good accuracy
   - **EasyOCR (Deep Learning)** - Better accuracy, local processing
   - **Azure AI Vision (Cloud)** - Best accuracy, requires Azure
3. (Optional) Set custom Tesseract path if needed
4. Click **"Test"** to verify the engine is working
5. Click **"Apply"** to save your settings

### Testing Your Configuration
Use the **"Test"** button in OCR Settings to verify:
- The OCR engine is properly installed
- Required libraries are available
- Environment variables are set correctly (for Azure)
- The engine can initialize successfully

## OCR Accuracy Comparison

Based on testing with sheet music titles:

| Engine | Simple Fonts | Decorative Fonts | Speed | Setup Complexity |
|--------|-------------|------------------|-------|------------------|
| Tesseract | Good | Fair | Fast | Easy |
| EasyOCR | Very Good | Very Good | Moderate | Easy |
| Azure AI Vision | Excellent | Excellent | Fast | Moderate |

## Troubleshooting

### Tesseract Issues
**Problem:** "Tesseract is not installed"  
**Solution:** 
- Install Tesseract from the official source
- Verify installation: Open PowerShell and run `tesseract --version`
- If installed but not detected, set the path manually in OCR Settings

### EasyOCR Issues
**Problem:** "No module named 'easyocr'"  
**Solution:** `pip install easyocr`

**Problem:** Compilation errors on Windows (C++ build errors, scikit-image fails)  
**Solution:** 
- **Option A (Easiest):** Use Tesseract or Azure instead - both work without build tools
- **Option B:** Try pre-built wheels: `pip install --only-binary :all: easyocr`
- **Option C:** Install Visual Studio Build Tools (large download, ~7GB)
- **Windows Note:** EasyOCR has complex C++ dependencies. Tesseract is simpler!

**Problem:** "Model download fails"  
**Solution:** 
- Check your internet connection
- Models are downloaded to `~/.EasyOCR/model/`
- Ensure you have ~100MB of free disk space

**Problem:** "Out of memory"  
**Solution:** 
- EasyOCR uses more memory than Tesseract
- Close other applications
- Consider using GPU acceleration if available

**Problem:** "torch has no attribute '_six'"  
**Solution:**
- Update PyTorch: `pip install --upgrade torch torchvision`
- Or try: `pip install --only-binary :all: easyocr`

### Azure AI Vision Issues
**Problem:** "Environment variables not set"  
**Solution:** 
- Set `AZURE_VISION_ENDPOINT` and `AZURE_VISION_KEY`
- Restart the application after setting variables
- Verify variables: `echo $env:AZURE_VISION_ENDPOINT` (PowerShell)

**Problem:** "Authentication failed"  
**Solution:** 
- Verify your API key is correct
- Check endpoint URL format: `https://your-resource.cognitiveservices.azure.com/`
- Ensure your Azure resource is active

**Problem:** "Request failed"  
**Solution:** 
- Check your internet connection
- Verify you haven't exceeded API limits
- Check Azure portal for resource status

## Technical Implementation

### Code Architecture
The `TextExtractor` class in `text_extractor.py` now supports multiple OCR engines:

```python
# Initialize with your chosen engine
extractor = TextExtractor(
    tesseract_path="C:/Program Files/Tesseract-OCR/tesseract.exe",  # Optional
    ocr_engine="easyocr"  # "tesseract", "easyocr", or "azure"
)

# Extract text (automatically uses selected engine)
text = extractor.extract_text(processed_image)
```

### Engine-Specific Methods
- `_extract_with_tesseract()` - Tesseract OCR implementation
- `_extract_with_easyocr()` - EasyOCR implementation
- `_extract_with_azure()` - Azure AI Vision implementation

### Configuration Storage
OCR settings are stored in `config.json`:
```json
{
  "ocr": {
    "ocr_engine": "easyocr",
    "tesseract_path": ""
  }
}
```

## Recommendations

### For Windows Users (Easiest Path)
**Choose:** Tesseract or Azure
- Tesseract: Simple install, no build tools needed
- Azure: Cloud-based, excellent accuracy, no build tools needed
- **Avoid EasyOCR on Windows** unless you have Visual Studio Build Tools

### For Linux/Mac Users
**Choose:** EasyOCR or Tesseract
- EasyOCR provides better accuracy (easier to install on Linux/Mac)
- Tesseract is lighter and faster

### For Best Accuracy
**Choose:** Azure AI Vision
- Best results with decorative fonts
- Worth the setup complexity for professional use
- No build tool requirements (cloud-based)

### For Quick Testing
**Choose:** Tesseract
- Fastest to set up
- Good enough for basic text extraction
- Works on all platforms without build tools

## Performance Tips

### EasyOCR
- **GPU Acceleration:** Install CUDA and PyTorch with GPU support for 5-10x speedup
- **Memory:** Close other applications to free up RAM
- **First Run:** Model download takes a few minutes, subsequent runs are faster

### Azure AI Vision
- **Batch Processing:** Process multiple pages if possible
- **Image Size:** Larger images provide better accuracy but slower processing
- **Caching:** Cache results to avoid repeated API calls

### General Tips
- **Image Preprocessing:** Good preprocessing improves all OCR engines
  - Use background whitening to remove brown/yellow tint
  - Apply appropriate contrast enhancement
  - Convert to monochrome for clearer text
- **Resolution:** Higher resolution images (300+ DPI) yield better results
- **Text Region:** The scanner extracts only the top region (composer/title)

## Future Enhancements

Potential improvements for future versions:
- Support for additional OCR engines (PaddleOCR, Google Vision, etc.)
- Automatic engine selection based on image characteristics
- OCR confidence scores and fallback mechanisms
- Batch processing optimization
- Custom model training for sheet music fonts

## Credits

- **Tesseract OCR:** https://github.com/tesseract-ocr/tesseract
- **EasyOCR:** https://github.com/JaidedAI/EasyOCR
- **Azure AI Vision:** https://azure.microsoft.com/en-us/products/ai-services/ai-vision

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify your installation with the Test button
3. Review error messages for specific guidance
4. Ensure all dependencies are properly installed
