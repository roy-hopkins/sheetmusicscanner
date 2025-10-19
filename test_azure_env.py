"""
Test script to check Azure environment variables.
Run this to diagnose Azure OCR setup issues.
"""
import os

print("="*60)
print("Azure Computer Vision Environment Variable Check")
print("="*60)

endpoint = os.environ.get("AZURE_VISION_ENDPOINT")
key = os.environ.get("AZURE_VISION_KEY")

print(f"\nAZURE_VISION_ENDPOINT: ", end="")
if endpoint:
    print(f"✓ SET: {endpoint}")
else:
    print("✗ NOT SET")

print(f"AZURE_VISION_KEY: ", end="")
if key:
    # Don't print the full key for security
    print(f"✓ SET: {key[:10]}...{key[-4:]} (length: {len(key)})")
else:
    print("✗ NOT SET")

print("\n" + "="*60)

if endpoint and key:
    print("✓ Both variables are set correctly!")
    print("\nYou can now use Azure Computer Vision OCR.")
    print("\nNext steps:")
    print("1. Close and restart the Sheet Music Scanner app")
    print("2. Click 'OCR Settings'")
    print("3. Select 'Azure AI Vision (Cloud)'")
    print("4. Click 'Test' to verify connection")
    print("5. Click 'Apply' to save")
else:
    print("✗ Environment variables are NOT set properly!")
    print("\n" + "="*60)
    print("SOLUTION:")
    print("="*60)
    
    if not endpoint and not key:
        print("\nNeither variable is set. Choose one method:\n")
    elif not endpoint:
        print("\nAZURE_VISION_ENDPOINT is missing.\n")
    else:
        print("\nAZURE_VISION_KEY is missing.\n")
    
    print("METHOD 1: Set in current PowerShell session (temporary)")
    print("-" * 60)
    print('$env:AZURE_VISION_ENDPOINT = "https://your-resource.cognitiveservices.azure.com/"')
    print('$env:AZURE_VISION_KEY = "your-key-here"')
    print("python test_azure_env.py")
    print("\nNote: These only last until you close PowerShell")
    
    print("\n" + "="*60)
    print("METHOD 2: Set permanently (recommended)")
    print("-" * 60)
    print("1. Press Win + R")
    print("2. Type: sysdm.cpl")
    print("3. Press Enter")
    print("4. Click 'Advanced' tab")
    print("5. Click 'Environment Variables'")
    print("6. Under 'User variables', click 'New'")
    print("7. Add AZURE_VISION_ENDPOINT and AZURE_VISION_KEY")
    print("8. Click OK on all dialogs")
    print("9. CLOSE PowerShell completely and open a new one")
    print("10. Run: python test_azure_env.py")
    
    print("\n" + "="*60)
    print("Where to get your Azure credentials:")
    print("-" * 60)
    print("1. Go to: https://portal.azure.com")
    print("2. Find your Computer Vision resource")
    print("3. Click 'Keys and Endpoint' in left menu")
    print("4. Copy KEY 1 and Endpoint URL")
    
    print("\n" + "="*60)
    print("For detailed setup guide, see:")
    print("  docs/azure_simplified_guide.md")
    print("="*60)

print()
