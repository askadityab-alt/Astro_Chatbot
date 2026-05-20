# varga_engine.py
import os
import json
import re
from pathlib import Path

class VargaEngine:
    def __init__(self):
        self.charts = {}
        self.chart_data = None
        self.current_chart = None
        self.current_chart_name = None
        self.current_d_number = None
        self.matched_rules = []
        self.formatted_planets = []
        self.rules_loaded = 0
        self.planets_count = 0
        self.initialized = False
        self.initialization_error = None
        
    def ensure_initialized(self):
        """Ensure the engine is initialized before use"""
        if self.initialized:
            return True
        
        if self.initialization_error:
            return False
        
        try:
            return self.init_engine()
        except Exception as e:
            self.initialization_error = str(e)
            return False
    
    def init_engine(self):
        """Initialize the Varga engine"""
        try:
            # Load the main chart data from input/Chart.json
            chart_path = Path("input/Chart.json")
            
            if not chart_path.exists():
                self.initialization_error = f"Chart.json not found at {chart_path}"
                return False
            
            with open(chart_path, 'r', encoding='utf-8') as f:
                self.chart_data = json.load(f)
            
            # Extract all varga charts from shodashavarga_charts
            if 'astrological_data' in self.chart_data and 'shodashavarga_charts' in self.chart_data['astrological_data']:
                varga_charts = self.chart_data['astrological_data']['shodashavarga_charts']
                
                for d_key, chart in varga_charts.items():
                    if d_key.startswith('D'):
                        # Extract D number (handle both D1 and D10 format)
                        if len(d_key) > 2 and d_key[2].isdigit():  # Handle D10, D11, etc.
                            d_num = int(d_key[1:])
                        else:
                            d_num = int(d_key[1])
                        
                        self.charts[d_num] = {
                            'chart_data': chart,
                            'name': chart.get('chart_name', f'D-{d_num}'),
                            'planets_count': len(chart.get('planetary_data', [])),
                            'd_number': d_num
                        }
            
            self.initialized = True
            print(f"Varga Engine initialized: {len(self.charts)} charts loaded")
            return True
            
        except Exception as e:
            self.initialization_error = f"Error initializing Varga engine: {e}"
            return False
    
    def get_chart_by_domain(self, domain_string):
        """
        Extract D number from domain string and retrieve corresponding chart
        
        Args:
            domain_string: String like "D-2 (Hora)" or "D-10 (Dasamsha)"
        
        Returns:
            tuple: (success, message, chart_data)
        """
        if not domain_string:
            return False, "No domain specified", None
        
        # Extract D number using regex
        match = re.search(r'D-(\d+)', domain_string)
        if not match:
            # Try alternative format
            match = re.search(r'D(\d+)', domain_string)
        
        if match:
            d_num = int(match.group(1))
            
            if d_num in self.charts:
                self.current_chart = self.charts[d_num]['chart_data']
                self.current_chart_name = self.charts[d_num]['name']
                self.current_d_number = d_num
                
                # Reset previous analysis
                self.matched_rules = []
                self.formatted_planets = []
                
                return True, f"Loaded {self.current_chart_name}", self.current_chart
            else:
                return False, f"Chart D-{d_num} not found in available charts", None
        else:
            return False, f"Could not extract D number from domain: {domain_string}", None
    
    def format_chart_data(self):
        """Convert chart data to format: planet direct/retrograde in sign in house"""
        if not self.current_chart:
            return False, "No chart loaded"
        
        formatted_planets = []
        planetary_data = self.current_chart.get('planetary_data', [])
        
        for planet_data in planetary_data:
            planet = planet_data.get('planet', 'Unknown')
            
            # Skip Lagna if not needed for rules
            if planet == 'Lagna':
                continue
            
            # Get motion
            motion = "Retrograde" if planet_data.get('is_retrograde', False) else "Direct"
            
            # Get sign
            sign = planet_data.get('sign', 'Unknown')
            
            # Get house (convert to ordinal)
            house = planet_data.get('house', 0)
            if house == 1:
                house_str = "1st"
            elif house == 2:
                house_str = "2nd"
            elif house == 3:
                house_str = "3rd"
            else:
                house_str = f"{house}th"
            
            # Format: "Sun Direct in Aries in 1st House"
            formatted = f"{planet} {motion} in {sign} in {house_str} House"
            formatted_planets.append(formatted)
        
        self.formatted_planets = formatted_planets
        self.planets_count = len(formatted_planets)
        
        return True, formatted_planets
    
    def load_rules_for_chart(self):
        """Load rules for the current D chart from dataset/Varga_Charts/"""
        if not self.current_d_number:
            return False, "No chart selected"
        
        # Map D number to rule file
        rule_files = {
            2: "D2_Hora.json",
            3: "D3_Drekkana.json",
            4: "D4_Chaturthamsa.json",
            5: "D5_Panchamsha.json",
            6: "D6_Shashtamsha.json",
            7: "D7_Saptamsha.json",
            8: "D8_Ashtamsha.json",
            9: "D9_Navamsha.json",
            10: "D10_Dasamsha.json",
            11: "D11_Ekadashamsha.json",
            12: "D12_Dwadasamsha.json",
            13: "D13_Trishamsamsha.json",
            14: "D14_Chaturdashamsha.json",
            15: "D15_Panchadashamsha.json",
            16: "D16_Shodashamsha.json",
            20: "D20_Vimshamsha.json",
            24: "D24_Siddhamsa.json",
            27: "D27_Bhamsa.json",
            30: "D30_Trimsamsha.json",
            40: "D40_Khavedamsha.json",
            45: "D45_Akshavedamsha.json",
            60: "D60_Shashtiamsha.json"
        }
        
        if self.current_d_number not in rule_files:
            return False, f"No rule file found for D-{self.current_d_number}"
        
        rule_file = rule_files[self.current_d_number]
        rule_path = Path(f"dataset/Varga_Charts/{rule_file}")
        
        if not rule_path.exists():
            return False, f"Rule file not found: {rule_path}"
        
        try:
            with open(rule_path, 'r', encoding='utf-8') as f:
                self.rules_data = json.load(f)
            
            self.rules_loaded = len(self.rules_data)
            return True, f"Loaded {self.rules_loaded} rules for D-{self.current_d_number}"
            
        except Exception as e:
            return False, f"Error loading rules: {e}"
    
    def match_rules(self):
        """Match formatted planets to rules"""
        if not hasattr(self, 'rules_data') or not self.rules_data:
            return False, "No rules loaded"
        
        if not self.formatted_planets:
            return False, "No formatted planets available"
        
        matched_rules = []
        
        for rule in self.rules_data:
            rule_text = rule.get('rule', '')
            
            # Extract the main part before parentheses
            if '(' in rule_text:
                # Remove the part in parentheses and trim
                main_rule = rule_text.split('(')[0].strip()
            else:
                main_rule = rule_text
            
            # Check if any formatted planet matches this rule
            for planet_str in self.formatted_planets:
                # Normalize both strings for comparison
                # Remove any extra spaces and make case-insensitive
                normalized_rule = main_rule.lower().strip()
                normalized_planet = planet_str.lower().strip()
                
                # For ordinal matching (1st vs 1th, 2nd vs 2th, etc.)
                # Replace ordinals with numbers for comparison
                normalized_rule = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', normalized_rule)
                normalized_planet = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', normalized_planet)
                
                if normalized_rule == normalized_planet:
                    # Add rule with effect
                    matched_rules.append({
                        'rule_id': rule.get('id', 0),
                        'rule': rule_text,
                        'effect': rule.get('effect', ''),
                        'matched_planet': planet_str
                    })
                    break  # Break inner loop once matched
        
        self.matched_rules = matched_rules
        return True, matched_rules
    
    def get_analysis(self, domain_string):
        """
        Main function to analyze varga chart for a given domain
        
        Args:
            domain_string: String like "D-2 (Hora)"
        
        Returns:
            dict: Analysis results
        """
        # Ensure engine is initialized
        if not self.ensure_initialized():
            return {'error': self.initialization_error or "Varga engine not initialized", 'chart_loaded': False}
        
        try:
            # Step 1: Get chart for domain
            success, message, chart = self.get_chart_by_domain(domain_string)
            if not success:
                return {'error': message, 'chart_loaded': False}
            
            # Step 2: Format chart data
            success, formatted = self.format_chart_data()
            if not success:
                return {'error': formatted, 'chart_loaded': False}
            
            # Step 3: Load rules
            success, message = self.load_rules_for_chart()
            if not success:
                return {'error': message, 'chart_loaded': False}
            
            # Step 4: Match rules
            success, matched = self.match_rules()
            if not success:
                return {'error': matched, 'chart_loaded': False}
            
            # Return analysis
            return {
                'chart_loaded': True,
                'd_number': self.current_d_number,
                'chart_name': self.current_chart_name,
                'planets_count': self.planets_count,
                'rules_count': self.rules_loaded,
                'matched_rules_count': len(self.matched_rules),
                'matched_rules': self.matched_rules,
                'formatted_planets': self.formatted_planets,
                'message': f"Analysis complete: {len(self.matched_rules)} rules matched for {self.current_chart_name}"
            }
            
        except Exception as e:
            return {'error': str(e), 'chart_loaded': False}
    
    def get_formatted_chart(self):
        """Get formatted chart data for display"""
        return self.formatted_planets
    
    def get_all_varga_status(self):
        """Get status of all varga charts"""
        # Ensure engine is initialized
        if not self.ensure_initialized():
            return {'error': self.initialization_error or "Varga engine not initialized"}
        
        charts_info = []
        for d_num, info in self.charts.items():
            charts_info.append({
                'd_number': d_num,
                'name': info['name'],
                'planets': info['planets_count']
            })
        
        return {
            'total_charts': len(self.charts),
            'charts': charts_info,
            'current_chart': self.current_d_number
        }

# Initialize global engine instance
varga_engine = VargaEngine()

# Public functions
def init_varga_engine():
    """Initialize the varga engine"""
    return varga_engine.ensure_initialized(), "Varga engine initialized"

def get_varga_analysis(domain_string):
    """Get varga analysis for a domain"""
    return varga_engine.get_analysis(domain_string)

def get_varga_formatted():
    """Get formatted varga chart data"""
    return varga_engine.get_formatted_chart()

def get_all_varga_status():
    """Get status of all varga charts"""
    return varga_engine.get_all_varga_status()