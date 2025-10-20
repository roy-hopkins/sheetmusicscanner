# LLM-Powered Metadata Extraction

## Overview

The Sheet Music Scanner now includes **AI-powered metadata extraction** using Large Language Models (LLMs) to intelligently parse OCR text and extract structured information about your sheet music.

## What It Does

When you save a PDF, the application:

1. **Extracts OCR text** from the first page (where title/composer info usually appears)
2. **Sends text to an LLM** (GPT-4, Claude, or Azure OpenAI)
3. **Gets structured metadata**:
   - **Title**: Song/piece name
   - **Composer**: Original composer
   - **Arranger**: Who arranged it (if applicable)
   - **Instrument**: What instrument this part is for
   - **Style**: Musical style (Swing, Cha Cha, Ballad, Tango, etc.)
4. **Suggests intelligent filename**: Format "Title - Instrument.pdf"
5. **Updates catalog table**: Automatically maintains a catalog of your library

## Example

### Input (OCR Text):
```
Please include this title on the list you send to the PERFORMING RIGHT SOCIETY'S
1
A CHARLIE BARNET Original
SKYLINER
Arr. by BILLY MOORE Jnr.
RECORDED on BRUNSWICH 03601
By CHARLIE BARNET
PIANO CONDUCTOR & ACCORDION GUIDE
Piano Solo ad lib.
```

### Output (LLM Extraction):
```json
{
  "title": "Skyliner",
  "composer": "Charlie Barnet",
  "arranger": "Billy Moore Jnr",
  "instrument": "Piano Conductor",
  "style": "Swing",
  "confidence": "high"
}
```

### Suggested Filename:
`Skyliner - Piano Conductor.pdf`

### Catalog Entry (Markdown):
```markdown
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
```

## Supported LLM Providers

The application supports three LLM providers:

### 1. OpenAI (Recommended)
- **Model**: GPT-4o-mini (fast and affordable)
- **Setup**: Set environment variable `OPENAI_API_KEY`
- **Cost**: ~$0.0001 per extraction (very cheap)

### 2. Anthropic Claude
- **Model**: Claude 3 Haiku (fast and affordable)
- **Setup**: Set environment variable `ANTHROPIC_API_KEY`
- **Cost**: ~$0.0003 per extraction

### 3. Azure OpenAI
- **Model**: Your deployed GPT-4 model
- **Setup**: Set environment variables:
  - `AZURE_OPENAI_ENDPOINT`
  - `AZURE_OPENAI_KEY`
  - `AZURE_OPENAI_DEPLOYMENT` (optional, defaults to "gpt-4")

## Setup Instructions

### Option 1: OpenAI (Easiest)

1. **Get API Key**: https://platform.openai.com/api-keys
2. **Set Environment Variable**:
   
   **Windows (PowerShell):**
   ```powershell
   [System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key-here', 'User')
   ```
   
   **Windows (GUI):**
   - Right-click "This PC" → Properties → Advanced system settings
   - Environment Variables → User variables → New
   - Variable name: `OPENAI_API_KEY`
   - Variable value: Your API key
   
3. **Restart PowerShell/Terminal** (for variables to take effect)

### Option 2: Anthropic Claude

1. **Get API Key**: https://console.anthropic.com/
2. **Set Environment Variable**:
   ```powershell
   [System.Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', 'your-key-here', 'User')
   ```

### Option 3: Azure OpenAI

1. **Deploy GPT-4 in Azure**
2. **Set Environment Variables**:
   ```powershell
   [System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_ENDPOINT', 'https://your-resource.openai.azure.com/', 'User')
   [System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_KEY', 'your-key-here', 'User')
   [System.Environment]::SetEnvironmentVariable('AZURE_OPENAI_DEPLOYMENT', 'your-deployment-name', 'User')
   ```

## How to Use

### During Save Workflow

1. **Scan your sheet music pages** as normal
2. **Click "Save PDF"**
3. **Wait a moment** while the AI analyzes the first page
4. **See the suggested filename** automatically filled in
5. **Accept or edit** the filename
6. **Save** - catalog is automatically updated!

### Console Output

When metadata is extracted, you'll see:
```
🤖 AI Metadata Extraction:
  Title: Skyliner
  Composer: Charlie Barnet
  Arranger: Billy Moore Jnr
  Instrument: Piano Conductor
  Style: Swing
  Confidence: high
```

## Catalog Files

The application maintains two catalog files in your output directory (default: `scanned_sheets/`):

### 1. Markdown Catalog (`catalog.md`)

```markdown
# Sheet Music Catalog

| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
| In the Mood | Joe Garland | Jerry Gray | 1st Alto Saxophone | Swing |
| Oye Como Va | Tito Puente | Carlos Santana | 2nd Trombone | Cha Cha |
```

### 2. CSV Catalog (`catalog.csv`)

```csv
Title,Composer,Arranger,Instrument,Style
Skyliner,Charlie Barnet,Billy Moore Jnr,Piano Conductor,Swing
In the Mood,Joe Garland,Jerry Gray,1st Alto Saxophone,Swing
Oye Como Va,Tito Puente,Carlos Santana,2nd Trombone,Cha Cha
```

**Use the CSV file to:**
- Import into Excel/Google Sheets
- Analyze your collection
- Sort and filter by composer, style, instrument, etc.

## Fallback Mode

If **no LLM API is configured**, the application falls back to basic heuristic extraction:
- Uses simple pattern matching
- Extracts first few lines as title
- Cannot detect composer/arranger/style
- Lower accuracy

