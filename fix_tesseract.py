# fix_tesseract.py
import pytesseract
import os
import subprocess

print("="*60)
print("🔧 TESSERACT PATH FIXER FOR WINDOWS")
print("="*60)

# Common Tesseract installation paths
possible_paths = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    r'C:\Users\%USERNAME%\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'
]

# Replace %USERNAME% with actual username
username = os.environ.get('USERNAME', '')
possible_paths = [p.replace('%USERNAME%', username) for p in possible_paths]

found = False
tesseract_path = None

print("\n🔍 Searching for Tesseract...")
print("-" * 40)

for path in possible_paths:
    if os.path.exists(path):
        print(f"✅ Found at: {path}")
        tesseract_path = path
        found = True
        break

if not found:
    print("❌ Tesseract not found in common locations")
    print("\nPlease enter the path to tesseract.exe")
    print("(or press Enter to skip OCR features)")
    custom_path = input("Path: ").strip()
    
    if custom_path and os.path.exists(custom_path):
        tesseract_path = custom_path
        print(f"✅ Using: {tesseract_path}")
        found = True

if found:
    # Set the path
    pytesseract.pytesseract.tesseract_cmd = tesseract_path
    
    # Test it
    print("\n🧪 Testing Tesseract...")
    try:
        version = subprocess.check_output([tesseract_path, '--version'], 
                                         stderr=subprocess.STDOUT).decode()
        first_line = version.split('\n')[0]
        print(f"✅ Tesseract version: {first_line}")
        
        # Test actual OCR
        from PIL import Image, ImageDraw, ImageFont
        import numpy as np
        
        # Create a simple test image
        img = Image.new('RGB', (200, 50), color='white')
        d = ImageDraw.Draw(img)
        d.text((10, 10), "Test 123", fill='black')
        
        # Try OCR
        text = pytesseract.image_to_string(img)
        print(f"✅ OCR Test: '{text.strip()}'")
        print("✅ Tesseract is working correctly!")
        
    except Exception as e:
        print(f"❌ Tesseract test failed: {e}")
        print("\n💡 TIPS:")
        print("1. Make sure Tesseract is installed")
        print("2. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("3. Run installer and check 'Add to PATH'")
else:
    print("\n⚠️  Tesseract not configured. OCR features will be limited.")
    print("💡 Download from: https://github.com/UB-Mannheim/tesseract/wiki")

print("\n" + "="*60)
input("Press Enter to exit...")