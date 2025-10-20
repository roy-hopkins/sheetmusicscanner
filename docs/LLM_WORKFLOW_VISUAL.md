# 🎵 LLM Metadata Extraction - Visual Workflow Guide

## Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         USER SCANS SHEET MUSIC                          │
│  (Camera capture → Edge detection → Perspective correction → Pages)    │
└─────────────────────────────────────────────────────────────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                        USER CLICKS "SAVE PDF"                           │
└─────────────────────────────────────────────────────────────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                    🤖 AI METADATA EXTRACTION                            │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Step 1: Get First Page                                           │   │
│  │  • Load first page from page_manager                             │   │
│  │  • Apply image processing for better OCR                         │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                ↓                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Step 2: Extract Metadata Region                                  │   │
│  │  • Get top 30% of page (where title/composer info is)            │   │
│  │  • This region typically contains:                               │   │
│  │    - Title                                                        │   │
│  │    - Composer name                                                │   │
│  │    - Arranger                                                     │   │
│  │    - Instrument                                                   │   │
│  │    - Style/tempo markings                                         │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                ↓                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Step 3: Run OCR                                                   │   │
│  │  • Extract text using configured OCR engine:                      │   │
│  │    - Tesseract (local, fast)                                      │   │
│  │    - EasyOCR (local, better accuracy)                             │   │
│  │    - Azure Vision (cloud, best accuracy)                          │   │
│  │                                                                    │   │
│  │  Example OCR Output:                                              │   │
│  │  ┌────────────────────────────────────────────────────────┐       │   │
│  │  │ Please include this title on the list you send to...  │       │   │
│  │  │ A CHARLIE BARNET Original                             │       │   │
│  │  │ SKYLINER                                               │       │   │
│  │  │ Arr. by BILLY MOORE Jnr.                              │       │   │
│  │  │ By CHARLIE BARNET                                      │       │   │
│  │  │ PIANO CONDUCTOR & ACCORDION GUIDE                     │       │   │
│  │  └────────────────────────────────────────────────────────┘       │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                ↓                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Step 4: Send to LLM API                                           │   │
│  │                                                                    │   │
│  │  ┌──────────────┐                                                 │   │
│  │  │ Build Prompt │                                                 │   │
│  │  └──────────────┘                                                 │   │
│  │         │                                                          │   │
│  │         │  "Analyze this OCR text from sheet music and            │   │
│  │         │   extract:                                               │   │
│  │         │   - title                                                │   │
│  │         │   - composer                                             │   │
│  │         │   - arranger                                             │   │
│  │         │   - instrument                                           │   │
│  │         │   - style                                                │   │
│  │         │   Return JSON only..."                                   │   │
│  │         ↓                                                          │   │
│  │  ┌─────────────────────────────────────┐                          │   │
│  │  │  Call LLM API                       │                          │   │
│  │  │  • OpenAI (GPT-4o-mini)             │                          │   │
│  │  │  • Anthropic (Claude 3 Haiku)       │                          │   │
│  │  │  • Azure OpenAI (GPT-4)             │                          │   │
│  │  └─────────────────────────────────────┘                          │   │
│  │         ↓                                                          │   │
│  │  ┌─────────────────────────────────────┐                          │   │
│  │  │  LLM Response (JSON)                │                          │   │
│  │  │  {                                   │                          │   │
│  │  │    "title": "Skyliner",              │                          │   │
│  │  │    "composer": "Charlie Barnet",     │                          │   │
│  │  │    "arranger": "Billy Moore Jnr",    │                          │   │
│  │  │    "instrument": "Piano Conductor",  │                          │   │
│  │  │    "style": "Swing",                 │                          │   │
│  │  │    "confidence": "high"              │                          │   │
│  │  │  }                                   │                          │   │
│  │  └─────────────────────────────────────┘                          │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                ↓                                         │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │ Step 5: Generate Filename                                         │   │
│  │  • Format: "Title - Instrument.pdf"                               │   │
│  │  • Result: "Skyliner - Piano Conductor.pdf"                       │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                    💾 SAVE DIALOG APPEARS                               │
│                                                                           │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │  Save PDF as:                                                   │     │
│  │  ┌──────────────────────────────────────────────────────────┐   │     │
│  │  │ Skyliner - Piano Conductor.pdf                 ◄ PRE-FILLED│   │     │
│  │  └──────────────────────────────────────────────────────────┘   │     │
│  │                                                                  │     │
│  │  [User can accept or edit filename]                             │     │
│  │                                                                  │     │
│  │  [ Save ]  [ Cancel ]                                            │     │
│  └────────────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                       📄 PDF SAVED                                      │
│  File: "Skyliner - Piano Conductor.pdf"                                 │
└─────────────────────────────────────────────────────────────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                  📚 CATALOG AUTOMATICALLY UPDATED                       │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │  catalog.md (Markdown Table)                                     │   │
│  │  ┌────────────────────────────────────────────────────────────┐  │   │
│  │  │ # Sheet Music Catalog                                      │  │   │
│  │  │                                                             │  │   │
│  │  │ | Title    | Composer       | Arranger       | Instr... │  │   │
│  │  │ |----------|----------------|----------------|------... │  │   │
│  │  │ | Skyliner | Charlie Barnet | Billy Moore Jr | Pian... │  │   │
│  │  │                                                             │  │   │
│  │  └────────────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │  catalog.csv (For Excel/Sheets)                                  │   │
│  │  ┌────────────────────────────────────────────────────────────┐  │   │
│  │  │ Title,Composer,Arranger,Instrument,Style                   │  │   │
│  │  │ Skyliner,Charlie Barnet,Billy Moore Jnr,Piano Con...,Swing │  │   │
│  │  └────────────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                         ✅ DONE!                                        │
│  • PDF saved with intelligent filename                                  │
│  • Catalog updated with metadata                                        │
│  • Ready for next sheet                                                 │
└─────────────────────────────────────────────────────────────────────────┘
```

## Console Output Example

```
🤖 AI Metadata Extraction:
  Title: Skyliner
  Composer: Charlie Barnet
  Arranger: Billy Moore Jnr
  Instrument: Piano Conductor
  Style: Swing
  Confidence: high

