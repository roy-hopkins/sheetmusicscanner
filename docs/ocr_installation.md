# OCR Installation Guide

**Option 3: Azure Computer Vision (Recommended for Best Accuracy)
```bash
# 1. Install required package (requests - you likely already have it)
pip install requests

# 2. Create Azure account and Computer Vision resource
# 3. Set environment variables (see detailed steps below)
```

**Note:** Azure is much simpler than it sounds - no special SDK needed, just `requests`!de provides step-by-step instructions for installing all OCR engines supported by the Sheet Music Scanner.

## Quick Start

Choose ONE of the following options based on your needs:

### Option 1: Tesseract (Recommended for Beginners)
```bash
# 1. Download and install Tesseract
# Visit: https://github.com/UB-Mannheim/tesseract/wiki

# 2. Install Python library
pip install pytesseract
```

### Option 2: EasyOCR (Recommended for Linux/Mac Only)
```bash
# Linux/Mac: Easy install
pip install easyocr

# Windows: May fail with build errors (use Tesseract or Azure instead)
# If you want to try: pip install --only-binary :all: easyocr
```

**Note:** EasyOCR has C++ build dependencies that often fail on Windows. For Windows users, we recommend Tesseract (easy) or Azure (best accuracy) instead.

### Option 3: Azure AI Vision (Recommended for Best Accuracy)
```bash
# 1. Install Azure SDK
pip install azure-ai-vision

# 2. Create Azure account and Computer Vision resource
# 3. Set environment variables (see detailed steps below)
```

---

## Detailed Installation Instructions

### Installing Tesseract OCR

#### Windows
1. **Download Tesseract:**
   - Visit: https://github.com/UB-Mannheim/tesseract/wiki
   - Download the Windows installer (e.g., `tesseract-ocr-w64-setup-5.3.3.20231005.exe`)

2. **Run Installer:**
   - Double-click the installer
   - Choose installation directory (default: `C:\Program Files\Tesseract-OCR`)
   - Complete installation

3. **Install Python Library:**
   ```powershell
   pip install pytesseract
   ```

4. **Verify Installation:**
   ```powershell
   tesseract --version
   ```

#### Linux (Ubuntu/Debian)
```bash
# Install Tesseract
sudo apt-get update
sudo apt-get install tesseract-ocr

# Install Python library
pip install pytesseract

# Verify installation
tesseract --version
```

#### macOS
```bash
# Install via Homebrew
brew install tesseract

# Install Python library
pip install pytesseract

# Verify installation
tesseract --version
```

### Installing EasyOCR

**⚠️ Windows Users: Important Note!**

EasyOCR has complex C++ dependencies that often fail on Windows. **We recommend using Tesseract or Azure instead** for Windows users.

If you still want to try EasyOCR on Windows, use this method:

#### Windows (With Pre-built Wheels)
```powershell
# Try to install with pre-built binaries (avoids compilation)
pip install --only-binary :all: easyocr

# If that fails, try installing dependencies first:
pip install torch torchvision opencv-python-headless Pillow
pip install --only-binary :all: scikit-image scipy
pip install easyocr
```

**If you get C++ compilation errors:**
- **Option A (Recommended):** Use Tesseract or Azure instead - they work without build tools
- **Option B:** Install Visual Studio Build Tools (~7GB download):
  1. Download from: https://visualstudio.microsoft.com/downloads/
  2. Install "Desktop development with C++" workload
  3. Restart computer and try again

#### Linux (Ubuntu/Debian)
```bash
# Works smoothly on Linux - no build issues
pip install easyocr
```

#### macOS
```bash
# Works smoothly on Mac - no build issues
pip install easyocr
```

**What happens on first use:**
- EasyOCR will download language models (~100MB)
- Models are cached in `~/.EasyOCR/model/`
- Subsequent uses are faster (no re-download)

