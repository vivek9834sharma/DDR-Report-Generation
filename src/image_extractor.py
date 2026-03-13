"""
Image extraction and analysis module
"""

import logging
from pathlib import Path
from typing import List, Dict, Any
import fitz  # PyMuPDF
from PIL import Image
import cv2
import numpy as np
import hashlib

logger = logging.getLogger(__name__)

class ImageExtractor:
    """
    Handles extraction and analysis of images from documents
    """
    
    def __init__(self):
        self.extracted_images = []
    
    def extract_images(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Extract images from document
        
        Args:
            file_path: Path to document
            
        Returns:
            List of extracted images with metadata
        """
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            return self._extract_single_image(file_path)
        else:
            logger.warning(f"Image extraction not supported for {file_path.suffix}")
            return []
    
    def _extract_from_pdf(self, file_path: Path) -> List[Dict[str, Any]]:
        """Extract images from PDF using PyMuPDF"""
        images = []
        
        try:
            pdf_document = fitz.open(file_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    xref = img[0]
                    base_image = pdf_document.extract_image(xref)
                    
                    if base_image:
                        image_data = {
                            'path': self._save_image(base_image, file_path, page_num, img_index),
                            'page': page_num + 1,
                            'index': img_index,
                            'type': 'pdf_image',
                            'caption': self._extract_caption(page, img_index),
                            'dimensions': base_image.get('width', 0), 
                            'file_size': len(base_image.get('image', b'')),
                            'hash': self._generate_image_hash(base_image.get('image', b''))
                        }
                        
                        # Analyze image content
                        image_data['analysis'] = self._analyze_image_content(image_data['path'])
                        
                        images.append(image_data)
            
            pdf_document.close()
            
        except Exception as e:
            logger.error(f"Error extracting images from PDF: {str(e)}")
        
        return images
    
    def _extract_single_image(self, file_path: Path) -> List[Dict[str, Any]]:
        """Process a single image file"""
        try:
            image_data = {
                'path': str(file_path),
                'type': 'standalone',
                'caption': self._generate_caption_from_filename(file_path),
                'analysis': self._analyze_image_content(str(file_path))
            }
            return [image_data]
        except Exception as e:
            logger.error(f"Error processing image: {str(e)}")
            return []
    
    def _save_image(self, base_image: Dict, original_path: Path, 
                    page_num: int, img_index: int) -> str:
        """Save extracted image to disk"""
        output_dir = Path("output/extracted_images")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        filename = f"{original_path.stem}_p{page_num+1}_img{img_index}.png"
        output_path = output_dir / filename
        
        # Save image
        image_bytes = base_image['image']
        with open(output_path, 'wb') as img_file:
            img_file.write(image_bytes)
        
        return str(output_path)
    
    def _extract_caption(self, page, img_index: int) -> str:
        """Extract caption near image (simplified approach)"""
        # In a real implementation, you'd use layout analysis or ML
        # to find captions near images
        return f"Figure {img_index + 1}"
    
    def _generate_image_hash(self, image_bytes: bytes) -> str:
        """Generate hash for image deduplication"""
        return hashlib.md5(image_bytes).hexdigest()
    
    def _generate_caption_from_filename(self, file_path: Path) -> str:
        """Generate caption from filename"""
        return file_path.stem.replace('_', ' ').title()
    
    def _analyze_image_content(self, image_path: str) -> Dict[str, Any]:
        """
        Analyze image content to determine type and relevance
        """
        analysis = {
            'type': 'unknown',
            'has_temperature_data': False,
            'is_thermal': False,
            'confidence': 0.5
        }
        
        try:
            img = cv2.imread(image_path)
            if img is None:
                return analysis
            
            # Convert to RGB for analysis
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Check if image might be thermal (color palette detection)
            analysis['is_thermal'] = self._detect_thermal_image(img)
            
            # Look for text/temperature values
            analysis['has_temperature_data'] = self._detect_temperature_text(img)
            
            # Classify image type
            analysis['type'] = self._classify_image(img)
            
            # Set confidence based on analysis
            if analysis['is_thermal']:
                analysis['confidence'] = 0.9
            elif analysis['type'] == 'inspection_photo':
                analysis['confidence'] = 0.8
            else:
                analysis['confidence'] = 0.6
            
        except Exception as e:
            logger.error(f"Error analyzing image: {str(e)}")
        
        return analysis
    
    def _detect_thermal_image(self, img: np.ndarray) -> bool:
        """
        Detect if image is a thermal image based on color palette
        """
        # Convert to HSV for color analysis
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Typical thermal palettes: hot colors (reds/oranges) and cold (blues)
        # This is a simplified detection
        red_mask = cv2.inRange(hsv, (0, 50, 50), (10, 255, 255))
        orange_mask = cv2.inRange(hsv, (11, 50, 50), (20, 255, 255))
        yellow_mask = cv2.inRange(hsv, (21, 50, 50), (30, 255, 255))
        blue_mask = cv2.inRange(hsv, (100, 50, 50), (130, 255, 255))
        
        # Calculate percentage of thermal-like colors
        total_pixels = img.shape[0] * img.shape[1]
        thermal_pixels = cv2.countNonZero(red_mask) + cv2.countNonZero(orange_mask) + \
                        cv2.countNonZero(yellow_mask) + cv2.countNonZero(blue_mask)
        
        thermal_ratio = thermal_pixels / total_pixels
        
        return thermal_ratio > 0.3  # Threshold for thermal detection
    
    def _detect_temperature_text(self, img: np.ndarray) -> bool:
        """
        Detect if image contains temperature readings
        """
        # Use OCR to find temperature patterns
        try:
            text = pytesseract.image_to_string(img)
            # Look for temperature patterns (e.g., "25.5°C", "78°F")
            temp_pattern = r'\d+\.?\d*\s*[°]\s*[CF]'
            matches = re.findall(temp_pattern, text)
            return len(matches) > 0
        except:
            return False
    
    def _classify_image(self, img: np.ndarray) -> str:
        """
        Classify image type (thermal, inspection photo, document scan)
        """
        # Basic classification logic
        # In production, you'd use a trained model
        
        if self._detect_thermal_image(img):
            return 'thermal'
        
        # Check if it looks like a photo (more color variation)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        std_dev = np.std(gray)
        
        if std_dev > 50:  # High variation suggests photo
            return 'inspection_photo'
        else:
            return 'document_scan'
    
    def is_relevant_to_area(self, image_data: Dict[str, Any], area: str) -> bool:
        """
        Determine if image is relevant to a specific area
        """
        if not image_data.get('path'):
            return False
        
        # Check filename/caption for area mention
        area_keywords = area.lower().split()
        caption = image_data.get('caption', '').lower()
        filename = Path(image_data['path']).stem.lower()
        
        # Simple keyword matching
        for keyword in area_keywords:
            if keyword in caption or keyword in filename:
                return True
        
        # Also check if it's a thermal image when dealing with thermal findings
        if image_data.get('analysis', {}).get('is_thermal'):
            return True
        
        return False