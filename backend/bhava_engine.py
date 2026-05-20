"""
Bhava Chart Analysis Engine
Processes bhava kundali data from Chart.json and matches with rules
"""
import json
import os
import re
from pathlib import Path
import sys

class BhavaEngine:
    def __init__(self):
        self.chart_data = None
        self.bhava_rules = []
        self.planet_retrograde_status = {}
        self.chart_loaded = False
        self.rules_loaded = False
        self.placements = []
        self.matched_rules = []
        self.initialized = False
        self.initialization_error = None
        
    def find_bhava_kundali_in_dict(self, data, path=""):
        """Recursively search for bhava_kundali in nested dictionaries/lists"""
        found_data = None
        
        # If data is a dictionary, check keys
        if isinstance(data, dict):
            # Check if this dictionary has bhava_kundali
            if "bhava_kundali" in data:
                return data["bhava_kundali"]
            
            # Check for keys containing "bhava" or "kundali" (case-insensitive)
            for key, value in data.items():
                key_lower = str(key).lower()
                if "bhava" in key_lower or "kundali" in key_lower or "kundli" in key_lower:
                    if isinstance(value, list) and len(value) > 0:
                        # Check if the list items look like bhava data
                        sample_item = value[0]
                        if isinstance(sample_item, dict) and "bhava_number" in sample_item:
                            return value
            
            # Recursively search in nested dictionaries
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    result = self.find_bhava_kundali_in_dict(value, f"{path}.{key}")
                    if result is not None:
                        return result
        
        # If data is a list, search each item
        elif isinstance(data, list):
            for i, item in enumerate(data):
                if isinstance(item, (dict, list)):
                    result = self.find_bhava_kundali_in_dict(item, f"{path}[{i}]")
                    if result is not None:
                        return result
        
        return found_data
    
    def find_planets_in_dict(self, data):
        """Recursively search for planets array in nested dictionaries/lists"""
        if isinstance(data, dict):
            # Check if this dictionary has planets
            if "planets" in data:
                return data["planets"]
            
            # Check for keys containing "planet" (case-insensitive)
            for key, value in data.items():
                key_lower = str(key).lower()
                if "planet" in key_lower and isinstance(value, list):
                    # Check if it looks like planets data
                    if len(value) > 0 and isinstance(value[0], dict) and "name" in value[0]:
                        return value
            
            # Recursively search
            for value in data.values():
                if isinstance(value, (dict, list)):
                    result = self.find_planets_in_dict(value)
                    if result is not None:
                        return result
        
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    result = self.find_planets_in_dict(item)
                    if result is not None:
                        return result
        
        return None
    
    def load_chart(self, chart_file="input/Chart.json"):
        """Load bhava chart data from Chart.json by searching for bhava_kundali"""
        try:
            if not os.path.exists(chart_file):
                print(f"Chart file not found: {chart_file}")
                return False, f"Chart file not found: {chart_file}"
            
            with open(chart_file, 'r', encoding='utf-8') as f:
                chart_data = json.load(f)
            
            print(f"Loaded JSON data from {chart_file}")
            print(f"JSON type: {type(chart_data)}")
            
            # Search for bhava_kundali data recursively
            bhava_data = self.find_bhava_kundali_in_dict(chart_data)
            
            if bhava_data is None:
                # Try alternative approach - check if the whole file is the bhava_kundali array
                if isinstance(chart_data, list) and len(chart_data) > 0:
                    sample_item = chart_data[0]
                    if isinstance(sample_item, dict) and "bhava_number" in sample_item:
                        bhava_data = chart_data
                        print("Found bhava_kundali as root array")
            
            if bhava_data is None:
                # Last resort: print keys to debug
                if isinstance(chart_data, dict):
                    print(f"Top-level keys: {list(chart_data.keys())}")
                return False, "No bhava_kundali data found in chart. Please check Chart.json format."
            
            self.chart_data = bhava_data
            
            # Search for planets data
            planets_data = self.find_planets_in_dict(chart_data)
            if planets_data:
                for planet in planets_data:
                    if 'name' in planet and 'is_retro' in planet:
                        self.planet_retrograde_status[planet['name']] = planet['is_retro']
                print(f"Found retrograde status for {len(self.planet_retrograde_status)} planets")
            else:
                print("No planets data found, using default retrograde status")
            
            print(f"Loaded {len(self.chart_data)} bhavas from chart")
            for bhava in self.chart_data[:3]:  # Print first 3 for debugging
                print(f"  Bhava {bhava.get('bhava_number')}: {bhava.get('sign_name')}, Planets: {len(bhava.get('planets_in_bhava', []))}")
            
            self.chart_loaded = True
            return True, f"Bhava chart loaded successfully: {len(self.chart_data)} bhavas"
            
        except json.JSONDecodeError as e:
            return False, f"Error parsing JSON: {e}"
        except Exception as e:
            return False, f"Error loading chart: {e}"
    
    def load_rules(self, rules_file="dataset/D1_Bhava_Chart.json"):
        """Load bhava chart rules from dataset"""
        try:
            if not os.path.exists(rules_file):
                print(f"Bhava rules file not found: {rules_file}")
                return False, f"Bhava rules file not found: {rules_file}"
            
            with open(rules_file, 'r', encoding='utf-8') as f:
                self.bhava_rules = json.load(f)
            
            print(f"Loaded {len(self.bhava_rules)} bhava chart rules")
            self.rules_loaded = True
            return True, f"Loaded {len(self.bhava_rules)} bhava chart rules"
            
        except Exception as e:
            return False, f"Error loading bhava rules: {e}"
    
    def ensure_initialized(self):
        """Ensure the engine is initialized before use"""
        if self.initialized:
            return True
        
        if self.initialization_error:
            return False
        
        try:
            # Load chart
            success, message = self.load_chart()
            if not success:
                self.initialization_error = message
                return False
            
            # Load rules
            success, message = self.load_rules()
            if not success:
                self.initialization_error = message
                return False
            
            self.initialized = True
            return True
            
        except Exception as e:
            self.initialization_error = f"Error initializing bhava engine: {e}"
            return False
    
    def get_planet_retrograde_status(self, planet_name):
        """Get retrograde status for a planet"""
        # Default to direct if status not found
        status = self.planet_retrograde_status.get(planet_name, False)
        return status
    
    def format_bhava_placement(self, bhava_data):
        """Format bhava placement as 'lord direct/retrograde in nth bhava'"""
        formatted_placements = []
        
        # Process planets in bhava
        for planet_data in bhava_data.get('planets_in_bhava', []):
            planet_name = planet_data.get('name')
            if not planet_name:
                continue
            
            # Check if planet is retrograde
            is_retro = self.get_planet_retrograde_status(planet_name)
            direction = "Retrograde" if is_retro else "Direct"
            
            # Get bhava number (convert ordinal numbers)
            bhava_num = bhava_data.get('bhava_number', 0)
            
            # Create placement string matching rule format
            placement = f"{planet_name} {direction} in {bhava_num}th Bhava (Bhava Chalit)"
            formatted_placements.append(placement)
        
        # Also include the lord of the bhava if it's not already included
        lord = bhava_data.get('lord', '')
        if lord:
            is_retro = self.get_planet_retrograde_status(lord)
            direction = "Retrograde" if is_retro else "Direct"
            
            # Check if lord is already in the bhava
            lord_in_bhava = any(
                planet.get('name') == lord 
                for planet in bhava_data.get('planets_in_bhava', [])
            )
            
            if not lord_in_bhava:
                # Lord is in a different bhava, we need to find which one
                for other_bhava in self.chart_data:
                    planets = other_bhava.get('planets_in_bhava', [])
                    if any(planet.get('name') == lord for planet in planets):
                        bhava_num = other_bhava.get('bhava_number', 0)
                        placement = f"{lord} {direction} in {bhava_num}th Bhava (Bhava Chalit)"
                        if placement not in formatted_placements:
                            formatted_placements.append(placement)
                        break
        
        return formatted_placements
    
    def analyze_bhava_chart(self):
        """Analyze all bhavas and create placements"""
        if not self.chart_loaded:
            return False, "Chart not loaded"
        
        self.placements = []
        
        for bhava in self.chart_data:
            formatted_placements = self.format_bhava_placement(bhava)
            self.placements.extend(formatted_placements)
        
        print(f"Created {len(self.placements)} bhava placements")
        return True, f"Created {len(self.placements)} bhava placements"
    
    def match_rules(self, domain=None):
        """Match placements with rules in the dataset"""
        if not self.rules_loaded:
            return False, "Rules not loaded"
        
        self.matched_rules = []
        
        # Create a dictionary for faster rule lookup
        rule_dict = {}
        for rule in self.bhava_rules:
            rule_text = rule.get('rule', '')
            if rule_text:
                # Normalize the rule text for matching
                normalized_rule = rule_text.strip()
                rule_dict[normalized_rule] = rule
        
        for placement in self.placements:
            if placement in rule_dict:
                rule = rule_dict[placement].copy()  # Make a copy
                # Add bhava number for filtering
                match = re.search(r'in (\d+)th', placement)
                if match:
                    rule['bhava_number'] = int(match.group(1))
                self.matched_rules.append(rule)
        
        print(f"Matched {len(self.matched_rules)} bhava rules")
        return True, f"Matched {len(self.matched_rules)} bhava rules"
    
    def get_domain_relevant_rules(self, domain):
        """Filter rules relevant to a specific domain based on bhava number"""
        if not domain or not self.matched_rules:
            return self.matched_rules
        
        # Map domains to relevant bhavas
        domain_to_bhavas = {
            # Wealth - 2nd, 11th houses
            'D-2': [2, 11],
            'D-2 (Hora)': [2, 11],
            
            # Career - 10th house
            'D-10': [10],
            'D-10 (Dasamsha)': [10],
            
            # Health - 6th, 8th houses
            'D-6': [6, 8],
            'D-6 (Shashtamsha)': [6, 8],
            
            # Marriage - 7th house
            'D-9': [7],
            'D-9 (Navamsha)': [7],
            
            # Property - 4th house
            'D-4': [4],
            'D-4 (Chaturthamsa)': [4],
            
            # Education - 5th, 9th houses
            'D-24': [5, 9],
            'D-24 (Chaturvimshamsha)': [5, 9],
            
            # Travel - 3rd, 9th, 12th houses
            'D-16': [3, 9, 12],
            'D-16 (Shodashamsha)': [3, 9, 12],
            
            # Children - 5th house
            'D-7': [5],
            'D-7 (Saptamsha)': [5],
            
            # Siblings - 3rd house
            'D-3': [3],
            'D-3 (Drekkana)': [3],
            
            # Parents - 4th, 9th houses
            'D-12': [4, 9],
            'D-12 (Dwadasamsha)': [4, 9],
            
            # Spirituality - 9th, 12th houses
            'D-20': [9, 12],
            'D-20 (Vimshamsha)': [9, 12],
            
            # Fame - 10th house
            'D-5': [10],
            'D-5 (Panchamsha)': [10],
            
            # Longevity - 8th house
            'D-8': [8],
            'D-8 (Ashtamsha)': [8],
        }
        
        relevant_bhavas = domain_to_bhavas.get(domain, [])
        
        if not relevant_bhavas:
            return self.matched_rules
        
        # Filter rules by relevant bhavas
        domain_relevant_rules = [
            rule for rule in self.matched_rules 
            if rule.get('bhava_number') in relevant_bhavas
        ]
        
        return domain_relevant_rules
    
    def get_analysis(self, domain=None):
        """Get complete bhava analysis including full rule effects"""
        # Ensure engine is initialized
        if not self.ensure_initialized():
            return {
                'chart_loaded': False,
                'rules_loaded': False,
                'error': self.initialization_error or 'Bhava engine not initialized'
            }
        
        if not self.chart_loaded:
            return {
                'chart_loaded': False,
                'rules_loaded': self.rules_loaded,
                'error': 'Bhava chart not loaded'
            }
        
        if not self.rules_loaded:
            return {
                'chart_loaded': self.chart_loaded,
                'rules_loaded': False,
                'error': 'Bhava rules not loaded'
            }
        
        try:
            # Analyze chart and match rules
            self.analyze_bhava_chart()
            self.match_rules(domain)
            
            # Get domain relevant rules
            domain_relevant_rules = self.get_domain_relevant_rules(domain)
            
            # Prepare matched rules with full details
            matched_rules_details = []
            for rule in self.matched_rules:
                matched_rules_details.append({
                    'id': rule.get('id'),
                    'rule': rule.get('rule'),
                    'effect': rule.get('effect'),
                    'bhava_number': rule.get('bhava_number'),
                    'domain_relevance': rule.get('bhava_number') in [rb for d, rbs in self.get_domain_bhava_map().items() for rb in rbs] if domain else False
                })
            
            # Prepare domain relevant rules with full details
            domain_relevant_details = []
            for rule in domain_relevant_rules:
                domain_relevant_details.append({
                    'id': rule.get('id'),
                    'rule': rule.get('rule'),
                    'effect': rule.get('effect'),
                    'bhava_number': rule.get('bhava_number')
                })
            
            return {
                'chart_loaded': self.chart_loaded,
                'rules_loaded': len(self.bhava_rules),
                'total_placements': len(self.placements),
                'matched_rules_count': len(self.matched_rules),
                'domain_relevant_count': len(domain_relevant_rules),
                'matched_rules': matched_rules_details,
                'domain_relevant_rules': domain_relevant_details,
                'placements': self.placements,
                'chart_summary': self.get_chart_summary()
            }
        except Exception as e:
            return {
                'chart_loaded': self.chart_loaded,
                'rules_loaded': self.rules_loaded,
                'error': f"Analysis error: {str(e)}"
            }
    
    def get_domain_bhava_map(self):
        """Get mapping of domains to relevant bhavas"""
        return {
            'D-2': [2, 11],
            'D-2 (Hora)': [2, 11],
            'D-10': [10],
            'D-10 (Dasamsha)': [10],
            'D-6': [6, 8],
            'D-6 (Shashtamsha)': [6, 8],
            'D-9': [7],
            'D-9 (Navamsha)': [7],
            'D-4': [4],
            'D-4 (Chaturthamsa)': [4],
            'D-24': [5, 9],
            'D-24 (Chaturvimshamsha)': [5, 9],
            'D-16': [3, 9, 12],
            'D-16 (Shodashamsha)': [3, 9, 12],
            'D-7': [5],
            'D-7 (Saptamsha)': [5],
            'D-3': [3],
            'D-3 (Drekkana)': [3],
            'D-12': [4, 9],
            'D-12 (Dwadasamsha)': [4, 9],
            'D-20': [9, 12],
            'D-20 (Vimshamsha)': [9, 12],
            'D-5': [10],
            'D-5 (Panchamsha)': [10],
            'D-8': [8],
            'D-8 (Ashtamsha)': [8],
        }
    
    def get_chart_summary(self):
        """Get summary of the bhava chart"""
        if not self.chart_data:
            return {}
        
        summary = {
            'total_bhavas': len(self.chart_data),
            'bhavas_with_planets': 0,
            'total_planets_in_bhavas': 0,
            'lagna_bhava': None,
            'empty_bhavas': 0,
            'retrograde_planets_count': len(self.planet_retrograde_status)
        }
        
        retrograde_planets = []
        for planet_name, is_retro in self.planet_retrograde_status.items():
            if is_retro:
                retrograde_planets.append(planet_name)
        
        summary['retrograde_planets'] = retrograde_planets
        
        for bhava in self.chart_data:
            if bhava.get('is_lagna_bhava', False):
                summary['lagna_bhava'] = bhava.get('bhava_number')
            
            planet_count = len(bhava.get('planets_in_bhava', []))
            summary['total_planets_in_bhavas'] += planet_count
            
            if planet_count > 0:
                summary['bhavas_with_planets'] += 1
            else:
                summary['empty_bhavas'] += 1
        
        return summary

# Create global instance
bhava_engine = BhavaEngine()

def init_bhava_engine():
    """Initialize the bhava engine"""
    return bhava_engine.ensure_initialized(), "Bhava engine initialized"

def get_bhava_analysis(domain=None):
    """Get bhava analysis for the current chart with full rule effects"""
    return bhava_engine.get_analysis(domain)