**Optional: GPU Support (for faster processing)**
```bash
# Install PyTorch with CUDA support
# Visit: https://pytorch.org/get-started/locally/
# Choose your CUDA version and follow instructions

# Example for CUDA 11.8:
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Installing Azure Computer Vision

#### Step 1: Install Required Package
```bash
pip install requests
```

**That's it!** Azure uses a simple REST API - no complex SDK needed.

#### Step 2: Create Azure Account
1. Go to https://portal.azure.com
2. Create a free account (requires credit card for verification, but free tier is available)
3. Free tier includes 5,000 transactions per month

#### Step 3: Create Computer Vision Resource
1. In Azure Portal, click **"Create a resource"**
2. Search for **"Computer Vision"**
3. Click **"Create"**
4. Fill in the form:
   - **Subscription:** Your subscription
   - **Resource group:** Create new or use existing
   - **Region:** Choose closest to you
   - **Name:** Choose a unique name (e.g., `my-sheet-music-ocr`)
   - **Pricing tier:** F0 (Free) or S1 (Standard)
5. Click **"Review + create"** → **"Create"**

#### Step 4: Get API Keys
1. After deployment, click **"Go to resource"**
2. In left menu, click **"Keys and Endpoint"**
3. Copy:
   - **KEY 1** (your API key)
   - **Endpoint** (URL like `https://your-resource.cognitiveservices.azure.com/`)

#### Step 5: Set Environment Variables

**Windows (PowerShell) - Temporary:**
```powershell
$env:AZURE_VISION_ENDPOINT = "https://your-resource.cognitiveservices.azure.com/"
$env:AZURE_VISION_KEY = "your-api-key-here"
```

**Windows (Permanent):**
1. Press `Win + R`, type `sysdm.cpl`, press Enter
2. Click **"Advanced"** tab → **"Environment Variables"**
3. Under **"User variables"**, click **"New"**
4. Add two variables:
   - Name: `AZURE_VISION_ENDPOINT`  
     Value: `https://your-resource.cognitiveservices.azure.com/`
   - Name: `AZURE_VISION_KEY`  
     Value: `your-api-key-here`
5. Click **OK** on all dialogs
6. **Restart the application** for changes to take effect

**Linux/Mac (Temporary):**
```bash
export AZURE_VISION_ENDPOINT="https://your-resource.cognitiveservices.azure.com/"
export AZURE_VISION_KEY="your-api-key-here"
```

**Linux/Mac (Permanent):**
Add to `~/.bashrc` or `~/.zshrc`:
```bash
export AZURE_VISION_ENDPOINT="https://your-resource.cognitiveservices.azure.com/"
export AZURE_VISION_KEY="your-api-key-here"
```

Then reload:
```bash
source ~/.bashrc  # or source ~/.zshrc
```

---

## Verifying Installations

### Using the Application
1. Open Sheet Music Scanner
2. Click **"OCR Settings"** button
3. Select an OCR engine
4. Click **"Test"** button
5. If successful, you'll see: "OCR engine is available and working!"

### Manual Testing

#### Tesseract
```powershell
# Check version
tesseract --version

# Test OCR on an image
tesseract test_image.png output
```

#### EasyOCR
```python
# Test in Python
import easyocr
reader = easyocr.Reader(['en'])
result = reader.readtext('test_image.png')
print(result)
```

#### Azure AI Vision
```python
# Test in Python
import os
print(os.environ.get('AZURE_VISION_ENDPOINT'))
print(os.environ.get('AZURE_VISION_KEY'))

# Should print your endpoint and key (not empty)
```

---

## Troubleshooting

### Tesseract: "Command not found"
**Problem:** Tesseract not in system PATH  
**Solution:**
1. Add Tesseract to PATH manually:
   - Windows: Add `C:\Program Files\Tesseract-OCR` to PATH
   - Or specify path in OCR Settings dialog

### EasyOCR: Compilation errors on Windows (C++ build errors)
**Problem:** `error C2559`, `error C3889`, or scikit-image build failures  
**Solution:**
```powershell
# This is the most common EasyOCR issue on Windows!

# Option A (Easiest): Use a different engine
# - Tesseract: pip install pytesseract (simple, works great)
# - Azure: pip install azure-ai-vision (best accuracy)

# Option B: Try pre-built wheels
pip install --only-binary :all: easyocr

# Option C: Install Visual Studio Build Tools (large download)
# Download from: https://visualstudio.microsoft.com/downloads/
# Install "Desktop development with C++" workload
# Then try: pip install easyocr
```

