# main_windows.py
import os
import sys
import logging
from pathlib import Path
import pytesseract

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set Tesseract path for Windows
possible_tesseract_paths = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
]
for path in possible_tesseract_paths:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        break

# Import local modules
from src.document_processor import DocumentProcessor
from src.image_extractor import ImageExtractor
from src.data_extractor import DataExtractor
from src.report_generator import ReportGenerator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ddr_generator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DDRReportGenerator:
    def __init__(self, config=None):
        self.config = config or {}
        self.document_processor = DocumentProcessor()
        self.image_extractor = ImageExtractor()
        self.data_extractor = DataExtractor()
        self.report_generator = ReportGenerator()
        logger.info("🚀 DDR Report Generator initialized")
    
    def run(self, inspection_path, thermal_path, output_format='html'):
        """Run the complete pipeline"""
        try:
            logger.info(f"📄 Processing inspection: {inspection_path}")
            logger.info(f"🌡️ Processing thermal: {thermal_path}")
            
            # Create output directories
            os.makedirs("output", exist_ok=True)
            os.makedirs("output/extracted_images", exist_ok=True)
            
            # Step 1: Extract text from documents
            logger.info("📖 Extracting text from documents...")
            inspection_text = self.document_processor.extract_text(inspection_path)
            thermal_text = self.document_processor.extract_text(thermal_path)
            
            # Step 2: Extract data using AI
            logger.info("🤖 Extracting structured data with AI...")
            inspection_data = self.data_extractor.extract_inspection_data(inspection_text)
            thermal_data = self.data_extractor.extract_thermal_data(thermal_text)
            
            # Step 3: Merge data
            logger.info("🔄 Merging inspection and thermal data...")
            merged_data = self._merge_data(inspection_data, thermal_data)
            
            # Step 4: Generate report
            logger.info(f"📝 Generating {output_format.upper()} report...")
            output_path = f"output/ddr_report.{output_format}"
            report_path = self.report_generator.create_report(
                data=merged_data,
                output_path=output_path,
                format=output_format
            )
            
            logger.info(f"✅ Report generated: {report_path}")
            return report_path
            
        except Exception as e:
            logger.error(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def _merge_data(self, inspection_data, thermal_data):
        """Simple merge function"""
        merged = {
            'property_issues': inspection_data.get('property_issues', []),
            'area_observations': inspection_data.get('area_observations', []),
            'metadata': {
                'conflicts': [],
                'missing_info': []
            },
            'images': {}
        }
        
        # Add thermal data
        for thermal_obs in thermal_data.get('thermal_findings', []):
            area = thermal_obs.get('area', 'Unknown')
            
            # Check if area already exists
            existing = next(
                (obs for obs in merged['area_observations'] if obs.get('area') == area),
                None
            )
            
            if existing:
                existing['thermal_findings'] = thermal_obs.get('findings', '')
            else:
                merged['area_observations'].append({
                    'area': area,
                    'observation': 'Thermal anomaly detected',
                    'source': 'thermal',
                    'thermal_findings': thermal_obs.get('findings', ''),
                    'severity': thermal_obs.get('severity', 'medium'),
                    'root_cause': 'Not Available',
                    'recommendations': 'Investigate thermal anomaly'
                })
        
        return merged

def main():
    print("="*60)
    print("🚀 DDR REPORT GENERATOR FOR WINDOWS")
    print("="*60)
    
    # Check input files
    inspection_file = "input/sample_inspection.txt"
    thermal_file = "input/sample_thermal.txt"
    
    if not os.path.exists(inspection_file):
        print(f"\n❌ File not found: {inspection_file}")
        print("\nPlease add your inspection report to the 'input' folder")
        print("Creating sample file for testing...")
        
        # Create sample inspection file
        with open(inspection_file, 'w') as f:
            f.write("""INSPECTION REPORT
Date: March 13, 2026
Inspector: John Smith
Property: 123 Main Street

AREA: Main Electrical Room
Observation: Circuit breaker panel shows signs of overheating
Severity: High
Root Cause: Loose connection
Recommendation: Immediate inspection required

AREA: HVAC Unit 3
Observation: Unusual noise from the unit
Severity: Medium
Root Cause: Worn bearings
Recommendation: Schedule maintenance""")
        print("✅ Created sample inspection file")
    
    if not os.path.exists(thermal_file):
        print(f"\n❌ File not found: {thermal_file}")
        print("Creating sample file for testing...")
        
        # Create sample thermal file
        with open(thermal_file, 'w') as f:
            f.write("""THERMAL INSPECTION REPORT

AREA: Main Electrical Room
Finding: Elevated temperature detected on Circuit Breaker Panel A
Temperature: 45.2°C (Delta 15°C)
Severity: Critical

AREA: HVAC Unit 3
Finding: Hot spot on compressor connections
Temperature: 52.8°C (Delta 17.7°C)
Severity: Critical""")
        print("✅ Created sample thermal file")
    
    print("\n" + "="*60)
    
    # Initialize and run
    generator = DDRReportGenerator()
    
    # Generate HTML report
    print("\n📄 Generating HTML report...")
    html_report = generator.run(
        inspection_path=inspection_file,
        thermal_path=thermal_file,
        output_format='html'
    )
    
    if html_report and os.path.exists(html_report):
        print(f"\n✅ Report generated successfully!")
        print(f"📁 Location: {os.path.abspath(html_report)}")
        print("\n📂 Check the 'output' folder for your report!")
        print("\nTo view the report:")
        print(f"1. Open File Explorer")
        print(f"2. Navigate to: D:\\ddr_report_generator\\output")
        print(f"3. Double-click: ddr_report.html")
    else:
        print("\n❌ Report generation failed")
        print("Check the error messages above")

if __name__ == "__main__":
    main()