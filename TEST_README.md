# Testing LLM Metadata Extraction

## Quick Test

To test if LLM metadata extraction is working:

```bash
python test_llm_extraction.py
```

## What This Script Tests

1. **API Detection**: Checks if you have an LLM API key configured
2. **Metadata Extraction**: Tests extraction with 4 realistic sheet music examples
3. **Filename Generation**: Shows suggested filenames
4. **Catalog Formatting**: Demonstrates Markdown and CSV output

## Expected Output

### With LLM Configured (OpenAI/Anthropic/Azure)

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

CSV Row:
Skyliner,Charlie Barnet,Billy Moore Jnr,Piano Conductor,Swing

================================================================================
Test Case 2: Glenn Miller - In the Mood (Alto Sax)
================================================================================
...

Complete Catalog Table (Markdown Format)
================================================================================
| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
| In the Mood | Joe Garland | Jerry Gray | 1st Alto Saxophone | Swing |
| Oye Como Va | Tito Puente | Carlos Santana | 2nd Trombone | Cha Cha |
| Libertango | Astor Piazzolla | Unknown | Violin I | Tango |
```

### Without LLM Configured (Fallback Mode)

```
⚠️  No LLM API key found!

To use LLM extraction, set one of these environment variables:
  - OPENAI_API_KEY (for OpenAI GPT-4)
  - ANTHROPIC_API_KEY (for Claude)
  - AZURE_OPENAI_ENDPOINT + AZURE_OPENAI_KEY (for Azure OpenAI)

Falling back to basic heuristic extraction...

================================================================================
Test Case 1: Charlie Barnet - Skyliner (Piano Conductor)
================================================================================

Extracted Metadata:
  Title: A CHARLIE BARNET Original
  Composer: Unknown
  Arranger: Unknown
  Instrument: Unknown
  Style: Unknown
  Confidence: low
...
```

## Test Cases Included

### 1. Big Band Jazz
**Input**: Charlie Barnet's "Skyliner" for Piano Conductor
- Complex metadata with title, composer, arranger
- Tests style detection (Swing)
- Tests instrument parsing (Piano Conductor)

### 2. Swing Standard
**Input**: Glenn Miller's "In the Mood" for Alto Sax
- Arranged by Jerry Gray
- Tests composer vs arranger distinction
- Tests tempo marking style detection

### 3. Latin Music
**Input**: Tito Puente's "Oye Como Va" for Trombone
- Carlos Santana arrangement
- Tests Cha Cha style detection
- Tests numbered instrument parts (2nd Trombone)

### 4. Tango
**Input**: Astor Piazzolla's "Libertango" for Violin
- Tests classical/tango crossover
- Tests "Tango Nuevo" style detection
- Tests string instrument detection

## Interpreting Results

### High Confidence
- Found 3+ metadata fields clearly
- Title, instrument, and composer all detected
- Usually indicates good OCR quality

### Medium Confidence
- Found 2 metadata fields
- Partial information extracted
- May need manual review

### Low Confidence
- Found 1 or fewer fields
- Basic extraction only
- Likely needs manual filename editing

## Troubleshooting

### "No LLM API key found"

**Problem**: Environment variable not set.

**Solution**:
```powershell
# Windows PowerShell - Choose ONE:
[System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key', 'User')
[System.Environment]::SetEnvironmentVariable('ANTHROPIC_API_KEY', 'your-key', 'User')
```

Then **restart PowerShell** and run test again.

### "Connection error" or "Timeout"

**Problem**: No internet or API endpoint unreachable.

**Solution**: Check internet connection. LLM APIs require network access.

### "401 Unauthorized"

**Problem**: Invalid or expired API key.

**Solution**: 
1. Verify API key is correct (no extra spaces)
2. For OpenAI: Check billing is enabled at https://platform.openai.com/
3. For Azure: Verify endpoint URL and deployment name

### "Metadata extraction failed"

**Problem**: LLM API returned unexpected response.

**Solution**: Check console for detailed error message. May need to:
- Update API key
- Check billing/credits
- Verify model deployment (Azure)

### Results show "Unknown" for everything

**Problem**: Either:
- LLM not configured (using fallback mode)
- OCR text is empty or unclear

**Solution**:
- Set up LLM API key for better results
- In production, improve image quality for better OCR

## What Success Looks Like

✅ **LLM detected**: "Using OPENAI API for metadata extraction"  
✅ **All test cases pass**: 4 pieces analyzed  
✅ **High confidence**: Most extractions show "high" confidence  
✅ **Accurate extraction**: Titles, composers, instruments all correct  
✅ **Clean filenames**: "Title - Instrument.pdf" format  
✅ **Catalog tables**: Both Markdown and CSV formatted correctly  

## Next Steps After Successful Test

1. **Run the main application**:
   ```bash
   python sheet_music_scanner.py
   ```

2. **Scan sheet music** as normal

3. **Click "Save PDF"** and watch for:
   - Console output showing extracted metadata
   - Suggested filename in save dialog
   - Automatic catalog update

4. **Check catalog files**:
   - `scanned_sheets/catalog.md`
   - `scanned_sheets/catalog.csv`

## Customizing Test Cases

You can edit `test_llm_extraction.py` to add your own test cases:

```python
# Add after existing test cases
print("\n" + "=" * 80)
print("Test Case 5: Your Custom Test")
print("=" * 80)

ocr_text_5 = """YOUR OCR TEXT HERE"""

metadata_5 = extractor.extract_metadata(ocr_text_5)
print("\nExtracted Metadata:")
print(f"  Title: {metadata_5['title']}")
print(f"  Composer: {metadata_5['composer']}")
# ... etc
```

## Cost of Running Test

**With OpenAI**: ~$0.0004 (4 test cases × $0.0001 each)  
**With Anthropic**: ~$0.0012 (4 test cases × $0.0003 each)  
**With fallback**: $0 (no API calls)

Basically **free** to run the test!

## Summary

This test script helps you:
- ✅ Verify LLM setup is correct
- ✅ See extraction in action
- ✅ Understand confidence levels
- ✅ Preview catalog format
- ✅ Identify setup issues

**Run it before scanning your first sheet music to ensure everything works!**