**We strongly recommend configuring an LLM for best results!**

## Testing

Test the LLM extraction without running the full application:

```bash
python test_llm_extraction.py
```

This will:
- Check if LLM API is configured
- Test extraction with 4 sample sheet music texts
- Show extracted metadata
- Display catalog table format

## Recognized Musical Styles

The LLM can identify various musical styles:

### Jazz/Swing
- Swing
- Bebop
- Latin Jazz
- Smooth Jazz
- Big Band

### Latin
- Cha Cha
- Rhumba
- Tango
- Bossa Nova
- Mambo
- Salsa

### Classical
- Waltz
- March
- Minuet
- Sonata
- Symphony
- Concerto

### Popular
- Ballad
- Rock
- Pop
- Blues
- Funk
- Gospel

### Dance
- Foxtrot
- Quickstep
- Viennese Waltz
- Samba

And many more! The LLM can infer style from tempo markings, time signatures, and context.

## Confidence Levels

The LLM reports confidence for each extraction:

- **High**: Found 3+ metadata fields clearly (title, composer, instrument, etc.)
- **Medium**: Found 2 metadata fields
- **Low**: Found 1 or fewer fields, or text is unclear

## Tips for Best Results

### 1. Good Image Quality
- Ensure first page is well-lit and in focus
- Use the **Background Whitening** feature
- Apply **Contrast Enhancement**

### 2. OCR Engine
- **Azure Computer Vision**: Best OCR accuracy (recommended)
- **Tesseract**: Good for Windows users
- **EasyOCR**: Better for handwritten notes (Linux/Mac)

### 3. Sheet Music Layout
- Most sheet music has title/composer at the top
- The application extracts top 30% of first page
- Ensure critical info is visible on first page

### 4. Manual Editing
- You can always edit the suggested filename before saving
- Catalog files are plain text - you can edit them manually too

## Troubleshooting

### "No LLM API key found"
**Solution**: Set one of these environment variables:
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `AZURE_OPENAI_ENDPOINT` + `AZURE_OPENAI_KEY`

Then **restart PowerShell/Terminal**.

### "Metadata extraction failed"
**Possible causes**:
1. No internet connection (LLM APIs need internet)
2. Invalid API key
3. API rate limits exceeded
4. OCR returned no text

**Solution**: Check console output for error details.

### Filename suggestions are wrong
**Solutions**:
1. Improve OCR quality (better lighting, contrast, whitening)
2. Try a different OCR engine (Azure is most accurate)
3. Manually edit the filename - it's just a suggestion!

### Catalog not updating
**Check**:
- Output directory exists and is writable
- No file permission issues
- Check console for error messages

## API Costs

LLM extraction is **very cheap**:

| Provider | Model | Cost per Extraction | Cost per 1000 Sheets |
|----------|-------|---------------------|----------------------|
| OpenAI | GPT-4o-mini | ~$0.0001 | ~$0.10 |
| Anthropic | Claude 3 Haiku | ~$0.0003 | ~$0.30 |
| Azure OpenAI | GPT-4 | ~$0.001 | ~$1.00 |

**Example**: Scanning 100 sheet music pieces costs **less than $0.01** with OpenAI.

## Privacy & Security

- OCR text is sent to LLM provider's API
- No images are sent, only extracted text
- Use Azure OpenAI for enterprise data compliance
- All major providers have strong privacy policies

## Advanced Configuration

### Custom Prompts

You can modify the LLM prompt in `llm_metadata_extractor.py`:

```python
def _build_prompt(self, ocr_text: str) -> str:
    # Customize this method to change how the LLM extracts metadata
    ...
```

### Different Models

Edit `llm_metadata_extractor.py` to use different models:

```python
# OpenAI
"model": "gpt-4o-mini"  # Change to "gpt-4o" for better accuracy

# Anthropic
"model": "claude-3-haiku-20240307"  # Change to "claude-3-5-sonnet-20241022" for better accuracy
```

## Example Catalog

After scanning several pieces, your `catalog.md` might look like:

```markdown
# Sheet Music Catalog

| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
| In the Mood | Joe Garland | Jerry Gray | 1st Alto Saxophone | Swing |
| Moonlight Serenade | Glenn Miller | Unknown | 2nd Bb Trumpet | Ballad |
| Sing Sing Sing | Louis Prima | Unknown | Drums | Swing |
| Take the A Train | Billy Strayhorn | Duke Ellington | Piano | Swing |
| Oye Como Va | Tito Puente | Carlos Santana | 2nd Trombone | Cha Cha |
| La Cumparsita | Gerardo Matos Rodríguez | Unknown | Violin | Tango |
| The Pink Panther | Henry Mancini | Unknown | Alto Saxophone | Jazz |
```

Now you can:
- Open in Excel and sort by style
- Filter by composer
- Search for specific instruments
- Track your collection growth

## Summary

**Benefits:**
- ✅ **Intelligent filename suggestions** - no more manual typing
- ✅ **Automatic catalog maintenance** - tracks your entire library
- ✅ **Structured metadata** - title, composer, arranger, instrument, style
- ✅ **Multiple export formats** - Markdown and CSV
- ✅ **Very affordable** - costs less than $0.0001 per sheet
- ✅ **Time saving** - saves 30+ seconds per file
- ✅ **Professional organization** - consistent, searchable catalog

**This feature transforms your sheet music scanning from manual data entry to automated cataloging!** 🎵📚
