# Azure Computer Vision - Simplified Setup

## Important Update

The `azure-ai-vision` SDK package has installation issues and version conflicts. **We've switched to using Azure's REST API directly** - which is actually much simpler!

## What Changed

**Before (Complex):**
```bash
pip install azure-ai-vision  # ❌ Doesn't work properly
```

**Now (Simple):**
```bash
pip install requests  # ✅ You probably already have this!
```

## Why This is Better

1. **No SDK Issues**: No version conflicts or yanked packages
2. **Simpler**: Just uses `requests` library (standard Python package)
3. **More Reliable**: Direct REST API calls are more stable
4. **Same Features**: Full access to Azure Computer Vision OCR
5. **Works Everywhere**: No platform-specific build issues

## Installation Guide for Azure Computer Vision

### Step 1: Install Requests (if needed)
```powershell
pip install requests
```

Most Python environments already have `requests` installed. Check with:
```powershell
python -c "import requests; print('requests is installed!')"
```

### Step 2: Create Azure Free Account

1. Go to https://portal.azure.com
2. Click "Start Free" or "Sign In"
3. Create account (requires credit card for verification, but won't charge you)
4. Free tier includes **5,000 OCR transactions per month**

### Step 3: Create Computer Vision Resource

1. In Azure Portal, click "Create a resource" (big + icon)
2. Search for "Computer Vision"
3. Click "Create"
4. Fill in the form:
   - **Subscription**: Your subscription
   - **Resource group**: Click "Create new" → name it "sheet-music-ocr"
   - **Region**: Choose closest to you (e.g., "East US", "West Europe")
   - **Name**: Choose unique name (e.g., "my-sheet-music-ocr")
   - **Pricing tier**: Select **F0 (Free)** - 20 calls per minute, 5,000 per month
5. Click "Review + create"
6. Click "Create"
7. Wait ~30 seconds for deployment

### Step 4: Get Your API Keys

1. After deployment completes, click "Go to resource"
2. In the left menu, click "Keys and Endpoint"
3. You'll see:
   - **KEY 1** (a long string like: `abc123def456...`)
   - **KEY 2** (backup key)
   - **Endpoint** (URL like: `https://my-sheet-music-ocr.cognitiveservices.azure.com/`)
4. Copy KEY 1 and the Endpoint

### Step 5: Set Environment Variables

#### Windows (Permanent - Recommended)

1. Press `Win + R`
2. Type: `sysdm.cpl`
3. Press Enter
4. Click "Advanced" tab
5. Click "Environment Variables" button
6. Under "User variables", click "New"
7. Add first variable:
   - **Variable name**: `AZURE_VISION_ENDPOINT`
   - **Variable value**: Paste your endpoint (e.g., `https://my-sheet-music-ocr.cognitiveservices.azure.com/`)
   - Click OK
8. Click "New" again
9. Add second variable:
   - **Variable name**: `AZURE_VISION_KEY`
   - **Variable value**: Paste your KEY 1
   - Click OK
10. Click OK on all dialogs
11. **Restart your Sheet Music Scanner application**

#### Windows (Temporary - Testing)

```powershell
$env:AZURE_VISION_ENDPOINT = "https://your-resource.cognitiveservices.azure.com/"
$env:AZURE_VISION_KEY = "your-key-here"
```

**Note**: These only last until you close PowerShell. Use permanent method above.

### Step 6: Test in Application

1. Open Sheet Music Scanner
2. Click "OCR Settings"
3. Select "Azure AI Vision (Cloud)"
4. Click "Test"
5. You should see: "AZURE OCR engine is available and working!"
6. Click "Apply"

## Verify Your Setup

Run this PowerShell command:
```powershell
echo $env:AZURE_VISION_ENDPOINT
echo $env:AZURE_VISION_KEY
```

Should print your endpoint and key (not empty).

## How It Works Now

The application now uses Azure's Computer Vision Read API via REST calls:

1. Encodes image to PNG format
2. Sends POST request to Azure with your image
3. Gets operation URL from response
4. Polls operation URL until OCR is complete
5. Extracts text from JSON response

**No complex SDK needed!** Just simple HTTP requests.

## Troubleshooting

### "No module named 'requests'"
```powershell
pip install requests
```

### "Authentication failed" or "401 Unauthorized"
- Double-check your `AZURE_VISION_KEY` is correct
- Make sure you copied KEY 1 from Azure Portal
- Verify no extra spaces when setting environment variable

### "404 Not Found"
- Check your `AZURE_VISION_ENDPOINT` is correct
- Should end with `.cognitiveservices.azure.com/`
- Make sure to include the `https://` prefix

### Environment variables not found
```powershell
# Check if variables are set
echo $env:AZURE_VISION_ENDPOINT
echo $env:AZURE_VISION_KEY

# If empty, set them again or use permanent method
```

### "Azure OCR timed out"
- Check your internet connection
- Azure service might be slow, try again
- Increase timeout in code if needed

### Exceeded API limits
Free tier limits:
- **F0**: 20 transactions per minute, 5,000 per month

If exceeded:
- Wait a minute (rate limit resets)
- Wait for next month (monthly limit resets)
- Or upgrade to S1 tier (paid)

## Cost Information

### Free Tier (F0)
- **Cost**: $0
- **Limit**: 5,000 transactions/month, 20/minute
- **Perfect for**: Personal use, testing, small projects

### Standard Tier (S1)
- **Cost**: $1 per 1,000 transactions
- **Limit**: None (pay as you go)
- **Perfect for**: Heavy use, commercial projects

**Recommendation**: Start with F0 (free). You can upgrade anytime.

## Benefits of Azure Computer Vision

### Accuracy
- **Best OCR accuracy** available
- Excellent with decorative fonts (common in sheet music)
- Handles complex layouts well

### Speed
- Fast cloud processing
- No local GPU needed
- Results in 1-2 seconds typically

### Maintenance
- No model updates needed
- Always using latest Microsoft algorithms
- Regular improvements automatically

### Setup
- ✅ Simple installation (just `requests`)
- ✅ No build tools needed
- ✅ Works on Windows/Linux/Mac
- ✅ Free tier available

## Comparison with Other Engines

| Feature | Tesseract | EasyOCR | Azure |
|---------|-----------|---------|-------|
| **Accuracy** | Good | Very Good | **Excellent** |
| **Windows Install** | Easy | Hard | **Easy** |
| **Internet Required** | No | No | Yes |
| **Cost** | Free | Free | Free tier |
| **Setup Time** | 5 min | Hours (Windows) | **15 min** |

## When to Use Azure

**Use Azure if:**
- ✅ You need best possible accuracy
- ✅ You have internet connection
- ✅ You're okay with cloud processing
- ✅ You process < 5,000 pages/month (free tier)

**Use Tesseract if:**
- You need offline processing
- You want zero cost
- Accuracy is "good enough"

**Avoid EasyOCR if:**
- You're on Windows (build issues)
- You don't have Visual Studio Build Tools

## Privacy Note

When using Azure:
- Your sheet music images are sent to Microsoft servers
- Processed for OCR only
- Not used for training or stored permanently
- Covered by Microsoft Privacy Policy

If privacy is critical, use Tesseract (fully local).

## Summary

**Azure Computer Vision is now EASY to set up!**

1. `pip install requests` (one command)
2. Create free Azure account
3. Create Computer Vision resource (F0 - free)
4. Set 2 environment variables
5. Done! 🎉

No SDK issues, no build tools, no compilation errors. Just simple REST API calls for best-in-class OCR accuracy.

**Recommended for Windows users** who want better accuracy than Tesseract without EasyOCR's installation nightmares.
