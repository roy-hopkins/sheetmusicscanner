# Quick Reference: Automatic Metadata Extraction

## 🚀 Quick Start (5 Minutes)

1. **Set up LLM API** (one-time):
   ```powershell
   [System.Environment]::SetEnvironmentVariable('OPENAI_API_KEY', 'your-key', 'User')
   ```
   Restart PowerShell, then run: `python sheet_music_scanner.py`

2. **Scan first page** → Press **Space**
3. **Wait 2-3 seconds** → Fields auto-populate! ✨
4. **Review/edit** → Correct if needed
5. **Scan remaining pages** → Press **Space** for each
6. **Save** → Press **Ctrl+S**

**Done! Filename suggested, catalog updated automatically!**

---

## 📋 UI Metadata Fields (Right Panel)

```
📋 Sheet Music Metadata
─────────────────────────
Title:      [____________]  ← AI fills this
Composer:   [____________]  ← AI fills this
Arranger:   [____________]  ← AI fills this
Instrument: [____________]  ← AI fills this
Style:      [____________]  ← AI fills this
─────────────────────────
✅ Confidence: HIGH
```

**All fields are editable!** Click to change any field.

---

## ⚡ What Happens Automatically

### When You Scan Page 1:
1. ✅ OCR extracts text from top of page
2. ✅ LLM analyzes the text
3. ✅ UI fields populate (2-3 seconds)
4. ✅ Confidence indicator shows quality
5. ✅ Status shows "Ready for review"

### When You Press Ctrl+S:
1. ✅ Reads metadata from UI fields
2. ✅ Generates filename: **"Title - Instrument.pdf"**
3. ✅ Creates PDF
4. ✅ Updates `catalog.md` (Markdown table)
5. ✅ Updates `catalog.csv` (Excel-compatible)

---

## 🎯 Confidence Levels

| Icon | Level | Meaning | Action |
|------|-------|---------|--------|
| ✅ | **HIGH** | 3+ fields detected | Usually perfect! |
| ⚠️ | **MEDIUM** | 2 fields detected | Check "Unknown" fields |
| ❓ | **LOW** | ≤1 field detected | Manual entry needed |

---

## ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| **Space** | Capture page (auto-extracts on first) |
| **Ctrl+S** | Save PDF + update catalog |
| **Delete** | Delete selected page |
| **Escape** | Stop scanning |

---

## 📁 Output Files

### Suggested Filename
Format: **"Title - Instrument.pdf"**

**Examples:**
- `Skyliner - Piano Conductor.pdf`
- `In the Mood - 1st Alto Saxophone.pdf`
- `Oye Como Va - 2nd Trombone.pdf`

### Catalog Files (in `scanned_sheets/`)

**`catalog.md`** (Markdown):
```markdown
| Title | Composer | Arranger | Instrument | Style |
|-------|----------|----------|------------|-------|
| Skyliner | Charlie Barnet | Billy Moore Jnr | Piano Conductor | Swing |
```

**`catalog.csv`** (Excel):
```csv
Title,Composer,Arranger,Instrument,Style
Skyliner,Charlie Barnet,Billy Moore Jnr,Piano Conductor,Swing
```

---

## 🔧 Common Edits

| AI Output | Your Edit | Why |
|-----------|-----------|-----|
| `in the mood` | `In the Mood` | Capitalization |
| `1ST BB TRUMPET` | `1st Bb Trumpet` | Formatting |
| `Unknown` | `Actual Name` | Missing info |
| `Piano Conductor` | `Piano/Accordion` | Multiple instruments |

---

## ❓ Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Fields empty | Check OCR installed, LLM API set up |
| Wrong metadata | **Edit the fields** - they're editable! |
| Low confidence (❓) | Manual review recommended |
| "⚠️ OCR not available" | Install Tesseract/EasyOCR/Azure |
| API error | Check API key, internet connection |

---

## 💡 Pro Tips

1. **First page matters** - Ensure title/composer visible
2. **Use good lighting** - Better OCR = better extraction
3. **Enable whitening** - Improves text recognition
4. **Quick review** - Takes 5 seconds, ensures perfection
5. **Fields persist** - Scan all pages before saving

---

## 📊 Typical Session (35 seconds for 4-page piece)

```
00:00 - Start app, click "Start Scanning"
00:05 - Position page 1, press Space
00:08 - 🤖 Metadata extracts (automatic)
00:10 - Quick review (looks good!)
00:15 - Scan page 2 (Space)
00:20 - Scan page 3 (Space)
00:25 - Scan page 4 (Space)
00:30 - Press Ctrl+S
00:32 - Accept filename, click Save
00:35 - ✅ Done! PDF + catalog updated
```

---

## 🎵 Example Extractions

### Jazz Big Band
```
OCR Text:
"SKYLINER / By CHARLIE BARNET / 1st Bb TRUMPET"

↓ AI Extracts ↓

Title:      Skyliner
Composer:   Charlie Barnet
Instrument: 1st Bb Trumpet
Style:      Swing
✅ Confidence: HIGH
```

### Latin
```
OCR Text:
"OYE COMO VA / Tito Puente / Arr. Carlos Santana / Trombone"

↓ AI Extracts ↓

Title:      Oye Como Va
Composer:   Tito Puente
Arranger:   Carlos Santana
Instrument: Trombone
Style:      Latin
✅ Confidence: HIGH
```

### Classical
```
OCR Text:
"Symphony No. 5 / Beethoven / Violin I / Allegro con brio"

↓ AI Extracts ↓

Title:      Symphony No. 5
Composer:   Beethoven
Instrument: Violin I
Style:      Classical
⚠️ Confidence: MEDIUM (arranger unknown)
```

---

## 💰 Cost Reference

| Sheets | OpenAI Cost | Anthropic Cost |
|--------|-------------|----------------|
| 1 sheet | $0.0001 | $0.0003 |
| 10 sheets | $0.001 | $0.003 |
| 100 sheets | $0.01 | $0.03 |
| 1000 sheets | $0.10 | $0.30 |

**Basically free!** Most users spend **< $1/year**.

---

## 📚 Full Documentation

- **Workflow Guide**: `docs/automatic_metadata_workflow.md`
- **5-Minute Setup**: `docs/llm_quick_start.md`
- **Complete Reference**: `docs/llm_metadata_extraction.md`
- **Implementation Details**: `docs/AUTOMATIC_WORKFLOW_IMPLEMENTATION.md`

---

## 🎉 Summary

### Three Things to Remember:

1. **Automatic** - Extraction happens on first page scan
2. **Editable** - All fields can be corrected
3. **Cataloged** - Markdown + CSV auto-updated

**That's it! Happy scanning! 🎵📚**
