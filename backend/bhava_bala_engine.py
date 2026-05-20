# bhava_bala_engine.py
import json
import os
from pathlib import Path
from datetime import datetime

class BhavaBalaEngine:
    def __init__(self):
        self.bhava_bala_data = None
        self.bhavas = {}
        self.initialized = False
        self.initialization_error = None
        
    def find_bhava_bala_recursive(self, data, path=""):
        """Recursively search for bhava_bala in the JSON structure"""
        if isinstance(data, dict):
            # Check for bhava_bala_evaluations at any level
            for key, value in data.items():
                current_path = f"{path}.{key}" if path else key
                
                # Check for exact matches
                if key == 'bhava_bala_evaluations':
                    print(f"Found bhava_bala_evaluations at path: {current_path}")
                    return value
                
                # Check for results that might contain bhava_bala_evaluations
                if key == 'results' and isinstance(value, dict):
                    if 'bhava_bala_evaluations' in value:
                        print(f"Found results.bhava_bala_evaluations at path: {current_path}")
                        return value['bhava_bala_evaluations']
                
                # Check for bhava_bala that might contain results
                if key == 'bhava_bala' and isinstance(value, dict):
                    print(f"Found bhava_bala at path: {current_path}")
                    if 'bhava_bala_evaluations' in value:
                        print(f"  -> Found bhava_bala_evaluations inside")
                        return value['bhava_bala_evaluations']
                    elif 'results' in value and 'bhava_bala_evaluations' in value['results']:
                        print(f"  -> Found results.bhava_bala_evaluations inside")
                        return value['results']['bhava_bala_evaluations']
                
                # Recurse into nested dictionaries
                result = self.find_bhava_bala_recursive(value, current_path)
                if result:
                    return result
        
        elif isinstance(data, list):
            for i, item in enumerate(data):
                current_path = f"{path}[{i}]"
                result = self.find_bhava_bala_recursive(item, current_path)
                if result:
                    return result
        
        return None
    
    def search_for_bhava_data(self, data):
        """Search for any data related to bhava"""
        if isinstance(data, dict):
            for key, value in data.items():
                # Check for keys containing 'bhava'
                if 'bhava' in key.lower():
                    print(f"Found bhava-related key: {key}")
                    
                    # Check if this is the data structure we need
                    if isinstance(value, dict):
                        # Check if it contains numbered entries (1-12)
                        has_numbered_entries = any(str(i) in value for i in range(1, 13))
                        if has_numbered_entries:
                            print(f"Key '{key}' has numbered entries (1-12), using as bhava data")
                            return value
                        # Or check for results with numbered entries
                        elif 'results' in value and isinstance(value['results'], dict):
                            has_numbered_in_results = any(str(i) in value['results'] for i in range(1, 13))
                            if has_numbered_in_results:
                                print(f"Key '{key}.results' has numbered entries (1-12), using as bhava data")
                                return value['results']
                
                # Recurse
                result = self.search_for_bhava_data(value)
                if result:
                    return result
        
        elif isinstance(data, list):
            for item in data:
                result = self.search_for_bhava_data(item)
                if result:
                    return result
        
        return None
    
    def try_direct_paths(self, data):
        """Try common direct paths to find bhava data"""
        # Try the exact structure from the example
        paths_to_try = [
            ['bhava_bala', 'results', 'bhava_bala_evaluations'],
            ['bhava_bala', 'bhava_bala_evaluations'],
            ['results', 'bhava_bala_evaluations'],
            ['bhava_bala_evaluations'],
        ]
        
        for path in paths_to_try:
            current = data
            found = True
            for key in path:
                if isinstance(current, dict) and key in current:
                    current = current[key]
                else:
                    found = False
                    break
            
            if found:
                print(f"Found bhava data via path: {'.'.join(path)}")
                return current
        
        return None
    
    def ensure_initialized(self):
        """Ensure the engine is initialized before use"""
        if self.initialized:
            return True
        
        if self.initialization_error:
            return False
        
        try:
            print("Initializing Bhava Bala Engine...")
            
            # Load the chart data
            chart_file = Path("input/Chart.json")
            
            if not chart_file.exists():
                self.initialization_error = f"Chart.json not found at {chart_file}"
                print(f"Error: {self.initialization_error}")
                return False
            
            # Read and parse the JSON
            with open(chart_file, 'r', encoding='utf-8') as f:
                chart_data = json.load(f)
            
            print(f"Successfully loaded Chart.json, searching for bhava_bala data...")
            
            # Search for bhava_bala data recursively
            bhava_bala_data = self.find_bhava_bala_recursive(chart_data, "")
            
            if not bhava_bala_data:
                error_msg = "Bhava bala data not found in Chart.json"
                print(f"Error: {error_msg}")
                
                # Try alternative search approaches
                print("Trying alternative search methods...")
                
                # Method 1: Search for any key containing "bhava"
                bhava_bala_data = self.search_for_bhava_data(chart_data)
                
                if not bhava_bala_data:
                    # Method 2: Try to find the exact structure from the example
                    bhava_bala_data = self.try_direct_paths(chart_data)
                    
                    if not bhava_bala_data:
                        self.initialization_error = error_msg
                        return False
            
            self.bhava_bala_data = bhava_bala_data
            self.initialize_bhavas()
            
            self.initialized = True
            print(f"BhavaBalaEngine initialized with {len(self.bhavas)} bhavas")
            return True
            
        except json.JSONDecodeError as e:
            self.initialization_error = f"JSON parsing error: {e}"
            print(f"Error: {self.initialization_error}")
            return False
        except Exception as e:
            self.initialization_error = f"Initialization error: {e}"
            print(f"Error: {self.initialization_error}")
            return False
        
    def initialize_bhavas(self):
        """Initialize bhava objects from data"""
        try:
            if isinstance(self.bhava_bala_data, dict):
                print(f"Processing bhava data with keys: {list(self.bhava_bala_data.keys())}")
                
                for bhava_num_str, bhava_info in self.bhava_bala_data.items():
                    try:
                        # Try to convert key to integer
                        bhava_num = int(bhava_num_str)
                        
                        # Check if this looks like a bhava entry (should have lord and lord_strength)
                        if isinstance(bhava_info, dict) and 'lord' in bhava_info:
                            self.bhavas[bhava_num] = {
                                'number': bhava_num,
                                'lord': bhava_info.get('lord', 'Unknown'),
                                'lord_strength': bhava_info.get('lord_strength', 'Unknown'),
                                'bhava_bala_class': bhava_info.get('bhava_bala_class', 'Unknown'),
                                'dominant_influence': bhava_info.get('dominant_influence', 'Unknown'),
                                'benefic_count': bhava_info.get('benefic_count', 0),
                                'malefic_count': bhava_info.get('malefic_count', 0),
                                'occupant_planets': bhava_info.get('occupant_planets', []),
                                'aspecting_planets': bhava_info.get('aspecting_planets', []),
                                'benefic_planets': bhava_info.get('benefic_planets', []),
                                'malefic_planets': bhava_info.get('malefic_planets', []),
                                'bhava_cusp': bhava_info.get('bhava_cusp', 0)
                            }
                            print(f"  Loaded Bhava {bhava_num}: Lord={bhava_info.get('lord')}, Strength={bhava_info.get('lord_strength')}")
                        else:
                            print(f"  Warning: Bhava {bhava_num_str} doesn't have expected structure")
                    except (ValueError, AttributeError) as e:
                        # Key is not a number, skip
                        print(f"  Skipping non-numeric key: {bhava_num_str}")
                        
                print(f"Successfully loaded {len(self.bhavas)} bhavas")
            else:
                print(f"Error: bhava_bala_data is not a dictionary (type: {type(self.bhava_bala_data)})")
                
        except Exception as e:
            print(f"Error initializing bhavas: {e}")
            import traceback
            traceback.print_exc()
    
    def get_analysis(self, domain=None):
        """Get analysis of bhava bala"""
        # Ensure engine is initialized
        if not self.ensure_initialized():
            return {"error": self.initialization_error or "Bhava Bala Engine not initialized"}
        
        try:
            analysis = {
                'bhavas_loaded': len(self.bhavas),
                'bhavas': self.bhavas,
                'formatted_bhavas': self.get_formatted_bhavas(),
                'strength_summary': self.get_bhava_strength_summary()
            }
            
            # If domain is provided, check for relevant bhavas
            if domain:
                analysis['domain'] = domain
                # Map domain to bhava number
                domain_bhava_map = self.get_domain_bhava_map(domain)
                analysis['relevant_bhavas'] = domain_bhava_map
                
                # Get detailed analysis for relevant bhavas
                detailed_analysis = []
                for bhava_num in domain_bhava_map:
                    if bhava_num in self.bhavas:
                        bhava_data = self.bhavas[bhava_num]
                        detailed_analysis.append({
                            'bhava': bhava_num,
                            'lord': bhava_data['lord'],
                            'lord_strength': bhava_data['lord_strength'],
                            'bala_class': bhava_data['bhava_bala_class'],
                            'dominant_influence': bhava_data['dominant_influence'],
                            'planet_summary': f"{len(bhava_data['occupant_planets'])} occupants, {len(bhava_data['aspecting_planets'])} aspects"
                        })
                
                analysis['detailed_analysis'] = detailed_analysis
            
            return analysis
            
        except Exception as e:
            return {"error": f"Analysis error: {e}"}
    
    def get_domain_bhava_map(self, domain):
        """Map domain to relevant bhavas"""
        # Extract D-number from domain string
        d_number = None
        if domain:
            import re
            match = re.search(r'D-(\d+)', domain)
            if match:
                d_number = int(match.group(1))
        
        # Map D-number to primary bhava
        d_to_bhava_map = {
            1: [1],   # Self - 1st bhava
            2: [2],   # Wealth - 2nd bhava
            3: [3],   # Siblings - 3rd bhava
            4: [4],   # Property - 4th bhava
            5: [5],   # Children - 5th bhava
            6: [6],   # Health - 6th bhava
            7: [7],   # Marriage - 7th bhava
            8: [8],   # Longevity - 8th bhava
            9: [9],   # Fortune - 9th bhava
            10: [10], # Career - 10th bhava
            11: [11], # Gains - 11th bhava
            12: [12], # Losses - 12th bhava
            16: [4, 9, 12],  # Travel - 4th (home), 9th (long travel), 12th (foreign)
            24: [5],  # Education - 5th bhava (intelligence)
            20: [9, 12]  # Spirituality - 9th (dharma), 12th (moksha)
        }
        
        if d_number in d_to_bhava_map:
            return d_to_bhava_map[d_number]
        
        # Default: return all bhavas
        return list(range(1, 13))
    
    def get_formatted_bhavas(self):
        """Get formatted string of all bhavas in format: bhava_number : lord : lord_strength"""
        formatted_lines = []
        for bhava_num in range(1, 13):
            if bhava_num in self.bhavas:
                bhava = self.bhavas[bhava_num]
                # Format: "1 : Moon : Weak"
                formatted_lines.append(f"{bhava_num:2d} : {bhava['lord']:12s} : {bhava['lord_strength']}")
            else:
                formatted_lines.append(f"{bhava_num:2d} : Not Found     : N/A")
        
        return "\n".join(formatted_lines)
    
    def get_bhava_strength_summary(self):
        """Get summary of bhava strengths"""
        strong_bhavas = []
        moderate_bhavas = []
        weak_bhavas = []
        unknown_bhavas = []
        
        for bhava_num, bhava in self.bhavas.items():
            bala_class = bhava['bhava_bala_class'].lower()
            if 'strong' in bala_class:
                strong_bhavas.append(bhava_num)
            elif 'moderate' in bala_class:
                moderate_bhavas.append(bhava_num)
            elif 'weak' in bala_class:
                weak_bhavas.append(bhava_num)
            else:
                unknown_bhavas.append(bhava_num)
        
        return {
            'strong': strong_bhavas,
            'moderate': moderate_bhavas,
            'weak': weak_bhavas,
            'unknown': unknown_bhavas,
            'strong_count': len(strong_bhavas),
            'moderate_count': len(moderate_bhavas),
            'weak_count': len(weak_bhavas),
            'unknown_count': len(unknown_bhavas)
        }

# Global engine instance
bhava_bala_engine = BhavaBalaEngine()

def init_bhava_bala_engine():
    """Initialize Bhava Bala Engine"""
    return bhava_bala_engine.ensure_initialized(), "Bhava Bala Engine initialized successfully"

def get_bhava_bala_analysis(domain=None):
    """Get bhava bala analysis"""
    return bhava_bala_engine.get_analysis(domain)

def get_bhava_bala_formatted():
    """Get formatted bhava bala string for logging"""
    return bhava_bala_engine.get_formatted_bhavas()