Generating PDF...
PDF saved: D:\scanned_sheets\Skyliner - Piano Conductor.pdf
✅ Catalog updated: D:\scanned_sheets\catalog.md
```

## What Each Component Does

### 1. Image Processor
- **Input**: Raw scanned page
- **Processing**: Contrast, whitening, sharpening
- **Output**: Clean, OCR-ready image

### 2. Text Extractor (OCR)
- **Input**: Processed image (metadata region)
- **Processing**: Character recognition
- **Output**: Raw text string
- **Engines**: Tesseract / EasyOCR / Azure Vision

### 3. LLM Metadata Extractor
- **Input**: Raw OCR text
- **Processing**: AI analysis and structured extraction
- **Output**: JSON with title, composer, arranger, instrument, style
- **APIs**: OpenAI / Anthropic / Azure OpenAI

### 4. Filename Generator
- **Input**: Metadata JSON
- **Processing**: Format as "Title - Instrument.pdf"
- **Output**: Clean, valid filename

### 5. Catalog Manager
- **Input**: Metadata JSON
- **Processing**: Format as table row
- **Output**: Appends to catalog.md and catalog.csv

## Data Flow

```
Raw Image
    ↓ [Image Processor]
Clean Image
    ↓ [Text Extractor - OCR]
Raw Text: "SKYLINER\nArr. by BILLY MOORE Jnr.\n..."
    ↓ [LLM Metadata Extractor]
Structured Data: {
    "title": "Skyliner",
    "composer": "Charlie Barnet",
    "arranger": "Billy Moore Jnr",
    "instrument": "Piano Conductor",
    "style": "Swing"
}
    ↓ [Filename Generator]
Filename: "Skyliner - Piano Conductor.pdf"
    ↓ [PDF Generator]
PDF File: "Skyliner - Piano Conductor.pdf"
    ↓ [Catalog Manager]
catalog.md + catalog.csv updated
```

## Cost Breakdown

```
Per Sheet:
┌──────────────────────────────────────┐
│ OCR (if using Azure):  ~$0.0005      │
│ LLM Analysis:          ~$0.0001      │
│ Total:                 ~$0.0006      │
└──────────────────────────────────────┘

For 100 Sheets:
┌──────────────────────────────────────┐
│ OCR (if using Azure):  ~$0.05        │
│ LLM Analysis:          ~$0.01        │
│ Total:                 ~$0.06        │
└──────────────────────────────────────┘

For 1000 Sheets:
┌──────────────────────────────────────┐
│ OCR (if using Azure):  ~$0.50        │
│ LLM Analysis:          ~$0.10        │
│ Total:                 ~$0.60        │
└──────────────────────────────────────┘

