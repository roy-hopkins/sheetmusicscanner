# Quick Start: LLM Metadata Extraction

This guide will help you set up AI-powered metadata extraction in **under 5 minutes**.

## What You'll Get

- 🤖 **Smart filename suggestions**: "Skyliner - Piano Conductor.pdf"
- 📚 **Automatic catalog**: Tracks all your sheet music in searchable tables
- ⏱️ **Time savings**: 30+ seconds saved per file
- 💰 **Cost**: About $0.0001 per sheet (~$0.10 for 1000 sheets)

## Prerequisites

✅ You already have:
- Python 3.7+ installed
- Sheet Music Scanner application working
- OCR configured (Tesseract, EasyOCR, or Azure)

## Step 1: Choose Your LLM Provider

We recommend **OpenAI** for most users (easiest setup, cheapest cost).

| Provider | Model | Cost per Sheet | Setup Difficulty |
|----------|-------|----------------|------------------|
| **OpenAI** ⭐ | GPT-4o-mini | $0.0001 | Easy |
| Anthropic | Claude 3 Haiku | $0.0003 | Easy |
| Azure OpenAI | GPT-4 | $0.001 | Moderate |

## Step 2: Get API Key

### Option A: OpenAI (Recommended)

1. **Sign up**: https://platform.openai.com/
2. **Add payment method**: You'll need to add a credit card (minimum $5 credit)
3. **Create API key**: https://platform.openai.com/api-keys
   - Click "Create new secret key"
   - Give it a name like "Sheet Music Scanner"
   - **Copy the key** (you won't see it again!)
   - It looks like: `sk-proj-abc123...`

### Option B: Anthropic Claude

1. **Sign up**: https://console.anthropic.com/
2. **Get API key**: Settings → API Keys → Create Key
3. **Copy the key**: It looks like: `sk-ant-api03-...`

### Option C: Azure OpenAI

1. **Create Azure account**: https://portal.azure.com/
2. **Deploy GPT-4**: Create "OpenAI" resource
3. **Get endpoint and key**: Keys and Endpoint section
4. **Note deployment name**: What you named your GPT-4 deployment

## Step 3: Set Environment Variable

### Windows (PowerShell)

**For OpenAI:**
```powershell
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'sk-proj-YOUR-KEY-HERE', 'User')
```

**For Anthropic:**
```powershell
[System.Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', 'sk-ant-YOUR-KEY-HERE', 'User')
```

**For Azure OpenAI:**
```powershell
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_ENDPOINT', 'https://YOUR-RESOURCE.openai.azure.com/', 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_KEY', 'YOUR-KEY-HERE', 'User')
[System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', 'gpt-4', 'User')
```

### Windows (GUI Method)

1. **Open System Properties**:
   - Press `Win + R`
   - Type `sysdm.cpl` and press Enter
   - Click "Advanced" tab
   
2. **Environment Variables**:
   - Click "Environment Variables..." button
   - Under "User variables", click "New"
   
3. **Add Variable**:
   - Variable name: `OPENAI_API_KEY` (or appropriate name)
   - Variable value: Your API key
   - Click "OK"

### Linux/Mac

Add to your `~/.bashrc` or `~/.zshrc`:

```bash
export OPENAI_API_KEY="sk-proj-YOUR-KEY-HERE"
```

Then reload:
```bash
source ~/.bashrc
```

## Step 4: Restart Terminal

**Important**: Environment variables only take effect in **new** terminal sessions.

1. **Close** your current PowerShell/Terminal window
2. **Open a new** PowerShell/Terminal window
3. Verify the variable is set:

```powershell
# Windows PowerShell
$env:OPENAI_API_KEY

# Linux/Mac
echo $OPENAI_API_KEY
```

You should see your API key.

## Step 5: Test It!

Run the test script:

```bash
python test_llm_extraction.py
```

**Expected output:**
```
✅ Using OPENAI API for metadata extraction

================================================================================
Test Case 1: Charlie Barnet - Skyliner (Piano Conductor)
================================================================================

Extracted Metadata:
  Title: Skyliner
  Composer: Charlie Barnet
  Arranger: Billy Moore Jnr
  Instrument: Piano Conductor
  Style: Swing
  Confidence: high

Suggested Filename: Skyliner - Piano Conductor.pdf

Markdown Table Row:
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
...
```

If you see this, **you're all set!** 🎉

## Step 6: Use It!

1. **Run the scanner**:
   ```bash
   python sheet_music_scanner.py
   ```

2. **Scan your sheet music** (same as before)

3. **Click "Save PDF"**
   - Wait a moment while AI analyzes the text
   - See intelligent filename suggestion appear
   - Accept or edit the filename
   - Save!

4. **Check your catalog**:
   - Look in your output directory (default: `scanned_sheets/`)
   - Open `catalog.md` to see the Markdown table
   - Open `catalog.csv` in Excel to analyze your collection

## Troubleshooting

### "No LLM API key found"

**Problem**: Environment variable not set or not visible.

**Solution**:
1. Verify you set the correct variable name:
   - `OPENAI_API_KEY` for OpenAI
   - `ANTHROPIC_API_KEY` for Anthropic
   - `AZURE_OPENAI_ENDPOINT` + `AZURE_OPENAI_KEY` for Azure
2. **Restart your terminal** (critical!)
3. Check if variable is visible:
   ```powershell
   $env:OPENAI_API_KEY  # Windows
   echo $OPENAI_API_KEY  # Linux/Mac
   ```

### "Metadata extraction failed: 401 Unauthorized"

**Problem**: Invalid or expired API key.

**Solution**:
1. Verify API key is correct (copy/paste carefully)
2. For OpenAI: Check you have billing enabled and credits available
3. For Azure: Verify endpoint URL ends with `/` and deployment name is correct

### "Metadata extraction failed: Connection error"

**Problem**: No internet connection.

**Solution**: LLM APIs require internet. Connect to the internet and try again.

### Filename suggestions are "Unknown"

**Possible causes**:
1. OCR didn't extract any text (check first page has visible title/info)
2. Sheet music layout is non-standard (title not at top)
3. Image quality is poor (use background whitening and contrast enhancement)

**Solutions**:
1. Verify OCR is working: Click "Extract Text from First Page" and check output
2. Improve image quality: Use Image Settings to enhance contrast/whitening
3. Try a different OCR engine (Azure is most accurate)
4. Manually edit the filename - it's just a suggestion!

### Test script says "falling back to basic heuristic extraction"

**Problem**: LLM not configured, using fallback mode.

**Solution**: Follow steps 2-4 above to set up your API key.

## Usage Tips

### Best Results

1. **Good OCR is key**: 
   - Azure Computer Vision = best accuracy
   - Ensure good lighting and contrast
   - Use background whitening

2. **First page matters**:
   - AI analyzes top 30% of first page
   - Make sure title/composer visible on first page

3. **Review suggestions**:
   - Filename is a suggestion - you can edit it
   - Check console output to see what AI extracted

### Cost Management

**OpenAI costs about $0.0001 per extraction.**

Example costs:
- 10 sheets = $0.001 (basically free)
- 100 sheets = $0.01 (one penny)
- 1000 sheets = $0.10 (ten cents)

**Tips to minimize cost:**
1. Free tier includes $5 credit (50,000 sheets!)
2. Set billing limits in OpenAI dashboard
3. Only processes first page (not entire PDF)

### Monitoring Usage

**OpenAI Dashboard**: https://platform.openai.com/usage
- See your usage and costs
- Set spending limits
- Monitor API calls

## What's Next?

Once you've scanned a few pieces:

1. **Open `catalog.csv`** in Excel or Google Sheets
2. **Sort by style** to find all your swing tunes
3. **Filter by composer** to see all arrangements by a specific person
4. **Search by instrument** to find all your trumpet parts

The catalog grows automatically with every save! 📚

## Example Catalog

After scanning 10 pieces, your catalog might look like:

| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
| In the Mood | Joe Garland | Jerry Gray | 1st Alto Saxophone | Swing |
| Moonlight Serenade | Glenn Miller | Unknown | 2nd Bb Trumpet | Ballad |
| Sing Sing Sing | Louis Prima | Unknown | Drums | Swing |
| Take the A Train | Billy Strayhorn | Duke Ellington | Piano | Swing |
| Oye Como Va | Tito Puente | Carlos Santana | 2nd Trombone | Cha Cha |
| La Cumparsita | G. M. Rodríguez | Unknown | Violin | Tango |
| The Pink Panther | Henry Mancini | Unknown | Alto Saxophone | Jazz |

Now you can:
- Sort by "Style" to group all Swing pieces together
- Filter "Instrument" to find all saxophone parts
- Search "Composer" to see all Duke Ellington arrangements
- Track your collection growth over time

## Support

Need help?
- 📖 **Full documentation**: [docs/llm_metadata_extraction.md](llm_metadata_extraction.md)
- 🔧 **OCR setup**: [docs/ocr_installation.md](ocr_installation.md)
- 🐛 **Issues**: Check console output for detailed error messages

---

**You're now ready to scan and catalog your sheet music with AI! 🎵🤖**
