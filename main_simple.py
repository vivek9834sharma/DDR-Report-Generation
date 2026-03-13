# main_simple.py
import os
import sys
import logging
from pathlib import Path
import pytesseract
import json
from datetime import datetime

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Set Tesseract path for Windows
possible_tesseract_paths = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
]
for path in possible_tesseract_paths:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        break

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

# Import modules
try:
    from src.document_processor import DocumentProcessor
    from src.image_extractor import ImageExtractor
    from src.data_extractor import DataExtractor
    logger.info("✅ Core modules imported successfully")
except ImportError as e:
    logger.error(f"❌ Import error: {e}")
    print(f"\n❌ Error importing modules: {e}")
    print("Please make sure all files are in the correct location.")
    sys.exit(1)

class SimpleReportGenerator:
    """Simple HTML report generator without WeasyPrint"""
    
    def create_html_report(self, data, output_path):
        """Create HTML report"""
        
        # Get current date and time
        now = datetime.now().strftime('%B %d, %Y at %I:%M %p')
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Detailed Diagnostic Report</title>
            <style>
                body {{ 
                    font-family: Arial, sans-serif; 
                    margin: 40px; 
                    background-color: #f5f5f5;
                }}
                .container {{
                    max-width: 1200px;
                    margin: 0 auto;
                    background-color: white;
                    padding: 30px;
                    box-shadow: 0 0 10px rgba(0,0,0,0.1);
                    border-radius: 10px;
                }}
                h1 {{ 
                    color: #1e3c72; 
                    text-align: center;
                    border-bottom: 3px solid #3498db;
                    padding-bottom: 20px;
                }}
                h2 {{ 
                    color: #2c3e50; 
                    border-bottom: 2px solid #3498db; 
                    padding-bottom: 10px;
                    margin-top: 30px;
                }}
                h3 {{
                    color: #34495e;
                    margin-top: 20px;
                }}
                .section {{ 
                    margin: 30px 0;
                    padding: 20px;
                    background-color: #f8f9fa;
                    border-radius: 8px;
                }}
                table {{ 
                    border-collapse: collapse; 
                    width: 100%; 
                    margin: 15px 0;
                }}
                th {{ 
                    background-color: #34495e; 
                    color: white; 
                    padding: 12px; 
                    text-align: left;
                }}
                td {{ 
                    padding: 10px; 
                    border: 1px solid #ddd; 
                }}
                tr:nth-child(even) {{ 
                    background-color: #f2f2f2; 
                }}
                .critical {{ 
                    color: #c0392b; 
                    font-weight: bold;
                    background-color: #fce4e4;
                    padding: 3px 8px;
                    border-radius: 3px;
                }}
                .high {{ 
                    color: #e67e22; 
                    font-weight: bold;
                    background-color: #fff0e0;
                    padding: 3px 8px;
                    border-radius: 3px;
                }}
                .medium {{ 
                    color: #f1c40f; 
                    font-weight: bold;
                    background-color: #fef9e7;
                    padding: 3px 8px;
                    border-radius: 3px;
                }}
                .low {{ 
                    color: #27ae60; 
                    font-weight: bold;
                    background-color: #e8f5e9;
                    padding: 3px 8px;
                    border-radius: 3px;
                }}
                .observation-box {{
                    background-color: white;
                    border-left: 4px solid #3498db;
                    padding: 15px;
                    margin: 15px 0;
                    border-radius: 0 8px 8px 0;
                }}
                .metadata {{
                    color: #7f8c8d;
                    font-size: 0.9em;
                    text-align: right;
                    margin-top: 20px;
                    padding-top: 10px;
                    border-top: 1px solid #eee;
                }}
                .missing-info {{
                    background-color: #fff3cd;
                    border-left: 4px solid #ffc107;
                    padding: 10px;
                    margin: 10px 0;
                }}
                .conflict-info {{
                    background-color: #f8d7da;
                    border-left: 4px solid #dc3545;
                    padding: 10px;
                    margin: 10px 0;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Detailed Diagnostic Report (DDR)</h1>
                <p style="text-align: center; color: #666;">Generated: {now}</p>
                
                <div class="section">
                    <h2>1. Property Issue Summary</h2>
                    {self._html_issue_summary(data)}
                </div>
                
                <div class="section">
                    <h2>2. Area-wise Observations</h2>
                    {self._html_area_observations(data)}
                </div>
                
                <div class="section">
                    <h2>3. Probable Root Cause</h2>
                    {self._html_root_cause(data)}
                </div>
                
                <div class="section">
                    <h2>4. Severity Assessment</h2>
                    {self._html_severity(data)}
                </div>
                
                <div class="section">
                    <h2>5. Recommended Actions</h2>
                    {self._html_recommendations(data)}
                </div>
                
                <div class="section">
                    <h2>6. Additional Notes</h2>
                    {self._html_notes(data)}
                </div>
                
                <div class="section">
                    <h2>7. Missing or Unclear Information</h2>
                    {self._html_missing(data)}
                </div>
                
                <div class="metadata">
                    <p>Report generated by DDR Report Generator v1.0</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Write HTML file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path
    
    def _html_issue_summary(self, data):
        """Generate HTML for issue summary"""
        issues = data.get('property_issues', [])
        if not issues:
            return "<p>No property issues identified.</p>"
        
        html = "<table><tr><th>Issue</th><th>Location</th><th>Severity</th></tr>"
        for issue in issues:
            severity_class = issue.get('severity', '').lower()
            html += f"<tr>"
            html += f"<td>{issue.get('issue', 'N/A')}</td>"
            html += f"<td>{issue.get('location', 'N/A')}</td>"
            html += f"<td class='{severity_class}'>{issue.get('severity', 'N/A')}</td>"
            html += f"</tr>"
        html += "</table>"
        return html
    
    def _html_area_observations(self, data):
        """Generate HTML for area observations"""
        observations = data.get('area_observations', [])
        if not observations:
            return "<p>No observations available.</p>"
        
        html = ""
        for obs in observations:
            severity_class = obs.get('severity', '').lower()
            html += f"<div class='observation-box'>"
            html += f"<h3>📍 Area: {obs.get('area', 'Not Specified')}</h3>"
            html += f"<p><strong>Observation:</strong> {obs.get('observation', 'Not Available')}</p>"
            html += f"<p><strong>Source:</strong> {obs.get('source', 'Not Specified')}</p>"
            
            if obs.get('thermal_findings'):
                html += f"<p><strong>🌡️ Thermal Findings:</strong> {obs['thermal_findings']}</p>"
            
            if obs.get('temperature_readings'):
                temps = obs['temperature_readings']
                html += f"<p><strong>Temperature:</strong> Min: {temps.get('min', 'N/A')}, "
                html += f"Max: {temps.get('max', 'N/A')}, Delta: {temps.get('delta', 'N/A')}</p>"
            
            if obs.get('root_cause') and obs['root_cause'] != 'Not Available':
                html += f"<p><strong>Root Cause:</strong> {obs['root_cause']}</p>"
            
            html += f"<p><strong>Severity:</strong> <span class='{severity_class}'>{obs.get('severity', 'Not Specified')}</span></p>"
            
            if obs.get('recommendations'):
                html += f"<p><strong>Recommendations:</strong> {obs['recommendations']}</p>"
            
            html += f"</div>"
        
        return html
    
    def _html_root_cause(self, data):
        """Generate HTML for root causes"""
        causes = []
        for obs in data.get('area_observations', []):
            if obs.get('root_cause') and obs['root_cause'] != 'Not Available':
                causes.append(f"<p><strong>{obs.get('area', 'Area')}:</strong> {obs['root_cause']}</p>")
        
        if causes:
            return "".join(causes)
        return "<p>Root cause information not available in source documents.</p>"
    
    def _html_severity(self, data):
        """Generate HTML for severity assessments"""
        html = "<table><tr><th>Area</th><th>Severity</th><th>Reasoning</th></tr>"
        for obs in data.get('area_observations', []):
            severity_class = obs.get('severity', '').lower()
            reasoning = self._get_severity_reasoning(obs)
            html += f"<tr>"
            html += f"<td>{obs.get('area', 'N/A')}</td>"
            html += f"<td class='{severity_class}'>{obs.get('severity', 'N/A')}</td>"
            html += f"<td>{reasoning}</td>"
            html += f"</tr>"
        html += "</table>"
        return html
    
    def _get_severity_reasoning(self, observation):
        """Generate reasoning for severity"""
        severity = observation.get('severity', '').lower()
        thermal = observation.get('thermal_findings', '')
        
        if severity == 'critical':
            if thermal:
                return f"Critical issue based on thermal anomaly: {thermal[:100]}..."
            return "Critical issue requiring immediate attention based on inspection findings"
        elif severity == 'high':
            return "High severity - requires prompt professional assessment"
        elif severity == 'medium':
            return "Medium severity - should be addressed in regular maintenance cycle"
        elif severity == 'low':
            return "Low severity - monitor during routine inspections"
        else:
            return "Severity assessment based on available data"
    
    def _html_recommendations(self, data):
        """Generate HTML for recommendations"""
        recommendations = []
        for obs in data.get('area_observations', []):
            area = obs.get('area', 'Area')
            if obs.get('recommendations'):
                recommendations.append(f"<p><strong>{area}:</strong> {obs['recommendations']}</p>")
            else:
                severity = obs.get('severity', '').lower()
                if severity == 'critical':
                    rec = f"Immediate professional inspection required for {area}"
                elif severity == 'high':
                    rec = f"Schedule professional assessment for {area} within 1 week"
                elif severity == 'medium':
                    rec = f"Plan maintenance for {area} within 1 month"
                else:
                    rec = f"Monitor {area} during routine inspections"
                recommendations.append(f"<p><strong>{area}:</strong> {rec}</p>")
        
        if recommendations:
            return "".join(recommendations)
        return "<p>No specific recommendations available.</p>"
    
    def _html_notes(self, data):
        """Generate HTML for additional notes"""
        conflicts = data.get('metadata', {}).get('conflicts', [])
        if conflicts:
            html = "<ul>"
            for conflict in conflicts:
                html += f"<li class='conflict-info'>{conflict}</li>"
            html += "</ul>"
            return html
        return "<p>No additional notes at this time.</p>"
    
    def _html_missing(self, data):
        """Generate HTML for missing information"""
        missing = []
        
        # Check for missing info from observations
        for obs in data.get('area_observations', []):
            if not obs.get('root_cause') or obs['root_cause'] == 'Not Available':
                missing.append(f"<li>Root cause not specified for {obs.get('area', 'Unknown Area')}</li>")
        
        if missing:
            return "<ul class='missing-info'>" + "".join(missing) + "</ul>"
        return "<p>All expected information is available.</p>"

class DDRReportGenerator:
    def __init__(self, config=None):
        self.config = config or {}
        try:
            self.document_processor = DocumentProcessor()
            self.image_extractor = ImageExtractor()
            self.data_extractor = DataExtractor()
            self.report_generator = SimpleReportGenerator()  # Use simple generator
            logger.info("🚀 DDR Report Generator initialized (Simple Mode)")
        except Exception as e:
            logger.error(f"❌ Error initializing components: {e}")
            raise
    
    def run(self, inspection_path, thermal_path):
        """Run the complete pipeline"""
        try:
            logger.info(f"📄 Processing inspection: {inspection_path}")
            logger.info(f"🌡️ Processing thermal: {thermal_path}")
            
            # Create output directories
            os.makedirs("output", exist_ok=True)
            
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
            
            # Step 4: Generate HTML report
            logger.info("📝 Generating HTML report...")
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = f"output/ddr_report_{timestamp}.html"
            report_path = self.report_generator.create_html_report(merged_data, output_path)
            
            logger.info(f"✅ Report generated: {report_path}")
            return report_path
            
        except Exception as e:
            logger.error(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return None
    
    def _merge_data(self, inspection_data, thermal_data):
        """Merge inspection and thermal data"""
        merged = {
            'property_issues': inspection_data.get('property_issues', []),
            'area_observations': inspection_data.get('area_observations', []),
            'metadata': {
                'conflicts': [],
                'missing_info': []
            }
        }
        
        # Add thermal data
        for thermal_obs in thermal_data.get('thermal_findings', []):
            area = thermal_obs.get('area', 'Unknown')
            
            # Check if area already exists
            existing = next(
                (obs for obs in merged['area_observations'] if obs.get('area', '').lower() == area.lower()),
                None
            )
            
            if existing:
                existing['thermal_findings'] = thermal_obs.get('findings', '')
                existing['temperature_readings'] = thermal_obs.get('temperature_readings', {})
                existing['source'] = 'inspection + thermal'
            else:
                merged['area_observations'].append({
                    'area': area,
                    'observation': 'Thermal anomaly detected',
                    'source': 'thermal only',
                    'thermal_findings': thermal_obs.get('findings', ''),
                    'temperature_readings': thermal_obs.get('temperature_readings', {}),
                    'severity': thermal_obs.get('severity', 'medium'),
                    'root_cause': 'Not Available',
                    'recommendations': 'Investigate thermal anomaly'
                })
        
        return merged

def main():
    print("="*60)
    print("🚀 DDR REPORT GENERATOR (Simple Mode)")
    print("="*60)
    print(f"📁 Working directory: {os.getcwd()}")
    print("="*60)
    
    # Check input files
    inspection_file = "input/sample_inspection.txt"
    thermal_file = "input/sample_thermal.txt"
    
    # Create input directory if it doesn't exist
    os.makedirs("input", exist_ok=True)
    
    if not os.path.exists(inspection_file):
        print(f"\n📝 Creating sample inspection file...")
        with open(inspection_file, 'w', encoding='utf-8') as f:
            f.write("""INSPECTION REPORT
Date: March 13, 2026
Inspector: John Smith
Property: 123 Main Street

AREA: Main Electrical Room
Observation: Circuit breaker panel shows signs of overheating. Discoloration on panel face.
Severity: High
Root Cause: Loose connection or overloaded circuit
Recommendation: Immediate inspection by licensed electrician required

AREA: HVAC Unit 3
Observation: Unusual noise coming from the unit. Vibration detected during operation.
Severity: Medium
Root Cause: Worn bearings
Recommendation: Schedule maintenance within 2 weeks""")
        print("✅ Created sample inspection file")
    
    if not os.path.exists(thermal_file):
        print(f"\n📝 Creating sample thermal file...")
        with open(thermal_file, 'w', encoding='utf-8') as f:
            f.write("""THERMAL INSPECTION REPORT
Date: March 13, 2026
Inspector: Sarah Johnson

AREA: Main Electrical Room
Thermal Finding: Elevated temperature detected on Circuit Breaker Panel A
Temperature Reading: 45.2°C (Delta 15°C from ambient)
Severity: Critical

AREA: HVAC Unit 3
Thermal Finding: Hot spot detected on compressor electrical connections
Temperature Reading: 52.8°C (Delta 17.7°C from ambient)
Severity: Critical""")
        print("✅ Created sample thermal file")
    
    print("\n" + "="*60)
    
    # Initialize and run
    try:
        generator = DDRReportGenerator()
        
        print("\n📄 Generating HTML report...")
        report_path = generator.run(
            inspection_path=inspection_file,
            thermal_path=thermal_file
        )
        
        if report_path and os.path.exists(report_path):
            print(f"\n✅ Report generated successfully!")
            print(f"📁 Location: {os.path.abspath(report_path)}")
            print("\n📂 Check the 'output' folder for your report!")
            
            # Open the report
            try:
                os.startfile(report_path)
                print("\n🌐 Opening report in your browser...")
            except:
                pass
        else:
            print("\n❌ Report generation failed")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()