Note: Using Tesseract (free) reduces cost to just LLM!
```

## Processing Time

```
Typical Processing Time per Sheet:
┌──────────────────────────────────────┐
│ OCR Extraction:        0.5-2 sec     │
│ LLM API Call:          0.5-1 sec     │
│ PDF Generation:        0.2-0.5 sec   │
│ Total:                 1-3.5 sec     │
└──────────────────────────────────────┘

Most of the time is waiting for APIs.
Local processing (image/PDF) is very fast.
```

## Error Handling

```
┌─────────────────────────────────────────┐
│ No OCR Text                             │
│  → Falls back to "sheet_music.pdf"      │
└─────────────────────────────────────────┘
                ↓
┌─────────────────────────────────────────┐
│ No LLM Configured                       │
│  → Uses basic heuristic extraction      │
│  → Lower confidence                     │
└─────────────────────────────────────────┘
                ↓
┌─────────────────────────────────────────┐
│ LLM API Error                           │
│  → Falls back to heuristic extraction   │
│  → Logs error to console                │
└─────────────────────────────────────────┘
                ↓
┌─────────────────────────────────────────┐
│ Catalog Update Error                    │
│  → PDF still saved successfully         │
│  → Warning logged to console            │
│  → Can manually update catalog later    │
└─────────────────────────────────────────┘
```

## Confidence Levels

```
HIGH Confidence (3+ fields detected):
┌────────────────────────────────────────┐
│ ✅ Title: "Skyliner"                   │
│ ✅ Composer: "Charlie Barnet"          │
│ ✅ Arranger: "Billy Moore Jnr"         │
│ ✅ Instrument: "Piano Conductor"       │
│ ✅ Style: "Swing"                      │
└────────────────────────────────────────┘

MEDIUM Confidence (2 fields detected):
┌────────────────────────────────────────┐
│ ✅ Title: "Unknown Piece"              │
│ ❓ Composer: "Unknown"                 │
│ ✅ Instrument: "Alto Saxophone"        │
│ ❓ Style: "Unknown"                    │
└────────────────────────────────────────┘

LOW Confidence (0-1 fields detected):
┌────────────────────────────────────────┐
│ ✅ Title: "Untitled"                   │
│ ❓ Composer: "Unknown"                 │
│ ❓ Instrument: "Unknown"               │
│ ❓ Style: "Unknown"                    │
└────────────────────────────────────────┘
```

## Catalog Growth

```
Session 1: Scan 5 sheets
┌─────────────────────────────────────────────────────────────┐
│ catalog.md created                                          │
│ - 5 entries                                                 │
└─────────────────────────────────────────────────────────────┘

Session 2: Scan 3 more sheets
┌─────────────────────────────────────────────────────────────┐
│ catalog.md updated                                          │
│ - 5 + 3 = 8 entries                                         │
└─────────────────────────────────────────────────────────────┘

Session 3: Scan 7 more sheets
┌─────────────────────────────────────────────────────────────┐
│ catalog.md updated                                          │
│ - 8 + 7 = 15 entries                                        │
└─────────────────────────────────────────────────────────────┘

Catalog grows automatically with each save!
```

## Integration Points

```
┌──────────────────────────────────────────────────────┐
│           SHEET MUSIC SCANNER APP                    │
│                                                       │
│  ┌────────────────────────────────────────────────┐  │
│  │  Existing Components                           │  │
│  │  • webcam_capture.py                           │  │
│  │  • image_processor.py                          │  │
│  │  • page_manager.py                             │  │
│  │  • text_extractor.py (OCR)                     │  │
│  │  • pdf_generator.py                            │  │
│  └────────────────────────────────────────────────┘  │
│                        ↓                              │
│  ┌────────────────────────────────────────────────┐  │
│  │  NEW: LLM Integration                          │  │
│  │  • llm_metadata_extractor.py                   │  │
│  │  • Catalog management (_update_catalog)        │  │
│  │  • Filename suggestion                         │  │
│  └────────────────────────────────────────────────┘  │
│                        ↓                              │
│  ┌────────────────────────────────────────────────┐  │
│  │  Output                                        │  │
│  │  • PDF with intelligent filename               │  │
│  │  • catalog.md (Markdown table)                 │  │
│  │  • catalog.csv (Excel-compatible)              │  │
│  └────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────┘
```

## Summary

This visual guide shows:

✅ **Complete workflow** from scan to catalog  
✅ **Data transformations** at each step  
✅ **Component interactions** and integration points  
✅ **Error handling** and fallback strategies  
✅ **Cost breakdown** and processing time  
✅ **Confidence levels** and quality indicators  

**The system is designed to be robust, fast, and affordable while providing intelligent automation!** 🎵🤖
