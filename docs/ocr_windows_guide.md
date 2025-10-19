# OCR Installation Guide for Windows Users

## TL;DR - Quick Recommendations

**For Windows users, we recommend:**
1. **Tesseract** - Easy to install, works great, no build tools needed ⭐ **RECOMMENDED**
2. **Azure AI Vision** - Best accuracy, cloud-based, no build tools needed

**Avoid EasyOCR on Windows** unless you have Visual Studio Build Tools installed (~7GB download).

---

## Why EasyOCR Doesn't Work Well on Windows

EasyOCR has dependencies (especially `scikit-image`) that require C++ compilation. On Windows, this means you need:
- Visual Studio Build Tools (~7GB download)
- Proper C++ compiler configuration
- Often results in cryptic compilation errors

**The errors you're seeing** (`error C2559`, `error C3889`, etc.) are from scikit-image trying to compile C++ code but failing due to missing or incompatible build tools.

---

## Option 1: Tesseract (Recommended for Windows) ⭐

**Pros:**
- ✅ Simple installation (no build tools)
- ✅ Works perfectly on Windows
- ✅ Fast processing
- ✅ Good accuracy for most text
- ✅ Completely offline

**Installation:**

1. **Download Tesseract:**
   - Go to: https://github.com/UB-Mannheim/tesseract/wiki
   - Download Windows installer (e.g., `tesseract-ocr-w64-setup-5.3.3.exe`)

2. **Install Tesseract:**
   - Run the installer
   - Use default installation path: `C:\Program Files\Tesseract-OCR`
   - Complete installation

3. **Install Python library:**
   ```powershell
   pip install pytesseract
   ```

4. **Verify:**
   ```powershell
   tesseract --version
   ```

5. **Done!** 🎉
   - Open Sheet Music Scanner
   - Click "OCR Settings"
   - Select "Tesseract OCR (Local)"
   - Click "Test" to verify
   - Click "Apply"

**That's it!** No build tools, no compilation, no errors.

---

## Option 2: Azure AI Vision (Best Accuracy)

**Pros:**
- ✅ Best accuracy for decorative fonts
- ✅ No build tools needed (cloud-based)
- ✅ Fast processing
- ✅ Easy Python installation

**Cons:**
- ⚠️ Requires Azure account
- ⚠️ Requires internet connection
- ⚠️ API costs after free tier (5,000 transactions/month free)

**Installation:**

1. **Install required package:**
   ```powershell
   pip install requests
   ```
   
   **Note:** You probably already have `requests` installed! Azure uses a simple REST API.

2. **Create Azure Account:**
   - Go to: https://portal.azure.com
   - Create free account (requires credit card for verification)
   - Free tier includes 5,000 OCR operations per month

3. **Create Computer Vision Resource:**
   - In Azure Portal, click "Create a resource"
   - Search for "Computer Vision"
   - Click "Create"
   - Fill in:
     - Resource group: Create new
     - Region: Choose closest to you
     - Name: `sheet-music-ocr` (or any name)
     - Pricing tier: **F0 (Free)**
   - Click "Review + create" → "Create"

4. **Get API Credentials:**
   - After deployment, click "Go to resource"
   - Click "Keys and Endpoint" in left menu
   - Copy:
     - **KEY 1**
     - **Endpoint** (looks like: `https://xxx.cognitiveservices.azure.com/`)

5. **Set Environment Variables (Permanent):**
   - Press `Win + R`
   - Type `sysdm.cpl` and press Enter
   - Click "Advanced" tab
   - Click "Environment Variables"
   - Under "User variables", click "New"
   - Add two variables:
     
     **Variable 1:**
     - Name: `AZURE_VISION_ENDPOINT`
     - Value: Your endpoint URL (paste from Azure)
     
     **Variable 2:**
     - Name: `AZURE_VISION_KEY`
     - Value: Your API key (paste from Azure)
   
   - Click OK on all dialogs

