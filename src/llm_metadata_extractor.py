"""
LLM-based metadata extraction for sheet music.
Uses an LLM to intelligently parse OCR text and extract structured metadata.
"""
import os
import json
from typing import Dict, Optional
import requests


class LLMMetadataExtractor:
    """Extract sheet music metadata using an LLM."""
    
    def __init__(self):
        """Initialize the LLM metadata extractor."""
        self.api_key = os.environ.get("OPENAI_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
        self.api_type = self._detect_api_type()
        
    def _detect_api_type(self) -> str:
        """Detect which API to use based on available keys."""
        if os.environ.get("OPENAI_API_KEY"):
            return "openai"
        elif os.environ.get("ANTHROPIC_API_KEY"):
            return "anthropic"
        elif os.environ.get("AZURE_OPENAI_ENDPOINT") and os.environ.get("AZURE_OPENAI_KEY"):
            return "azure"
        return "none"
    
    def extract_metadata(self, ocr_text: str) -> Dict[str, str]:
        """
        Extract metadata from OCR text using LLM.
        
        Args:
            ocr_text: Raw OCR text from sheet music
            
        Returns:
            Dictionary with keys:
            - title: Song/piece title
            - composer: Original composer
            - arranger: Arranger (if applicable)
            - instrument: Instrument this part is for
            - style: Musical style (e.g., "Swing", "Cha Cha", "Ballad")
            - filename: Suggested filename
            - confidence: "high", "medium", or "low"
        """
        if not ocr_text or not ocr_text.strip():
            return self._get_default_metadata()
        
        if self.api_type == "none":
            # Fallback to basic parsing if no LLM available
            return self._fallback_extraction(ocr_text)
        
        try:
            metadata = self._call_llm(ocr_text)
            return metadata
        except Exception as e:
            print(f"LLM extraction failed: {e}")
            return self._fallback_extraction(ocr_text)
    
    def _call_llm(self, ocr_text: str) -> Dict[str, str]:
        """Call the appropriate LLM API to extract metadata."""
        if self.api_type == "openai":
            return self._call_openai(ocr_text)
        elif self.api_type == "anthropic":
            return self._call_anthropic(ocr_text)
        elif self.api_type == "azure":
            return self._call_azure_openai(ocr_text)
        else:
            return self._fallback_extraction(ocr_text)
    
    def _call_openai(self, ocr_text: str) -> Dict[str, str]:
        """Call OpenAI API to extract metadata."""
        prompt = self._build_prompt(ocr_text)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "gpt-4o-mini",  # Fast and cheap model
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert at analyzing sheet music metadata. Extract information accurately and return only valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,  # Low temperature for consistent extraction
            "response_format": {"type": "json_object"}
        }
        
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        metadata = json.loads(content)
        
        # Ensure all required fields exist
        return self._normalize_metadata(metadata)
    
    def _call_anthropic(self, ocr_text: str) -> Dict[str, str]:
        """Call Anthropic Claude API to extract metadata."""
        prompt = self._build_prompt(ocr_text)
        
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "claude-3-haiku-20240307",  # Fast and cheap model
            "max_tokens": 1024,
            "temperature": 0.1,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=data,
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        content = result["content"][0]["text"]
        
        # Extract JSON from response (Claude may add explanation text)
        json_start = content.find("{")
        json_end = content.rfind("}") + 1
        if json_start >= 0 and json_end > json_start:
            metadata = json.loads(content[json_start:json_end])
        else:
            raise ValueError("No JSON found in Claude response")
        
        return self._normalize_metadata(metadata)
    
    def _call_azure_openai(self, ocr_text: str) -> Dict[str, str]:
        """Call Azure OpenAI API to extract metadata."""
        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
        api_key = os.environ.get("AZURE_OPENAI_KEY")
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
        
        # Validate configuration
        if not endpoint:
            raise ValueError("AZURE_OPENAI_ENDPOINT environment variable not set")
        if not api_key:
            raise ValueError("AZURE_OPENAI_KEY environment variable not set")
        
        print(f"\n🔧 Azure OpenAI Configuration:")
        print(f"  Endpoint: {endpoint}")
        print(f"  Deployment: {deployment}")
        print(f"  API Key: {'*' * 10}{api_key[-4:] if api_key else 'NOT SET'}")
        
        prompt = self._build_prompt(ocr_text)
        
        # Log the prompt to the console
        print(f"\n📝 Azure OpenAI prompt:\n{prompt}\n")
        
        headers = {
            "api-key": api_key,
            "Content-Type": "application/json"
        }
        
        data = {
            "messages": [
                {
                    "role": "system",
                    "content": "You are an expert at analyzing sheet music metadata. Extract information accurately and return only valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.1,
            "response_format": {"type": "json_object"}
        }
        
        url = f"{endpoint}/openai/deployments/{deployment}/chat/completions?api-version=2024-02-15-preview"
        
        print(f"🌐 Calling Azure OpenAI API...")
        print(f"  URL: {url}")
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        result = response.json()
        content = result["choices"][0]["message"]["content"]
        metadata = json.loads(content)
        
        return self._normalize_metadata(metadata)
    
    def _build_prompt(self, ocr_text: str) -> str:
        """Build the prompt for LLM metadata extraction."""
        return f"""Analyze this OCR text from sheet music and extract the following information:

OCR TEXT:
{ocr_text}

Extract and return ONLY a JSON object with these fields:
- title: The title of the song/piece (string)
- composer: The original composer (string, or "Unknown" if not found)
- arranger: The arranger (string, or "Unknown" if not found)
- instrument: The instrument this part is written for (string, or "Unknown" if not found)
- style: The musical style (e.g., "Swing", "Cha Cha", "Ballad", "Waltz", "March", "Tango", "Rhumba", etc.) (string, or "Unknown" if not found)
- confidence: Your confidence in the extraction - "high", "medium", or "low" (string)

Use either your knowledge or information on the web to search for accuracy of the title, composer and style and any other
information that might improve accuracy.

RULES:
1. For title: Look for the main song/piece title
2. For composer: Look for "by [Name]", "music by [Name]", "composed by [Name]", etc.
   Sometimes the names in the OCR text are in the wrong order so it is easy to get the
   arranger, lyricist, etc. confused with the composer so please use your knowledge of
   composers and arrangers for the piece with the given title to determine the most likely
   list of composers.
3. For arranger: Look for "arr. by [Name]", "arranged by [Name]", "arranger: [Name]", etc.
    Sometimes the names in the OCR text are in the wrong order so it is easy to get the
   composer, lyricist, etc. confused with the arranger so please use your knowledge of
   composers and arrangers for the piece with the given title to determine the most likely
   arranger.
4. For instrument: IMPORTANT - Include the part number if specified! Look for patterns like:
   - "1st Alto Saxophone" (not just "Alto Saxophone")
   - "2nd Bb Trumpet" (not just "Bb Trumpet")
   - "3rd Trombone" (not just "Trombone")
   - "First Tenor Sax" (not just "Tenor Sax")
   - If no part number is found, just use the instrument name (e.g., "Piano", "Guitar", "Violin")
   - Common patterns: "1st", "2nd", "3rd", "4th", "First", "Second", "Third", "Fourth", "I", "II", "III", "IV"
   - Examples: "1st Alto Sax", "2nd Bb Trumpet", "3rd Trombone", "4th Horn", "Alto Saxophone 1", "Trumpet 2"
   Regardless of the part number style in the original, create the output as "1st", "2nd", "3rd", etc.
   Please use your knowledge of instrument pitches to correct any errors in the instrument names. For example,
   there is no "B Clarinet" but there is a "Bb Clarinet". This would indicate the OCR missed a character,
   probably due to the font style. The instrument name should not be all in capital letters. For example,
   BASS should be changed to Bass
5. For style: Infer from the title, composer and arranger. Use your own knowledge or the web to determine the style. This could be something
   like "cha cha", "tango", "quickstep" or something more generic like "swing"
6. Use "Unknown" for any field you cannot determine with reasonable confidence
7. For confidence: "high" if you found 3+ fields clearly, "medium" if 2 fields, "low" if 1 or fewer
8. Return ONLY the JSON object, no additional text

Example output format:
{{
    "title": "Skyliner",
    "composer": "Charlie Barnet",
    "arranger": "Billy Moore Jnr",
    "instrument": "1st Alto Saxophone",
    "style": "Swing",
    "confidence": "high"
}}

Another example:
{{
    "title": "In the Mood",
    "composer": "Joe Garland",
    "arranger": "Unknown",
    "instrument": "2nd Bb Trumpet",
    "style": "Swing",
    "confidence": "high"
}}"""
    
    def _normalize_metadata(self, metadata: Dict) -> Dict[str, str]:
        """Normalize and validate metadata, adding derived fields."""
        # Ensure all required fields exist
        normalized = {
            "title": str(metadata.get("title", "Unknown")).strip(),
            "composer": str(metadata.get("composer", "Unknown")).strip(),
            "arranger": str(metadata.get("arranger", "Unknown")).strip(),
            "instrument": str(metadata.get("instrument", "Unknown")).strip(),
            "style": str(metadata.get("style", "Unknown")).strip(),
            "confidence": str(metadata.get("confidence", "low")).lower()
        }
        
        # Generate filename: "Title - Instrument" format
        filename = self._generate_filename(normalized)
        normalized["filename"] = filename
        
        return normalized
    
    def _generate_filename(self, metadata: Dict[str, str]) -> str:
        """Generate a clean filename from metadata."""
        title = metadata.get("title", "Unknown")
        instrument = metadata.get("instrument", "")
        
        # Build filename
        if title != "Unknown" and instrument and instrument != "Unknown":
            filename = f"{title} - {instrument}"
        elif title != "Unknown":
            filename = title
        elif instrument and instrument != "Unknown":
            filename = f"Untitled - {instrument}"
        else:
            filename = "sheet_music"
        
        # Clean filename: remove invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, "")
        
        # Limit length
        max_length = 200
        if len(filename) > max_length:
            filename = filename[:max_length].strip()
        
        # Add extension
        return f"{filename}.pdf"
    
    def _fallback_extraction(self, ocr_text: str) -> Dict[str, str]:
        """
        Fallback extraction using simple heuristics when LLM is not available.
        Very basic - just extracts first few lines as title.
        """
        lines = [line.strip() for line in ocr_text.split("\n") if line.strip()]
        
        title = "Unknown"
        if lines:
            # Try to find a title-like line (not too long, not all lowercase)
            for line in lines[:5]:
                if len(line) > 3 and len(line) < 100 and not line.islower():
                    title = line
                    break
        
        return {
            "title": title,
            "composer": "Unknown",
            "arranger": "Unknown",
            "instrument": "Unknown",
            "style": "Unknown",
            "filename": f"{title}.pdf" if title != "Unknown" else "sheet_music.pdf",
            "confidence": "low"
        }
    
    def _get_default_metadata(self) -> Dict[str, str]:
        """Get default metadata when no OCR text is available."""
        return {
            "title": "Unknown",
            "composer": "Unknown",
            "arranger": "Unknown",
            "instrument": "Unknown",
            "style": "Unknown",
            "filename": "sheet_music.pdf",
            "confidence": "low"
        }
    
    def format_catalog_entry_markdown(self, metadata: Dict[str, str]) -> str:
        """
        Format metadata as a markdown table row.
        
        Args:
            metadata: Metadata dictionary from extract_metadata()
            
        Returns:
            Markdown table row string
        """
        return (
            f"| {metadata['title']} "
            f"| {metadata['composer']} "
            f"| {metadata['arranger']} "
            f"| {metadata['instrument']} "
            f"| {metadata['style']} |"
        )
    
    def format_catalog_entry_csv(self, metadata: Dict[str, str]) -> str:
        """
        Format metadata as a CSV row.
        
        Args:
            metadata: Metadata dictionary from extract_metadata()
            
        Returns:
            CSV row string
        """
        # Escape quotes and commas
        def escape_csv(value: str) -> str:
            if "," in value or '"' in value or "\n" in value:
                return f'"{value.replace(chr(34), chr(34)+chr(34))}"'  # Escape quotes
            return value
        
        return (
            f"{escape_csv(metadata['title'])},"
            f"{escape_csv(metadata['composer'])},"
            f"{escape_csv(metadata['arranger'])},"
            f"{escape_csv(metadata['instrument'])},"
            f"{escape_csv(metadata['style'])}"
        )
    
    @staticmethod
    def get_catalog_header_markdown() -> str:
        """Get markdown table header for catalog."""
        return (
            "| Title | Composer | Arranger | Instrument | Style |\n"
            "|-------|----------|----------|------------|-------|"
        )
    
    @staticmethod
    def get_catalog_header_csv() -> str:
        """Get CSV header for catalog."""
        return "Title,Composer,Arranger,Instrument,Style"
