# ashtakvarga_engine.py
import json
import os
from pathlib import Path

class AshtakvargaEngine:
    def __init__(self):
        self.ashtakvarga_data = None
        self.planetary_strengths = {}
        self.initialized = False
        self.error_message = None
        self.summary_data = {}
    
    def init_ashtakvarga_engine(self):
        """Initialize the Ashtakvarga engine by loading data from Chart.json"""
        try:
            chart_file = Path("input/Chart.json")
            
            if not chart_file.exists():
                self.error_message = f"Chart.json not found at: {chart_file}"
                return False, self.error_message
            
            with open(chart_file, 'r', encoding='utf-8') as f:
                chart_data = json.load(f)
            
            # Convert the entire JSON to string for keyword search
            chart_json_str = json.dumps(chart_data)
            
            # Method 1: Direct access if structure is known
            if 'ashtakavarga' in chart_data:
                ashtakavarga_section = chart_data['ashtakavarga']
                if 'summary' in ashtakavarga_section:
                    self.summary_data = ashtakavarga_section['summary']
                    self._process_summary_data()
                    self.initialized = True
                    return True, f"Ashtakvarga engine initialized with {len(self.planetary_strengths)} planetary strengths"
            
            # Method 2: Search for ashtakavarga section using keyword search
            if '"ashtakavarga"' in chart_json_str:
                # Find the ashtakavarga section by searching in the JSON structure
                ashtakavarga_data = self._find_key_in_json(chart_data, 'ashtakavarga')
                if ashtakavarga_data:
                    if 'summary' in ashtakavarga_data:
                        self.summary_data = ashtakavarga_data['summary']
                        self._process_summary_data()
                        self.initialized = True
                        return True, f"Ashtakvarga engine initialized (keyword search) with {len(self.planetary_strengths)} planetary strengths"
            
            # Method 3: Search directly for summary with planetary_strengths
            summary_data = self._find_summary_with_planetary_strengths(chart_data)
            if summary_data:
                self.summary_data = summary_data
                self._process_summary_data()
                self.initialized = True
                return True, f"Ashtakvarga engine initialized (direct summary search) with {len(self.planetary_strengths)} planetary strengths"
            
            # Method 4: Search for planetary_strengths keyword anywhere
            if '"planetary_strengths"' in chart_json_str:
                # Extract the section containing planetary_strengths
                planetary_strengths_data = self._extract_planetary_strengths_from_string(chart_json_str)
                if planetary_strengths_data:
                    self.summary_data = planetary_strengths_data
                    self._process_summary_data()
                    self.initialized = True
                    return True, f"Ashtakvarga engine initialized (string extraction) with {len(self.planetary_strengths)} planetary strengths"
            
            self.error_message = "Could not find ashtakavarga summary with planetary_strengths in Chart.json"
            return False, self.error_message
        
        except json.JSONDecodeError as e:
            self.error_message = f"Error parsing Chart.json: {e}"
            return False, self.error_message
        except Exception as e:
            self.error_message = f"Error initializing Ashtakvarga engine: {e}"
            return False, self.error_message
    
    def _find_key_in_json(self, data, target_key):
        """Recursively search for a key in JSON data"""
        if isinstance(data, dict):
            # Check if target_key is in current dictionary
            if target_key in data:
                return data[target_key]
            
            # Search recursively in nested dictionaries
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    result = self._find_key_in_json(value, target_key)
                    if result:
                        return result
        
        elif isinstance(data, list):
            # Search recursively in lists
            for item in data:
                if isinstance(item, (dict, list)):
                    result = self._find_key_in_json(item, target_key)
                    if result:
                        return result
        
        return None
    
    def _find_summary_with_planetary_strengths(self, data):
        """Recursively search for summary containing planetary_strengths"""
        if isinstance(data, dict):
            # Check if this dict is a summary with planetary_strengths
            if 'planetary_strengths' in data:
                # Also check for other summary fields
                if any(key in data for key in ['average_score', 'max_score', 'min_score', 'max_sign', 'min_sign']):
                    return data
            
            # Search recursively
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    result = self._find_summary_with_planetary_strengths(value)
                    if result:
                        return result
        
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    result = self._find_summary_with_planetary_strengths(item)
                    if result:
                        return result
        
        return None
    
    def _extract_planetary_strengths_from_string(self, json_str):
        """Extract planetary_strengths data from JSON string using text parsing"""
        try:
            # Find the start of planetary_strengths
            start_idx = json_str.find('"planetary_strengths":')
            if start_idx == -1:
                return None
            
            # Find the start of the object
            start_idx = json_str.find('{', start_idx)
            if start_idx == -1:
                return None
            
            # Find the end of the object (matching braces)
            brace_count = 0
            end_idx = start_idx
            
            for i in range(start_idx, len(json_str)):
                char = json_str[i]
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end_idx = i
                        break
            
            if brace_count != 0:
                return None
            
            # Extract the planetary_strengths object
            planetary_str = json_str[start_idx:end_idx + 1]
            
            # Try to parse it as JSON
            try:
                planetary_data = json.loads(planetary_str)
                
                # Create a minimal summary structure
                summary = {
                    'planetary_strengths': planetary_data
                }
                
                # Try to find other summary fields nearby
                # Look for average_score, max_score, etc. before the planetary_strengths
                summary_start = max(0, start_idx - 500)
                context = json_str[summary_start:start_idx]
                
                # Extract potential summary fields using regex
                import re
                
                # Look for average_score
                avg_match = re.search(r'"average_score"\s*:\s*([\d\.]+)', context)
                if avg_match:
                    summary['average_score'] = float(avg_match.group(1))
                
                # Look for max_score
                max_match = re.search(r'"max_score"\s*:\s*([\d\.]+)', context)
                if max_match:
                    summary['max_score'] = float(max_match.group(1))
                
                # Look for min_score
                min_match = re.search(r'"min_score"\s*:\s*([\d\.]+)', context)
                if min_match:
                    summary['min_score'] = float(min_match.group(1))
                
                # Look for max_sign
                max_sign_match = re.search(r'"max_sign"\s*:\s*"([^"]+)"', context)
                if max_sign_match:
                    summary['max_sign'] = max_sign_match.group(1)
                
                # Look for min_sign
                min_sign_match = re.search(r'"min_sign"\s*:\s*"([^"]+)"', context)
                if min_sign_match:
                    summary['min_sign'] = min_sign_match.group(1)
                
                return summary
                
            except json.JSONDecodeError:
                return None
        
        except Exception as e:
            print(f"Error extracting planetary_strengths from string: {e}")
            return None
    
    def _process_summary_data(self):
        """Process the summary data to extract planetary strengths"""
        if not self.summary_data:
            return
        
        # Store the full summary data
        self.ashtakvarga_data = self.summary_data
        
        # Extract planetary strengths
        planetary_strengths = self.summary_data.get('planetary_strengths', {})
        
        # Convert to planet: strength format
        self.planetary_strengths = {}
        for planet, data in planetary_strengths.items():
            if isinstance(data, dict):
                strength = data.get('strength', 'Unknown')
                self.planetary_strengths[planet] = strength
    
    def get_ashtakvarga_analysis(self, domain=None):
        """Get Ashtakvarga analysis"""
        if not self.initialized:
            return {
                'error': 'Ashtakvarga engine not initialized',
                'ashtakvarga_loaded': False
            }
        
        try:
            result = {
                'ashtakvarga_loaded': True,
                'planetary_strengths': self.planetary_strengths,
                'planets_count': len(self.planetary_strengths),
                'summary': {},
                'detailed_planetary_data': {}
            }
            
            # Add summary data
            if self.summary_data:
                result['summary'] = {
                    'average_score': self.summary_data.get('average_score'),
                    'max_score': self.summary_data.get('max_score'),
                    'max_sign': self.summary_data.get('max_sign'),
                    'min_score': self.summary_data.get('min_score'),
                    'min_sign': self.summary_data.get('min_sign')
                }
            
            # Add detailed planetary data
            planetary_strengths = self.summary_data.get('planetary_strengths', {})
            if planetary_strengths:
                result['detailed_planetary_data'] = planetary_strengths
            
            # Add analysis insights based on domain
            if domain:
                result['domain_insights'] = self._get_domain_insights(domain)
            
            return result
        
        except Exception as e:
            return {
                'error': f"Error getting Ashtakvarga analysis: {e}",
                'ashtakvarga_loaded': False
            }
    
    def _get_domain_insights(self, domain):
        """Get domain-specific insights from Ashtakvarga data"""
        insights = []
        
        # Extract D-number from domain string if present
        d_match = None
        if domain:
            import re
            d_match = re.search(r'D-(\d+)', domain)
        
        # Add general insights based on planetary strengths
        strong_planets = [p for p, s in self.planetary_strengths.items() 
                         if s in ['Excellent', 'Very Strong', 'Strong']]
        
        if strong_planets:
            insights.append(f"Strong planetary support from {', '.join(strong_planets)}")
        
        # Domain-specific insights
        if d_match:
            d_num = int(d_match.group(1))
            
            # Map D-numbers to relevant planets
            planet_mapping = {
                2: ['Venus', 'Moon'],  # D-2: Wealth (Venus, Moon)
                3: ['Mars', 'Mercury'],  # D-3: Siblings (Mars, Mercury)
                4: ['Moon', 'Jupiter'],  # D-4: Property (Moon, Jupiter)
                6: ['Mars', 'Saturn'],  # D-6: Health (Mars, Saturn)
                7: ['Venus', 'Jupiter'],  # D-7: Children (Venus, Jupiter)
                9: ['Venus', 'Jupiter'],  # D-9: Marriage (Venus, Jupiter)
                10: ['Sun', 'Saturn'],  # D-10: Career (Sun, Saturn)
                16: ['Mercury', 'Moon'],  # D-16: Travel (Mercury, Moon)
                24: ['Jupiter', 'Mercury'],  # D-24: Education (Jupiter, Mercury)
            }
            
            relevant_planets = planet_mapping.get(d_num, [])
            relevant_strengths = []
            
            for planet in relevant_planets:
                if planet in self.planetary_strengths:
                    relevant_strengths.append(f"{planet} ({self.planetary_strengths[planet]})")
            
            if relevant_strengths:
                insights.append(f"For {domain}, relevant planets: {', '.join(relevant_strengths)}")
        
        return insights
    
    def get_ashtakvarga_formatted(self):
        """Get formatted Ashtakvarga data for display - ONLY PLANETARY STRENGTHS"""
        if not self.initialized:
            return "Ashtakvarga engine not initialized"
        
        try:
            lines = []
            lines.append("ASHTAKVARGA PLANETARY STRENGTHS:")
            lines.append("=" * 40)
            
            # Add only planetary strengths
            for planet, strength in sorted(self.planetary_strengths.items()):
                lines.append(f"{planet:12} : {strength}")
            
            return "\n".join(lines)
        
        except Exception as e:
            return f"Error formatting Ashtakvarga data: {e}"

# Create global instance
ashtakvarga_engine = AshtakvargaEngine()

# Module functions
def init_ashtakvarga_engine():
    """Initialize the Ashtakvarga engine"""
    return ashtakvarga_engine.init_ashtakvarga_engine()

def get_ashtakvarga_analysis(domain=None):
    """Get Ashtakvarga analysis"""
    return ashtakvarga_engine.get_ashtakvarga_analysis(domain)

def get_ashtakvarga_formatted():
    """Get formatted Ashtakvarga data - ONLY PLANETARY STRENGTHS"""
    return ashtakvarga_engine.get_ashtakvarga_formatted()