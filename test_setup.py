# test_setup.py
import sys
import importlib

print("="*60)
print("🔍 TESTING DDR REPORT GENERATOR SETUP")
print("="*60)
print(f"📍 Python version: {sys.version}")
print(f"📍 Working directory: {sys.path[0]}")
print("="*60)

packages = [
    "PyPDF2",
    "docx",
    "PIL",
    "cv2",
    "numpy",
    "reportlab",
    "markdown",
    "fitz",  # PyMuPDF
    "pytesseract",
    "openai",
    "anthropic"
]

print("\n📦 CHECKING INSTALLED PACKAGES:")
print("-" * 40)

for package in packages:
    try:
        if package == "cv2":
            import cv2
            print(f"✅ opencv-python: {cv2.__version__}")
        elif package == "PIL":
            from PIL import Image, __version__
            print(f"✅ Pillow: {__version__}")
        elif package == "fitz":
            import fitz
            print(f"✅ PyMuPDF: {fitz.version}")
        elif package == "reportlab":
            import reportlab
            print(f"✅ reportlab: {reportlab.Version}")
        else:
            module = importlib.import_module(package)
            version = getattr(module, '__version__', 'unknown')
            print(f"✅ {package}: {version}")
    except ImportError as e:
        print(f"❌ {package}: NOT INSTALLED")
    except Exception as e:
        print(f"⚠️ {package}: Error - {e}")

print("\n📁 CHECKING FOLDER STRUCTURE:")
print("-" * 40)

folders = ['input', 'src', 'tests', 'output', 'sample_output']
for folder in folders:
    if os.path.exists(folder):
        print(f"✅ {folder}/ exists")
    else:
        print(f"⚠️ {folder}/ missing (will be created when needed)")

print("\n" + "="*60)
print("✅ SETUP CHECK COMPLETE!")
print("="*60)

input("\nPress Enter to exit...")