# test_imports.py
print("Testing imports...")

try:
    import pytesseract
    print("✅ pytesseract installed")
except ImportError as e:
    print(f"❌ pytesseract not installed: {e}")

try:
    import cv2
    print("✅ opencv-python installed")
except ImportError as e:
    print(f"❌ opencv-python not installed: {e}")

try:
    from PIL import Image
    print("✅ Pillow installed")
except ImportError as e:
    print(f"❌ Pillow not installed: {e}")

try:
    import PyPDF2
    print("✅ PyPDF2 installed")
except ImportError as e:
    print(f"❌ PyPDF2 not installed: {e}")

print("\n✅ Import test complete!")