**Windows Users:** EasyOCR requires C++ compilation which often fails. **We strongly recommend using Tesseract or Azure instead** - they work perfectly on Windows without any build tools.

### EasyOCR: "CUDA out of memory"
**Problem:** GPU memory exhausted  
**Solution:**
- Use CPU mode (default, slower but more reliable)
- Close other GPU applications
- Use smaller images

### EasyOCR: Model download fails
**Problem:** Network or permissions issue  
**Solution:**
- Check internet connection
- Ensure `~/.EasyOCR/model/` directory is writable
- Try manually downloading models from EasyOCR GitHub

### Azure: "Environment variables not set"
**Problem:** Variables not properly configured  
**Solution:**
1. Verify variables are set:
   ```powershell
   echo $env:AZURE_VISION_ENDPOINT
   echo $env:AZURE_VISION_KEY
   ```
2. Make sure to restart application after setting variables
3. Check for typos in variable names

### Azure: "Authentication failed"
**Problem:** Invalid API key or endpoint  
**Solution:**
- Double-check API key from Azure Portal
- Ensure endpoint includes `https://` and trailing `/`
- Verify resource is active in Azure Portal

### General: "No module named 'xxx'"
**Problem:** Python package not installed  
**Solution:**
```bash
# Install missing package
pip install package-name

# Or install all at once
pip install pytesseract easyocr azure-ai-vision
```

---

## Updating OCR Engines

### Tesseract
1. Download new version from GitHub
2. Run installer (will update existing installation)

### EasyOCR
```bash
pip install --upgrade easyocr
```

### Azure AI Vision
```bash
pip install --upgrade azure-ai-vision
```

---

## Uninstalling

### Tesseract
- Windows: Use "Add or Remove Programs"
- Linux: `sudo apt-get remove tesseract-ocr`
- Mac: `brew uninstall tesseract`

### EasyOCR
```bash
pip uninstall easyocr
# Optionally delete model cache:
rm -rf ~/.EasyOCR
```

### Azure AI Vision
```bash
pip uninstall azure-ai-vision
# Delete environment variables if no longer needed
```

---

## Recommendations by Use Case

| Use Case | Recommended Engine | Why |
|----------|-------------------|-----|
| **Windows users** | **Tesseract or Azure** | **No build tools needed** |
| Offline scanning (Linux/Mac) | EasyOCR | Best accuracy without internet |
| Quick setup | Tesseract | Fastest to install and configure |
| Professional use | Azure AI Vision | Highest accuracy available |
| High volume | Azure AI Vision | Fastest processing, batch support |
| Privacy concerns | Tesseract | All processing stays local, simple install |
| Budget conscious | Tesseract | Free and works on all platforms |
| Linux/Mac power users | EasyOCR | Best free option, easier install on Unix |

---

## System Requirements

### Tesseract
- **OS:** Windows 7+, Linux, macOS
- **RAM:** 1GB minimum
- **Disk:** 100MB

### EasyOCR
- **OS:** Linux, macOS (Windows requires Visual Studio Build Tools)
- **RAM:** 2GB minimum (4GB recommended)
- **Disk:** 500MB (includes models)
- **GPU:** Optional (NVIDIA with CUDA support)

### Azure AI Vision
- **OS:** Any (cloud-based)
- **RAM:** Minimal (only SDK overhead)
- **Internet:** Required
- **Azure Account:** Required

---

## Getting Help

1. **Test Button:** Use the Test button in OCR Settings to diagnose issues
2. **Error Messages:** Read error messages carefully - they often contain solutions
3. **Documentation:** See `docs/ocr_engines.md` for detailed information
4. **Official Sources:**
   - Tesseract: https://github.com/tesseract-ocr/tesseract
   - EasyOCR: https://github.com/JaidedAI/EasyOCR
   - Azure: https://learn.microsoft.com/en-us/azure/ai-services/computer-vision/
