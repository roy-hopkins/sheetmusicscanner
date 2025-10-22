# Changelog

All notable changes to Sheet Music Scanner will be documented in this file.

## [Unreleased]

### Added - Automatic LLM Metadata Extraction (Major Feature)

#### New Capabilities
- **Automatic metadata extraction** from scanned sheet music using AI (GPT-4/Claude)
- **5 metadata fields**: Title, Composer, Arranger, Instrument, Style
- **Interactive UI panel** with editable fields for user corrections
- **Confidence scoring** with visual indicators (✅ HIGH, ⚠️ MEDIUM, ❓ LOW)
- **Smart filename generation** using extracted metadata ("Title - Instrument.pdf")
- **Dual catalog formats**: Markdown table (`catalog.md`) and CSV (`catalog.csv`)
- **3 LLM provider options**: OpenAI GPT-4o-mini, Anthropic Claude 3 Haiku, Azure OpenAI

#### Workflow Enhancement
- Extraction **automatically triggers** when first page is captured
- All metadata fields are **fully editable** before saving
- Filename and catalog entries use the **user-edited metadata**
- Non-blocking async extraction with status updates

#### User Interface
- New metadata panel on right side with 5 editable fields:
  - Title
  - Composer
  - Arranger
  - Instrument
  - Style
- Confidence indicator showing extraction quality
- Status label showing extraction progress

#### Files Added
- `llm_metadata_extractor.py` - LLM integration module (418 lines)
- `docs/llm_metadata_extraction.md` - Complete technical reference
- `docs/llm_quick_start.md` - 5-minute setup guide
- `docs/automatic_metadata_workflow.md` - User workflow guide
- `docs/AUTOMATIC_WORKFLOW_IMPLEMENTATION.md` - Implementation summary
- `docs/image_processing_reference.md` - Image settings reference
- `FEATURE_COMPLETE.md` - Feature completion status

#### Files Modified
- `sheet_music_scanner.py` - Enhanced with automatic metadata extraction
  - Added `current_metadata` tracking dictionary
  - Added 5 UI metadata fields (StringVar + Entry widgets)
  - Added `auto_extract_metadata()` method for automatic extraction
  - Added `_generate_filename_from_metadata()` helper method
  - Enhanced `save_pdf()` to use edited metadata from UI
  - Modified `capture_page()` to trigger extraction on first page
- `README.md` - Updated with automatic extraction features
- `QUICK_REFERENCE.md` - Updated with metadata extraction quick reference

#### Dependencies (Optional)
- `openai` - For OpenAI GPT-4 integration
- `anthropic` - For Anthropic Claude integration
- `requests` - For Azure OpenAI API calls

#### Configuration
Environment variables for LLM API setup:
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key
- `AZURE_OPENAI_ENDPOINT` - Azure OpenAI endpoint URL
- `AZURE_OPENAI_API_KEY` - Azure OpenAI API key
- `AZURE_OPENAI_DEPLOYMENT` - Azure OpenAI deployment name
- `AZURE_OPENAI_API_VERSION` - Azure OpenAI API version (optional)

#### Cost Analysis
Extremely affordable with GPT-4o-mini:
- 1 sheet: ~$0.0001
- 100 sheets: ~$0.01
- 1000 sheets: ~$0.10
- Most users: < $1/year

#### Documentation
Comprehensive documentation suite:
- Quick start guide (5 minutes to first extraction)
- Complete workflow guide with examples
- Technical reference with all API options
- Troubleshooting guide
- Real-world example sessions
- Cost analysis

#### Testing Status
- ✅ Code compiles without errors
- ✅ UI components verified
- ✅ Auto-trigger mechanism confirmed
- ✅ Method integration validated
- ⏳ Live testing with sheet music pending
- ⏳ End-to-end workflow validation pending

#### Breaking Changes
None - Feature is fully backward compatible

#### Migration Guide
No migration needed - Feature works alongside existing functionality

#### Known Issues
None identified during development

#### Future Enhancements (Potential)
- Batch extraction for multiple sheets
- Custom field templates
- Genre-specific prompts
- Historical catalog import
- Export to additional formats (JSON, XML)

---

## Previous Versions

### [Previous] - Core Features
- Webcam-based sheet music scanning
- Multi-page PDF creation
- Image processing and enhancement
- Page management and reordering
- Manual filename entry
- Basic catalog functionality

---

**Note**: This changelog follows [Keep a Changelog](https://keepachangelog.com/) format.
