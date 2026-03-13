"""
Main orchestrator for DDR Report Generation System
Handles the entire workflow from document input to final report
"""

import os
import logging
from pathlib import Path
from typing import Dict, Any
import json
from datetime import datetime

from src.document_processor import DocumentProcessor
from src.image_extractor import ImageExtractor
from src.data_extractor import DataExtractor
from src.report_generator import ReportGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DDRReportGenerator:
    """
    Main class orchestrating the entire DDR report generation process
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the report generator with necessary components
        
        Args:
            config: Configuration dictionary for customizing behavior
        """
        self.config = config or {}
        self.document_processor = DocumentProcessor()
        self.image_extractor = ImageExtractor()
        self.data_extractor = DataExtractor()
        self.report_generator = ReportGenerator()
        
        logger.info("DDR Report Generator initialized")
    
    def process_documents(self, inspection_path: str, thermal_path: str) -> Dict[str, Any]:
        """
        Process both input documents and generate structured data
        
        Args:
            inspection_path: Path to inspection report document
            thermal_path: Path to thermal images document
            
        Returns:
            Structured data dictionary containing all extracted information
        """
        try:
            logger.info(f"Processing inspection report: {inspection_path}")
            logger.info(f"Processing thermal report: {thermal_path}")
            
            # Step 1: Extract text from documents
            inspection_text = self.document_processor.extract_text(inspection_path)
            thermal_text = self.document_processor.extract_text(thermal_path)
            
            # Step 2: Extract images
            inspection_images = self.image_extractor.extract_images(inspection_path)
            thermal_images = self.image_extractor.extract_images(thermal_path)
            
            # Step 3: Extract structured data using AI
            inspection_data = self.data_extractor.extract_inspection_data(inspection_text)
            thermal_data = self.data_extractor.extract_thermal_data(thermal_text)
            
            # Step 4: Merge and reconcile data
            merged_data = self._merge_data(inspection_data, thermal_data)
            
            # Step 5: Match images to observations
            merged_data['images'] = self._match_images_to_observations(
                merged_data, 
                inspection_images + thermal_images
            )
            
            logger.info("Document processing completed successfully")
            return merged_data
            
        except Exception as e:
            logger.error(f"Error processing documents: {str(e)}")
            raise
    
    def _merge_data(self, inspection_data: Dict, thermal_data: Dict) -> Dict:
        """
        Intelligently merge inspection and thermal data, handling conflicts
        
        Args:
            inspection_data: Extracted data from inspection report
            thermal_data: Extracted data from thermal report
            
        Returns:
            Merged data dictionary
        """
        merged = {
            'property_issues': [],
            'area_observations': [],
            'metadata': {
                'conflicts': [],
                'missing_info': []
            }
        }
        
        # Merge area observations
        all_areas = set()
        
        # Add inspection data
        for obs in inspection_data.get('area_observations', []):
            area = obs.get('area')
            all_areas.add(area)
            merged['area_observations'].append({
                'area': area,
                'observation': obs.get('description'),
                'source': 'inspection',
                'thermal_findings': None,
                'severity': obs.get('severity'),
                'root_cause': obs.get('root_cause')
            })
        
        # Add thermal data and check for conflicts
        for thermal_obs in thermal_data.get('thermal_findings', []):
            area = thermal_obs.get('area')
            all_areas.add(area)
            
            # Check if area exists in inspection data
            existing_obs = next(
                (obs for obs in merged['area_observations'] if obs['area'] == area),
                None
            )
            
            if existing_obs:
                # Add thermal data to existing observation
                existing_obs['thermal_findings'] = thermal_obs.get('findings')
                existing_obs['thermal_images'] = thermal_obs.get('image_references')
                
                # Check for conflicts in severity
                if existing_obs.get('severity') != thermal_obs.get('severity'):
                    merged['metadata']['conflicts'].append({
                        'area': area,
                        'field': 'severity',
                        'inspection_value': existing_obs.get('severity'),
                        'thermal_value': thermal_obs.get('severity'),
                        'resolution': 'Using higher severity for safety'
                    })
                    # Resolve conflict by taking higher severity
                    existing_obs['severity'] = max(
                        self._severity_to_number(existing_obs.get('severity')),
                        self._severity_to_number(thermal_obs.get('severity'))
                    )
            else:
                # Add new observation from thermal data
                merged['area_observations'].append({
                    'area': area,
                    'observation': 'Detected via thermal imaging',
                    'source': 'thermal',
                    'thermal_findings': thermal_obs.get('findings'),
                    'thermal_images': thermal_obs.get('image_references'),
                    'severity': thermal_obs.get('severity'),
                    'root_cause': 'Not Available'
                })
        
        # Check for missing information
        for obs in merged['area_observations']:
            if not obs.get('root_cause'):
                merged['metadata']['missing_info'].append({
                    'area': obs['area'],
                    'field': 'root_cause',
                    'note': 'Not specified in source documents'
                })
        
        return merged
    
    def _severity_to_number(self, severity: str) -> int:
        """Convert severity string to numeric value for comparison"""
        severity_map = {
            'critical': 3,
            'high': 3,
            'medium': 2,
            'low': 1,
            'minor': 1
        }
        return severity_map.get(severity.lower() if severity else '', 1)
    
    def _match_images_to_observations(self, data: Dict, images: list) -> Dict:
        """
        Match extracted images to relevant observations using AI
        
        Args:
            data: Merged observation data
            images: List of extracted images
            
        Returns:
            Dictionary mapping images to observations
        """
        image_matches = {}
        
        for obs in data['area_observations']:
            area = obs['area']
            relevant_images = []
            
            for img in images:
                # Use image metadata and content to determine relevance
                if self.image_extractor.is_relevant_to_area(img, area):
                    relevant_images.append({
                        'path': img['path'],
                        'caption': img.get('caption', f"Thermal image of {area}"),
                        'confidence': img.get('confidence', 0.8)
                    })
            
            if relevant_images:
                image_matches[area] = relevant_images[:2]  # Limit to top 2 images
            else:
                image_matches[area] = [{'path': None, 'caption': 'Image Not Available'}]
        
        return image_matches
    
    def generate_report(self, data: Dict[str, Any], output_format: str = 'pdf') -> str:
        """
        Generate the final DDR report
        
        Args:
            data: Structured data for report generation
            output_format: Desired output format (pdf, html, docx)
            
        Returns:
            Path to generated report
        """
        logger.info(f"Generating DDR report in {output_format} format")
        
        # Generate timestamp for unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"output/ddr_report_{timestamp}.{output_format}"
        
        # Create output directory if it doesn't exist
        os.makedirs("output", exist_ok=True)
        
        # Generate report
        report_path = self.report_generator.create_report(
            data=data,
            output_path=output_path,
            format=output_format
        )
        
        logger.info(f"Report generated successfully: {report_path}")
        return report_path
    
    def run(self, inspection_path: str, thermal_path: str, output_format: str = 'pdf') -> str:
        """
        Complete end-to-end report generation pipeline
        
        Args:
            inspection_path: Path to inspection report
            thermal_path: Path to thermal report
            output_format: Desired output format
            
        Returns:
            Path to generated report
        """
        try:
            # Step 1: Process documents
            data = self.process_documents(inspection_path, thermal_path)
            
            # Step 2: Generate report
            report_path = self.generate_report(data, output_format)
            
            # Step 3: Save intermediate data for debugging/analysis
            self._save_debug_data(data)
            
            return report_path
            
        except Exception as e:
            logger.error(f"Error in report generation pipeline: {str(e)}")
            raise
    
    def _save_debug_data(self, data: Dict):
        """Save intermediate data for debugging purposes"""
        debug_path = "output/debug_data.json"
        with open(debug_path, 'w') as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Debug data saved to {debug_path}")

if __name__ == "__main__":
    # Example usage
    generator = DDRReportGenerator()
    
    report_path = generator.run(
        inspection_path="input/inspection_report.pdf",
        thermal_path="input/thermal_report.pdf",
        output_format="pdf"
    )
    
    print(f"Report generated: {report_path}")