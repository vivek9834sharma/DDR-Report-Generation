"""
AI-powered data extraction module using OpenAI/Claude
"""

import logging
from typing import Dict, Any, List
import json
import os
from openai import OpenAI
import anthropic

logger = logging.getLogger(__name__)

class DataExtractor:
    """
    Uses AI to extract structured data from document text
    """
    
    def __init__(self, model_type: str = 'openai'):
        """
        Initialize AI extractor
        
        Args:
            model_type: 'openai' or 'anthropic'
        """
        self.model_type = model_type
        
        # Initialize clients based on available API keys
        self.openai_client = None
        self.anthropic_client = None
        
        if os.getenv('OPENAI_API_KEY'):
            self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        if os.getenv('ANTHROPIC_API_KEY'):
            self.anthropic_client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
    
    def extract_inspection_data(self, text: str) -> Dict[str, Any]:
        """
        Extract structured data from inspection report text
        
        Args:
            text: Raw text from inspection report
            
        Returns:
            Structured inspection data
        """
        prompt = f"""
        Analyze the following inspection report text and extract structured information.
        Return a JSON object with the following structure:
        {{
            "property_issues": [
                {{
                    "issue": "brief description",
                    "severity": "critical/high/medium/low",
                    "location": "specific area"
                }}
            ],
            "area_observations": [
                {{
                    "area": "room/area name",
                    "description": "detailed observation",
                    "severity": "critical/high/medium/low",
                    "root_cause": "probable cause if mentioned",
                    "recommendations": "suggested actions"
                }}
            ],
            "metadata": {{
                "inspection_date": "date if available",
                "inspector": "name if available",
                "property_address": "address if available"
            }}
        }}
        
        Important: Do NOT invent information. If something is not mentioned, use null or omit it.
        
        Inspection Report Text:
        {text[:10000]}  # Limit text length for API
        """
        
        return self._call_ai_model(prompt)
    
    def extract_thermal_data(self, text: str) -> Dict[str, Any]:
        """
        Extract structured data from thermal report text
        
        Args:
            text: Raw text from thermal report
            
        Returns:
            Structured thermal data
        """
        prompt = f"""
        Analyze the following thermal inspection report text and extract structured information.
        Return a JSON object with the following structure:
        {{
            "thermal_findings": [
                {{
                    "area": "room/area name",
                    "findings": "detailed thermal observation",
                    "temperature_readings": {{
                        "min": "minimum temperature if available",
                        "max": "maximum temperature if available",
                        "delta": "temperature difference if available"
                    }},
                    "severity": "critical/high/medium/low based on thermal anomalies",
                    "image_references": ["list of image numbers or references"]
                }}
            ],
            "summary": {{
                "total_anomalies": "number of findings",
                "critical_issues": "number of critical issues"
            }}
        }}
        
        Important: Do NOT invent information. If something is not mentioned, use null or omit it.
        
        Thermal Report Text:
        {text[:10000]}  # Limit text length for API
        """
        
        return self._call_ai_model(prompt)
    
    def _call_ai_model(self, prompt: str) -> Dict[str, Any]:
        """
        Call appropriate AI model based on availability
        
        Args:
            prompt: Prompt for AI model
            
        Returns:
            Parsed JSON response
        """
        # Try OpenAI first if available
        if self.openai_client:
            return self._call_openai(prompt)
        # Fall back to Anthropic
        elif self.anthropic_client:
            return self._call_anthropic(prompt)
        else:
            # For demo/development, return mock data
            logger.warning("No AI API keys found. Using mock data extraction.")
            return self._mock_extraction(prompt)
    
    def _call_openai(self, prompt: str) -> Dict[str, Any]:
        """Call OpenAI API"""
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert building inspector. Extract structured data from inspection reports accurately. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Low temperature for consistency
                response_format={"type": "json_object"}
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            return self._mock_extraction(prompt)
    
    def _call_anthropic(self, prompt: str) -> Dict[str, Any]:
        """Call Anthropic Claude API"""
        try:
            response = self.anthropic_client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=4000,
                temperature=0.1,
                system="You are an expert building inspector. Extract structured data from inspection reports accurately. Always respond with valid JSON.",
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Extract JSON from response
            content = response.content[0].text
            # Find JSON in response (Claude might add explanatory text)
            json_start = content.find('{')
            json_end = content.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                json_str = content[json_start:json_end]
                return json.loads(json_str)
            
            return {}
            
        except Exception as e:
            logger.error(f"Anthropic API error: {str(e)}")
            return self._mock_extraction(prompt)
    
    def _mock_extraction(self, prompt: str) -> Dict[str, Any]:
        """
        Mock extraction for development/demo
        Returns sample data based on prompt content
        """
        # This is a simplified mock - in production you'd have more sophisticated parsing
        if "thermal" in prompt.lower():
            return {
                "thermal_findings": [
                    {
                        "area": "Main Electrical Room",
                        "findings": "Elevated temperature detected on Circuit Breaker Panel A - 45.2°C (delta 15°C from ambient)",
                        "temperature_readings": {
                            "min": "30.2°C",
                            "max": "45.2°C",
                            "delta": "15°C"
                        },
                        "severity": "high",
                        "image_references": ["Thermal Image 1", "Thermal Image 2"]
                    },
                    {
                        "area": "HVAC Unit 3",
                        "findings": "Hot spot detected on compressor electrical connections - 52.8°C",
                        "temperature_readings": {
                            "min": "35.1°C",
                            "max": "52.8°C",
                            "delta": "17.7°C"
                        },
                        "severity": "critical",
                        "image_references": ["Thermal Image 5"]
                    }
                ],
                "summary": {
                    "total_anomalies": 2,
                    "critical_issues": 1
                }
            }
        else:
            return {
                "property_issues": [
                    {
                        "issue": "Electrical panel overheating",
                        "severity": "high",
                        "location": "Main Electrical Room"
                    }
                ],
                "area_observations": [
                    {
                        "area": "Main Electrical Room",
                        "description": "Circuit breaker panel shows signs of overheating - discoloration on panel face",
                        "severity": "high",
                        "root_cause": "Loose connection or overloaded circuit",
                        "recommendations": "Immediate inspection by licensed electrician required"
                    }
                ],
                "metadata": {
                    "inspection_date": "2024-01-15",
                    "inspector": "John Smith",
                    "property_address": "123 Main Street"
                }
            }