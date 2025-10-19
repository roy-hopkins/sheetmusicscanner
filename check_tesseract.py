"""
Helper script to check Tesseract OCR installation and provide instructions.
"""
import sys
import os

try:
    import pytesseract
    print("✓ pytesseract Python package is installed")
except ImportError:
    print("✗ pytesseract is not installed")
    print("  Install with: pip install pytesseract")
    sys.exit(1)

# Try to get Tesseract version
try:
    version = pytesseract.get_tesseract_version()
    print(f"✓ Tesseract OCR engine is installed (version {version})")
    print(f"  Tesseract path: {pytesseract.pytesseract.tesseract_cmd}")
    
    # Try to get languages
    try:
        langs = pytesseract.get_languages()
        print(f"✓ Available OCR languages: {', '.join(langs)}")
    except:
        print("  Note: Could not retrieve language list")
    
    print("\n✅ OCR is ready to use!")
    
except Exception as e:
    print(f"✗ Tesseract OCR engine is NOT installed or not found")
    print(f"  Error: {e}")
    print("\n" + "="*60)
    print("INSTALLATION INSTRUCTIONS FOR WINDOWS:")
    print("="*60)
    print("\n1. Download Tesseract OCR installer:")
    print("   https://github.com/UB-Mannheim/tesseract/wiki")
    print("\n2. Run the installer (choose default settings)")
    print("   Typical location: C:\\Program Files\\Tesseract-OCR\\tesseract.exe")
    print("\n3. After installation, add Tesseract to your PATH, OR")
    print("   Update config.json to include:")
    print('   "tesseract_path": "C:\\\\Program Files\\\\Tesseract-OCR\\\\tesseract.exe"')
    print("\n4. Restart the sheet music scanner application")
    print("="*60)
