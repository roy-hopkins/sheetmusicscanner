"""
Test script for LLM metadata extraction.
Demonstrates how the LLM extracts structured metadata from OCR text.
"""
from llm_metadata_extractor import LLMMetadataExtractor


def test_llm_extraction():
    """Test LLM metadata extraction with sample OCR text."""
    
    extractor = LLMMetadataExtractor()
    
    # Check if LLM API is available
    if extractor.api_type == "none":
        print("⚠️  No LLM API key found!")
        print("\nTo use LLM extraction, set one of these environment variables:")
        print("  - OPENAI_API_KEY (for OpenAI GPT-4)")
        print("  - ANTHROPIC_API_KEY (for Claude)")
        print("  - AZURE_OPENAI_ENDPOINT + AZURE_OPENAI_KEY (for Azure OpenAI)")
        print("\nFalling back to basic heuristic extraction...\n")
    else:
        print(f"✅ Using {extractor.api_type.upper()} API for metadata extraction\n")
    
    # Test case 1: Your actual example
    print("=" * 80)
    print("Test Case 1: Charlie Barnet - Skyliner (Piano Conductor)")
    print("=" * 80)
    
    ocr_text_1 = """Please include this title on the list you send to the PERFORMING RIGHT SOCIETY'S
1
A CHARLIE BARNET Original
SKYLINER
Arr. by BILLY MOORE Jnr.
RECORDED on BRUNSWICH 03601
By CHARLIE BARNET
PIANO CONDUCTOR & ACCORDION GUIDE
Piano Solo ad lib.
-
11
Db+
Dh9
D56"""
    
    metadata_1 = extractor.extract_metadata(ocr_text_1)
    print("\nExtracted Metadata:")
    print(f"  Title: {metadata_1['title']}")
    print(f"  Composer: {metadata_1['composer']}")
    print(f"  Arranger: {metadata_1['arranger']}")
    print(f"  Instrument: {metadata_1['instrument']}")
    print(f"  Style: {metadata_1['style']}")
    print(f"  Confidence: {metadata_1['confidence']}")
    print(f"\nSuggested Filename: {metadata_1['filename']}")
    print(f"\nMarkdown Table Row:")
    print(extractor.format_catalog_entry_markdown(metadata_1))
    print(f"\nCSV Row:")
    print(extractor.format_catalog_entry_csv(metadata_1))
    
    # Test case 2: Alto Saxophone part
    print("\n" + "=" * 80)
    print("Test Case 2: Glenn Miller - In the Mood (Alto Sax)")
    print("=" * 80)
    
    ocr_text_2 = """IN THE MOOD
By Joe Garland
Arranged by Jerry Gray
1st Alto Saxophone
Swing ♩=144
© 1939 Shapiro, Bernstein & Co."""
    
    metadata_2 = extractor.extract_metadata(ocr_text_2)
    print("\nExtracted Metadata:")
    print(f"  Title: {metadata_2['title']}")
    print(f"  Composer: {metadata_2['composer']}")
    print(f"  Arranger: {metadata_2['arranger']}")
    print(f"  Instrument: {metadata_2['instrument']}")
    print(f"  Style: {metadata_2['style']}")
    print(f"  Confidence: {metadata_2['confidence']}")
    print(f"\nSuggested Filename: {metadata_2['filename']}")
    print(f"\nMarkdown Table Row:")
    print(extractor.format_catalog_entry_markdown(metadata_2))
    
    # Test case 3: Latin style music
    print("\n" + "=" * 80)
    print("Test Case 3: Tito Puente - Oye Como Va (Trombone)")
    print("=" * 80)
    
    ocr_text_3 = """OYE COMO VA
Music by Tito Puente
Arr. by Carlos Santana
2nd Trombone
Cha Cha ♩=128
Moderato"""
    
    metadata_3 = extractor.extract_metadata(ocr_text_3)
    print("\nExtracted Metadata:")
    print(f"  Title: {metadata_3['title']}")
    print(f"  Composer: {metadata_3['composer']}")
    print(f"  Arranger: {metadata_3['arranger']}")
    print(f"  Instrument: {metadata_3['instrument']}")
    print(f"  Style: {metadata_3['style']}")
    print(f"  Confidence: {metadata_3['confidence']}")
    print(f"\nSuggested Filename: {metadata_3['filename']}")
    
    # Test case 4: Tango
    print("\n" + "=" * 80)
    print("Test Case 4: Astor Piazzolla - Libertango (Violin)")
    print("=" * 80)
    
    ocr_text_4 = """LIBERTANGO
Composed by Astor Piazzolla
Violin I
Tango Nuevo
Tempo di Tango ♩=132"""
    
    metadata_4 = extractor.extract_metadata(ocr_text_4)
    print("\nExtracted Metadata:")
    print(f"  Title: {metadata_4['title']}")
    print(f"  Composer: {metadata_4['composer']}")
    print(f"  Arranger: {metadata_4['arranger']}")
    print(f"  Instrument: {metadata_4['instrument']}")
    print(f"  Style: {metadata_4['style']}")
    print(f"  Confidence: {metadata_4['confidence']}")
    print(f"\nSuggested Filename: {metadata_4['filename']}")
    
    # Generate complete catalog table
    print("\n" + "=" * 80)
    print("Complete Catalog Table (Markdown Format)")
    print("=" * 80)
    print(extractor.get_catalog_header_markdown())
    print(extractor.format_catalog_entry_markdown(metadata_1))
    print(extractor.format_catalog_entry_markdown(metadata_2))
    print(extractor.format_catalog_entry_markdown(metadata_3))
    print(extractor.format_catalog_entry_markdown(metadata_4))
    
    print("\n" + "=" * 80)
    print("Complete Catalog Table (CSV Format)")
    print("=" * 80)
    print(extractor.get_catalog_header_csv())
    print(extractor.format_catalog_entry_csv(metadata_1))
    print(extractor.format_catalog_entry_csv(metadata_2))
    print(extractor.format_catalog_entry_csv(metadata_3))
    print(extractor.format_catalog_entry_csv(metadata_4))
    
    print("\n" + "=" * 80)
    print("✅ Testing Complete!")
    print("=" * 80)


if __name__ == "__main__":
    test_llm_extraction()
