# DDR Report Generator - Applied AI Builder

## 🏆 Winning Solution Overview

An intelligent AI system that automatically converts raw inspection data and thermal reports into professional, client-ready Detailed Diagnostic Reports (DDR).

## ✨ Key Features

- **Multi-format Document Processing**: Handles PDFs, DOCX, images, and text files
- **AI-Powered Data Extraction**: Uses OpenAI/Claude to extract structured information
- **Intelligent Image Processing**: Extracts and analyzes thermal/inspection images
- **Smart Data Merging**: Resolves conflicts between inspection and thermal data
- **Professional Report Generation**: Creates PDF, HTML, and DOCX reports with embedded images
- **Robust Error Handling**: Gracefully handles missing or conflicting information

## 🚀 Quick Start

### Prerequisites

```bash
# Install Python 3.9+
# Install Tesseract OCR
# On Mac:
brew install tesseract
# On Ubuntu:
sudo apt-get install tesseract-ocr

# Set up API keys (optional - falls back to mock data)
export OPENAI_API_KEY="your-key-here"
# or
export ANTHROPIC_API_KEY="your-key-here"