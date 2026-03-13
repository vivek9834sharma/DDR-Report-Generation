"""
Professional report generation module
"""

import logging
from pathlib import Path
from typing import Dict, Any, List
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import markdown
from weasyprint import HTML
import os

logger = logging.getLogger(__name__)

class ReportGenerator:
    """
    Generates professional DDR reports in multiple formats
    """
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for professional look"""
        
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.HexColor('#1e3c72'),
            alignment=TA_CENTER
        ))
        
        # Section heading style
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#2c3e50'),
            borderWidth=1,
            borderColor=colors.HexColor('#3498db'),
            borderPadding=(5, 0, 5, 10)
        ))
        
        # Subsection style
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceBefore=15,
            spaceAfter=5,
            textColor=colors.HexColor('#34495e')
        ))
        
        # Normal text with better spacing
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            leading=14
        ))
        
        # Severity styles
        self.styles.add(ParagraphStyle(
            name='SeverityCritical',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.red,
            backColor=colors.pink
        ))
        
        self.styles.add(ParagraphStyle(
            name='SeverityHigh',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.orange
        ))
        
        self.styles.add(ParagraphStyle(
            name='SeverityMedium',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.gold
        ))
        
        self.styles.add(ParagraphStyle(
            name='SeverityLow',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.green
        ))
    
    def create_report(self, data: Dict[str, Any], output_path: str, format: str = 'pdf') -> str:
        """
        Create report in specified format
        
        Args:
            data: Structured report data
            output_path: Path to save report
            format: Output format (pdf, html, docx)
            
        Returns:
            Path to generated report
        """
        if format.lower() == 'pdf':
            return self._create_pdf_report(data, output_path)
        elif format.lower() == 'html':
            return self._create_html_report(data, output_path)
        elif format.lower() == 'docx':
            return self._create_docx_report(data, output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _create_pdf_report(self, data: Dict[str, Any], output_path: str) -> str:
        """Create professional PDF report"""
        
        # Create output directory if needed
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build story (content)
        story = []
        
        # Title
        story.append(Paragraph(
            "Detailed Diagnostic Report (DDR)",
            self.styles['CustomTitle']
        ))
        
        # Report metadata
        story.append(Paragraph(
            f"Report Generated: {datetime.now().strftime('%B %d, %Y %I:%M %p')}",
            self.styles['CustomNormal']
        ))
        story.append(Spacer(1, 20))
        
        # 1. Property Issue Summary
        story.append(Paragraph("1. Property Issue Summary", self.styles['SectionHeading']))
        self._add_issue_summary(story, data)
        story.append(Spacer(1, 20))
        
        # 2. Area-wise Observations
        story.append(Paragraph("2. Area-wise Observations", self.styles['SectionHeading']))
        self._add_area_observations(story, data)
        story.append(Spacer(1, 20))
        
        # 3. Probable Root Cause
        story.append(Paragraph("3. Probable Root Cause", self.styles['SectionHeading']))
        self._add_root_cause(story, data)
        story.append(Spacer(1, 20))
        
        # 4. Severity Assessment
        story.append(Paragraph("4. Severity Assessment", self.styles['SectionHeading']))
        self._add_severity_assessment(story, data)
        story.append(Spacer(1, 20))
        
        # 5. Recommended Actions
        story.append(Paragraph("5. Recommended Actions", self.styles['SectionHeading']))
        self._add_recommendations(story, data)
        story.append(Spacer(1, 20))
        
        # 6. Additional Notes
        story.append(Paragraph("6. Additional Notes", self.styles['SectionHeading']))
        self._add_additional_notes(story, data)
        story.append(Spacer(1, 20))
        
        # 7. Missing or Unclear Information
        story.append(Paragraph("7. Missing or Unclear Information", self.styles['SectionHeading']))
        self._add_missing_info(story, data)
        
        # Build PDF
        doc.build(story)
        
        logger.info(f"PDF report created: {output_path}")
        return output_path
    
    def _add_issue_summary(self, story: list, data: Dict[str, Any]):
        """Add property issue summary to report"""
        
        # Create summary table
        summary_data = [['Issue', 'Location', 'Severity']]
        
        for issue in data.get('property_issues', []):
            summary_data.append([
                issue.get('issue', 'Not Available'),
                issue.get('location', 'Not Available'),
                issue.get('severity', 'Not Available').upper()
            ])
        
        if len(summary_data) == 1:  # Only header, no data
            story.append(Paragraph(
                "No property issues identified.",
                self.styles['CustomNormal']
            ))
        else:
            table = Table(summary_data, colWidths=[3*inch, 2*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
    
    def _add_area_observations(self, story: list, data: Dict[str, Any]):
        """Add area-wise observations with images"""
        
        for obs in data.get('area_observations', []):
            # Area heading
            story.append(Paragraph(
                f"Area: {obs.get('area', 'Not Available')}",
                self.styles['SubSection']
            ))
            
            # Observation details
            details = [
                f"<b>Observation:</b> {obs.get('observation', 'Not Available')}",
                f"<b>Source:</b> {obs.get('source', 'Not Available').title()}"
            ]
            
            if obs.get('thermal_findings'):
                details.append(f"<b>Thermal Findings:</b> {obs['thermal_findings']}")
            
            for detail in details:
                story.append(Paragraph(detail, self.styles['CustomNormal']))
            
            # Add images for this area
            images = data.get('images', {}).get(obs.get('area'), [])
            if images:
                for img in images:
                    if img.get('path') and Path(img['path']).exists():
                        try:
                            # Add image
                            img_obj = Image(img['path'], width=3*inch, height=2*inch)
                            story.append(img_obj)
                            
                            # Add caption
                            story.append(Paragraph(
                                f"<i>{img.get('caption', 'Area Image')}</i>",
                                self.styles['CustomNormal']
                            ))
                        except Exception as e:
                            logger.error(f"Error adding image: {str(e)}")
                            story.append(Paragraph(
                                "Image Not Available",
                                self.styles['CustomNormal']
                            ))
                    else:
                        story.append(Paragraph(
                            "Image Not Available",
                            self.styles['CustomNormal']
                        ))
            else:
                story.append(Paragraph(
                    "Image Not Available",
                    self.styles['CustomNormal']
                ))
            
            story.append(Spacer(1, 15))
    
    def _add_root_cause(self, story: list, data: Dict[str, Any]):
        """Add probable root causes"""
        
        root_causes = []
        for obs in data.get('area_observations', []):
            if obs.get('root_cause') and obs['root_cause'] != 'Not Available':
                root_causes.append({
                    'area': obs.get('area'),
                    'cause': obs.get('root_cause')
                })
        
        if root_causes:
            for cause in root_causes:
                story.append(Paragraph(
                    f"<b>{cause['area']}:</b> {cause['cause']}",
                    self.styles['CustomNormal']
                ))
        else:
            story.append(Paragraph(
                "Not Available",
                self.styles['CustomNormal']
            ))
    
    def _add_severity_assessment(self, story: list, data: Dict[str, Any]):
        """Add severity assessments with reasoning"""
        
        severity_data = [['Area', 'Severity', 'Reasoning']]
        
        for obs in data.get('area_observations', []):
            severity_data.append([
                obs.get('area', 'Not Available'),
                obs.get('severity', 'Not Available').upper(),
                self._get_severity_reasoning(obs)
            ])
        
        if len(severity_data) > 1:
            table = Table(severity_data, colWidths=[2*inch, 1*inch, 4*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
            ]))
            story.append(table)
        else:
            story.append(Paragraph(
                "Not Available",
                self.styles['CustomNormal']
            ))
    
    def _get_severity_reasoning(self, observation: Dict) -> str:
        """Generate reasoning for severity assessment"""
        
        severity = observation.get('severity', '').lower()
        thermal = observation.get('thermal_findings', '')
        
        if severity == 'critical':
            if thermal:
                return f"Critical due to thermal anomaly: {thermal[:100]}..."
            return "Immediate attention required based on inspection findings"
        elif severity == 'high':
            return "Significant issue requiring prompt attention"
        elif severity == 'medium':
            return "Moderate concern that should be addressed"
        elif severity == 'low':
            return "Minor issue, monitor during routine maintenance"
        else:
            return "Severity not clearly defined in source documents"
    
    def _add_recommendations(self, story: list, data: Dict[str, Any]):
        """Add recommended actions"""
        
        recommendations = []
        for obs in data.get('area_observations', []):
            if obs.get('recommendations'):
                recommendations.append({
                    'area': obs.get('area'),
                    'rec': obs.get('recommendations')
                })
        
        if recommendations:
            for rec in recommendations:
                story.append(Paragraph(
                    f"<b>{rec['area']}:</b> {rec['rec']}",
                    self.styles['CustomNormal']
                ))
        else:
            # Generate recommendations based on severity
            for obs in data.get('area_observations', []):
                severity = obs.get('severity', '').lower()
                area = obs.get('area', 'the area')
                
                if severity == 'critical':
                    rec = f"Immediate professional inspection required for {area}"
                elif severity == 'high':
                    rec = f"Schedule professional assessment for {area} within 1 week"
                elif severity == 'medium':
                    rec = f"Plan maintenance for {area} within 1 month"
                elif severity == 'low':
                    rec = f"Monitor {area} during routine inspections"
                else:
                    rec = f"Review {area} during next scheduled maintenance"
                
                story.append(Paragraph(
                    f"<b>{area}:</b> {rec}",
                    self.styles['CustomNormal']
                ))
    
    def _add_additional_notes(self, story: list, data: Dict[str, Any]):
        """Add additional notes"""
        
        notes = []
        
        # Add notes about conflicts
        for conflict in data.get('metadata', {}).get('conflicts', []):
            notes.append(
                f"• Conflict in {conflict['area']}: "
                f"Inspection reported {conflict['inspection_value']}, "
                f"Thermal reported {conflict['thermal_value']}. "
                f"Resolution: {conflict.get('resolution', 'Using higher severity')}"
            )
        
        if notes:
            for note in notes:
                story.append(Paragraph(note, self.styles['CustomNormal']))
        else:
            story.append(Paragraph(
                "No additional notes at this time.",
                self.styles['CustomNormal']
            ))
    
    def _add_missing_info(self, story: list, data: Dict[str, Any]):
        """Add missing or unclear information"""
        
        missing = []
        
        # Check for missing info from metadata
        for missing_info in data.get('metadata', {}).get('missing_info', []):
            missing.append(
                f"• {missing_info['area']}: {missing_info['field']} - {missing_info.get('note', 'Not Available')}"
            )
        
        # Check for missing images
        for area, images in data.get('images', {}).items():
            if not images or not images[0].get('path'):
                missing.append(f"• {area}: Expected images not available")
        
        if missing:
            for item in missing:
                story.append(Paragraph(item, self.styles['CustomNormal']))
        else:
            story.append(Paragraph(
                "All expected information is available.",
                self.styles['CustomNormal']
            ))
    
    def _create_html_report(self, data: Dict[str, Any], output_path: str) -> str:
        """Create HTML report"""
        
        # Generate HTML content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Detailed Diagnostic Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #1e3c72; text-align: center; }}
                h2 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 5px; }}
                .section {{ margin: 20px 0; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th {{ background-color: #34495e; color: white; padding: 10px; }}
                td {{ padding: 8px; border: 1px solid #ddd; }}
                tr:nth-child(even) {{ background-color: #f2f2f2; }}
                .critical {{ color: #c0392b; font-weight: bold; }}
                .high {{ color: #e67e22; font-weight: bold; }}
                .medium {{ color: #f1c40f; }}
                .low {{ color: #27ae60; }}
                img {{ max-width: 300px; margin: 10px; }}
                .image-caption {{ font-style: italic; color: #7f8c8d; }}
            </style>
        </head>
        <body>
            <h1>Detailed Diagnostic Report (DDR)</h1>
            <p>Generated: {datetime.now().strftime('%B %d, %Y %I:%M %p')}</p>
            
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
        </body>
        </html>
        """
        
        # Write HTML file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # Also create PDF from HTML if needed
        if output_path.endswith('.pdf'):
            HTML(output_path).write_pdf(output_path.replace('.html', '.pdf'))
        
        return output_path
    
    def _html_issue_summary(self, data: Dict) -> str:
        """Generate HTML for issue summary"""
        if not data.get('property_issues'):
            return "<p>No property issues identified.</p>"
        
        html = "<table><tr><th>Issue</th><th>Location</th><th>Severity</th></tr>"
        for issue in data['property_issues']:
            severity_class = issue.get('severity', '').lower()
            html += f"<tr><td>{issue.get('issue', 'N/A')}</td><td>{issue.get('location', 'N/A')}</td>"
            html += f"<td class='{severity_class}'>{issue.get('severity', 'N/A')}</td></tr>"
        html += "</table>"
        return html
    
    def _html_area_observations(self, data: Dict) -> str:
        """Generate HTML for area observations"""
        html = ""
        for obs in data.get('area_observations', []):
            html += f"<h3>Area: {obs.get('area', 'N/A')}</h3>"
            html += f"<p><b>Observation:</b> {obs.get('observation', 'N/A')}</p>"
            html += f"<p><b>Source:</b> {obs.get('source', 'N/A')}</p>"
            
            if obs.get('thermal_findings'):
                html += f"<p><b>Thermal Findings:</b> {obs['thermal_findings']}</p>"
            
            # Add images
            images = data.get('images', {}).get(obs.get('area'), [])
            if images:
                for img in images:
                    if img.get('path') and Path(img['path']).exists():
                        html += f"<img src='{img['path']}' alt='{img.get('caption', 'Image')}'>"
                        html += f"<p class='image-caption'>{img.get('caption', '')}</p>"
                    else:
                        html += "<p>Image Not Available</p>"
            else:
                html += "<p>Image Not Available</p>"
            
            html += "<hr>"
        
        return html
    
    def _html_root_cause(self, data: Dict) -> str:
        """Generate HTML for root causes"""
        causes = []
        for obs in data.get('area_observations', []):
            if obs.get('root_cause') and obs['root_cause'] != 'Not Available':
                causes.append(f"<p><b>{obs['area']}:</b> {obs['root_cause']}</p>")
        
        return "".join(causes) if causes else "<p>Not Available</p>"
    
    def _html_severity(self, data: Dict) -> str:
        """Generate HTML for severity assessments"""
        html = "<table><tr><th>Area</th><th>Severity</th><th>Reasoning</th></tr>"
        for obs in data.get('area_observations', []):
            severity_class = obs.get('severity', '').lower()
            html += f"<tr><td>{obs.get('area', 'N/A')}</td>"
            html += f"<td class='{severity_class}'>{obs.get('severity', 'N/A')}</td>"
            html += f"<td>{self._get_severity_reasoning(obs)}</td></tr>"
        html += "</table>"
        return html
    
    def _html_recommendations(self, data: Dict) -> str:
        """Generate HTML for recommendations"""
        recommendations = []
        for obs in data.get('area_observations', []):
            area = obs.get('area', 'Area')
            severity = obs.get('severity', '').lower()
            
            if obs.get('recommendations'):
                recommendations.append(f"<p><b>{area}:</b> {obs['recommendations']}</p>")
            else:
                # Generate based on severity
                if severity == 'critical':
                    rec = f"Immediate professional inspection required for {area}"
                elif severity == 'high':
                    rec = f"Schedule professional assessment for {area} within 1 week"
                elif severity == 'medium':
                    rec = f"Plan maintenance for {area} within 1 month"
                elif severity == 'low':
                    rec = f"Monitor {area} during routine inspections"
                else:
                    rec = f"Review {area} during next scheduled maintenance"
                
                recommendations.append(f"<p><b>{area}:</b> {rec}</p>")
        
        return "".join(recommendations) if recommendations else "<p>No specific recommendations available.</p>"
    
    def _html_notes(self, data: Dict) -> str:
        """Generate HTML for additional notes"""
        notes = []
        
        for conflict in data.get('metadata', {}).get('conflicts', []):
            notes.append(
                f"<li>Conflict in {conflict['area']}: "
                f"Inspection reported {conflict['inspection_value']}, "
                f"Thermal reported {conflict['thermal_value']}. "
                f"Resolution: {conflict.get('resolution', 'Using higher severity')}</li>"
            )
        
        if notes:
            return "<ul>" + "".join(notes) + "</ul>"
        return "<p>No additional notes.</p>"
    
    def _html_missing(self, data: Dict) -> str:
        """Generate HTML for missing information"""
        missing = []
        
        for missing_info in data.get('metadata', {}).get('missing_info', []):
            missing.append(
                f"<li>{missing_info['area']}: {missing_info['field']} - {missing_info.get('note', 'Not Available')}</li>"
            )
        
        for area, images in data.get('images', {}).items():
            if not images or not images[0].get('path'):
                missing.append(f"<li>{area}: Expected images not available</li>")
        
        if missing:
            return "<ul>" + "".join(missing) + "</ul>"
        return "<p>All expected information is available.</p>"
    
    def _create_docx_report(self, data: Dict[str, Any], output_path: str) -> str:
        """Create DOCX report"""
        # For DOCX, you'd use python-docx library
        # This is a placeholder - implement similar to PDF/HTML
        logger.info(f"DOCX report generation requested: {output_path}")
        return output_path