6. **Restart Application:**
   - Close Sheet Music Scanner completely
   - Reopen it

7. **Configure in App:**
   - Click "OCR Settings"
   - Select "Azure AI Vision (Cloud)"
   - Click "Test" to verify
   - Click "Apply"

8. **Done!** 🎉 You now have the best OCR accuracy available.

---

## What About EasyOCR?

### If You Really Want EasyOCR on Windows...

**Method 1: Try Pre-built Wheels**
```powershell
# This MIGHT work if pre-built wheels are available
pip install --only-binary :all: easyocr
```

**Method 2: Install Visual Studio Build Tools** (if Method 1 fails)

⚠️ **Warning:** This is a ~7GB download and takes significant time.

1. Download Visual Studio Build Tools:
   - Go to: https://visualstudio.microsoft.com/downloads/
   - Scroll to "Tools for Visual Studio"
   - Download "Build Tools for Visual Studio 2022"

2. Run installer:
   - Select "Desktop development with C++"
   - Click Install
   - Wait (~30 minutes)

3. Restart computer

4. Try installing EasyOCR:
   ```powershell
   pip install torch torchvision
   pip install easyocr
   ```

**Honestly?** Just use Tesseract or Azure. It's not worth the hassle on Windows.

---

## Comparison for Windows Users

| Feature | Tesseract | Azure AI Vision | EasyOCR |
|---------|-----------|-----------------|---------|
| **Installation** | Easy ✅ | Easy ✅ | Hard ❌ |
| **Build Tools Needed** | No ✅ | No ✅ | Yes ❌ |
| **Accuracy** | Good | Excellent | Very Good |
| **Speed** | Fast | Fast | Moderate |
| **Internet Required** | No | Yes | No |
| **Cost** | Free | Free tier | Free |
| **Setup Time** | 5 minutes | 15 minutes | Hours (with build tools) |
| **Recommendation** | ⭐ **Yes** | ⭐ **Yes** | ❌ **No (on Windows)** |

---

## Summary

### ✅ For Windows Users:

**Easiest:** Tesseract
- 5-minute install
- No build tools
- Works immediately
- Good accuracy

**Best Accuracy:** Azure
- 15-minute setup
- No build tools
- Excellent accuracy
- Requires internet

**Avoid:** EasyOCR
- Complex installation
- Requires Visual Studio (~7GB)
- Often fails with errors
- Not worth it on Windows

---

## Troubleshooting

### "Tesseract is not installed"
1. Verify installation: `tesseract --version` in PowerShell
2. If command not found, add to PATH or specify path in "OCR Settings"

### "Azure authentication failed"
1. Verify environment variables:
   ```powershell
   echo $env:AZURE_VISION_ENDPOINT
   echo $env:AZURE_VISION_KEY
   ```
2. Should print your endpoint and key (not empty)
3. If empty, set environment variables again
4. Restart the application

### "Still want to try EasyOCR and getting errors"
**Stop.** Use Tesseract or Azure instead. 

The errors you're seeing are C++ compilation failures from scikit-image. You need Visual Studio Build Tools (~7GB) and even then it might not work. 

**Tesseract gives you 80% of EasyOCR's accuracy with 1% of the installation hassle.**

---

## Need Help?

1. **Use the Test button** in "OCR Settings" to diagnose issues
2. **Check the documentation:**
   - Full guide: `docs/ocr_engines.md`
   - Installation details: `docs/ocr_installation.md`
3. **Error messages:** Read them carefully - they usually tell you what's missing

---

## Bottom Line

**Windows users:** Install Tesseract (5 minutes) or Azure (15 minutes). Skip EasyOCR unless you're a developer who needs it for other projects and already has Visual Studio Build Tools installed.

Both Tesseract and Azure work perfectly on Windows with zero compilation issues. Don't waste hours fighting with EasyOCR's build dependencies! 🎉
