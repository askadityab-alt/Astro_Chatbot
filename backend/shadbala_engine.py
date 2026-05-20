import json
from pathlib import Path

class ShadbalaEngine:
    def __init__(self):
        self.chart_data = None
        self.shadbala_data = None
        self.shadbala_rules = {}
        self.initialized = False
        self.load_success = False
        self.error_message = ""
        self.matched_rules = []
        
    def initialize(self):
        """Initialize the Shadbala engine by loading all required files"""
        try:
            # Load Chart.json for shadbala data
            chart_path = Path("input/Chart.json")
            if not chart_path.exists():
                self.error_message = f"Chart.json not found at: {chart_path.absolute()}"
                return False
            
            with open(chart_path, 'r', encoding='utf-8') as f:
                self.chart_data = json.load(f)
            
            # COMPREHENSIVE SHADBALA SEARCH: Look for shadbala data anywhere in the JSON
            self.shadbala_data = self._find_shadbala_data(self.chart_data)
            
            if not self.shadbala_data:
                # Try alternative search methods
                self.shadbala_data = self._deep_search_shadbala(self.chart_data)
            
            if not self.shadbala_data:
                self.error_message = "No shadbala data found in Chart.json after comprehensive search"
                return False
            
            # Verify we have valid shadbala data
            if isinstance(self.shadbala_data, dict) and self.shadbala_data.get('success', False):
                print("✓ Found valid shadbala data in Chart.json")
            elif 'results' in self.shadbala_data or 'planets' in self.shadbala_data:
                print("✓ Found shadbala data structure in Chart.json")
            else:
                print(f"⚠ Shadbala data found but format may be different: {type(self.shadbala_data)}")
            
            # Load Shadbala rules from JSON file
            rules_path = Path("dataset/Shadbala.json")
            if not rules_path.exists():
                print(f"Warning: Shadbala.json not found. Creating sample rules.")
                self._create_sample_rules_json()
            else:
                self._load_shadbala_rules_json(rules_path)
            
            self.initialized = True
            self.load_success = True
            
            # Count planets found in shadbala data
            planet_count = self._count_planets_in_shadbala()
            print(f"✓ Shadbala engine initialized successfully")
            print(f"  - Planets with shadbala data: {planet_count}")
            print(f"  - Loaded {len(self.shadbala_rules)} shadbala rules")
            return True
            
        except Exception as e:
            self.error_message = str(e)
            print(f"✗ Shadbala engine initialization error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _find_shadbala_data(self, data, path=""):
        """
        Comprehensive search for shadbala data in nested JSON structure
        Returns the first shadbala data structure found
        """
        # If data is a dictionary
        if isinstance(data, dict):
            # Check for direct shadbala key
            if 'shadbala' in data:
                shadbala_val = data['shadbala']
                print(f"Found 'shadbala' key at path: {path}/shadbala")
                if isinstance(shadbala_val, dict) and ('results' in shadbala_val or 'planets' in shadbala_val):
                    return shadbala_val
                elif isinstance(shadbala_val, dict) and any(key in shadbala_val for key in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']):
                    return {'results': shadbala_val}
            
            # Check for shadbala results directly
            if 'results' in data and isinstance(data['results'], dict):
                # Check if results contain planet data that looks like shadbala
                planets_found = []
                for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                    if planet in data['results']:
                        planet_data = data['results'][planet]
                        if isinstance(planet_data, dict) and ('rupa' in planet_data or 'total_shadbala' in planet_data):
                            planets_found.append(planet)
                
                if planets_found:
                    print(f"Found planet results at path: {path}/results with planets: {', '.join(planets_found)}")
                    return {'results': data['results']}
            
            # Check for specific planet keys that contain shadbala data
            for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet in data and isinstance(data[planet], dict):
                    planet_data = data[planet]
                    if 'rupa' in planet_data or 'total_shadbala' in planet_data:
                        print(f"Found {planet} with shadbala data at path: {path}/{planet}")
                        # Collect all planet data
                        all_planets = {}
                        for p in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                            if p in data and isinstance(data[p], dict):
                                all_planets[p] = data[p]
                        return {'results': all_planets}
            
            # Recursively search nested dictionaries
            for key, value in data.items():
                result = self._find_shadbala_data(value, f"{path}/{key}")
                if result:
                    return result
        
        # If data is a list
        elif isinstance(data, list):
            for i, item in enumerate(data):
                result = self._find_shadbala_data(item, f"{path}[{i}]")
                if result:
                    return result
        
        return None
    
    def _deep_search_shadbala(self, data):
        """
        Deep search for any data that looks like shadbala structure
        """
        if isinstance(data, dict):
            # Check if this dictionary has planet data with rupa or total_shadbala
            planets_found = []
            for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet in data and isinstance(data[planet], dict):
                    planet_data = data[planet]
                    if 'rupa' in planet_data or 'total_shadbala' in planet_data:
                        planets_found.append(planet)
            
            if planets_found:
                print(f"Deep search found shadbala-like data for planets: {', '.join(planets_found)}")
                # Extract all planet data
                results = {}
                for planet in planets_found:
                    results[planet] = data[planet]
                
                # Look for summary
                summary = {}
                for key in ['summary', 'calculation_method', 'average_shadbala', 'total_shadbala']:
                    if key in data:
                        if key == 'summary' and isinstance(data[key], dict):
                            summary = data[key]
                        else:
                            summary[key] = data[key]
                
                if summary:
                    results['summary'] = summary
                
                return {'results': results}
            
            # Recursively search
            for value in data.values():
                result = self._deep_search_shadbala(value)
                if result:
                    return result
        
        elif isinstance(data, list):
            for item in data:
                result = self._deep_search_shadbala(item)
                if result:
                    return result
        
        return None
    
    def _count_planets_in_shadbala(self):
        """Count how many planets have shadbala data"""
        if not self.shadbala_data:
            return 0
        
        count = 0
        # Check different possible structures
        if 'results' in self.shadbala_data:
            results = self.shadbala_data['results']
            for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet in results and isinstance(results[planet], dict):
                    count += 1
        elif any(planet in self.shadbala_data for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']):
            for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet in self.shadbala_data:
                    count += 1
        
        return count
    
    def _create_sample_rules_json(self):
        """Create sample shadbala rules JSON file if doesn't exist"""
        sample_rules = []
        planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
        ranges = [
            {"range": "0-4.99", "label": "Very weak", "effect_suffix": "Planet struggles to give results."},
            {"range": "5-5.99", "label": "Weak", "effect_suffix": "Planet struggles to give results."},
            {"range": "6-6.99", "label": "Adequate", "effect_suffix": "Planet gives moderate results."},
            {"range": "7-8.99", "label": "Strong", "effect_suffix": "Planet gives strong, authoritative results."},
            {"range": "9-99", "label": "Very strong", "effect_suffix": "Planet gives strong, authoritative results."}
        ]
        
        rule_id_counter = 1
        
        for planet in planets:
            for range_info in ranges:
                rule_string = f"{planet} Shadbala {range_info['range']} Rupas"
                effect = f"Shadbala measures intrinsic planetary strength.\n\nStrength Level: {range_info['label']}.\n\nEffect:\n{range_info['effect_suffix']}\n\nDasha Rule (Mandatory):\nA planet with high Shadbala will give strong and timely results in its Mahadasha or Antardasha even if sign placement is weak."
                
                rule_data = {
                    "id": rule_id_counter,
                    "rule": rule_string,
                    "effect": effect,
                    "planet": planet,
                    "range": range_info['range'],
                    "strength_label": range_info['label']
                }
                sample_rules.append(rule_data)
                rule_id_counter += 1
        
        # Save to JSON file
        rules_path = Path("dataset/Shadbala.json")
        rules_path.parent.mkdir(exist_ok=True, parents=True)
        
        with open(rules_path, 'w', encoding='utf-8') as f:
            json.dump(sample_rules, f, indent=2)
        
        print(f"Created sample Shadbala.json with {len(sample_rules)} rules")
        
        # Load the created rules
        self._load_shadbala_rules_json(rules_path)
    
    def _load_shadbala_rules_json(self, rules_path):
        """Load shadbala rules from JSON file"""
        try:
            with open(rules_path, 'r', encoding='utf-8') as f:
                rules_data = json.load(f)
            
            # Clear existing rules
            self.shadbala_rules = {}
            
            for rule_data in rules_data:
                rule_text = rule_data.get('rule', '')
                planet = rule_data.get('planet', '')
                range_str = rule_data.get('range', '')
                
                # Create a key for quick lookup
                if planet and range_str:
                    key = f"{planet.lower()}_{range_str}"
                    self.shadbala_rules[key] = rule_data
                elif rule_text:
                    # Parse from rule text if fields not explicitly present
                    # Format: "Sun Shadbala 0-4.99 Rupas"
                    parts = rule_text.split()
                    if len(parts) >= 4 and parts[1].lower() == 'shadbala':
                        planet = parts[0]
                        range_str = parts[2]
                        key = f"{planet.lower()}_{range_str}"
                        self.shadbala_rules[key] = rule_data
            
            print(f"Loaded {len(self.shadbala_rules)} shadbala rules from {rules_path}")
            
        except Exception as e:
            print(f"Error loading shadbala rules from JSON: {e}")
            import traceback
            traceback.print_exc()
            self.shadbala_rules = {}
    
    def get_rupa_range(self, rupa_value):
        """Determine the shadbala range for a given rupa value"""
        if rupa_value < 5:
            return "0-4.99"
        elif rupa_value < 6:
            return "5-5.99"
        elif rupa_value < 7:
            return "6-6.99"
        elif rupa_value < 9:
            return "7-8.99"
        else:
            return "9-99"
    
    def get_strength_label(self, range_str):
        """Get the strength label for a range"""
        range_labels = {
            "0-4.99": "Very weak",
            "5-5.99": "Weak",
            "6-6.99": "Adequate",
            "7-8.99": "Strong",
            "9-99": "Very strong"
        }
        return range_labels.get(range_str, "Unknown")
    
    def extract_planet_data(self):
        """Extract planet data from shadbala structure"""
        planet_data = {}
        summary = {}
        
        if not self.shadbala_data:
            return planet_data, summary
        
        # Try different possible structures
        if 'results' in self.shadbala_data:
            results = self.shadbala_data['results']
            
            # Extract planet data
            for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet in results and isinstance(results[planet], dict):
                    planet_data[planet] = results[planet]
            
            # Extract summary if available
            if 'summary' in results:
                summary = results['summary']
        
        # Alternative: direct planet keys
        elif any(planet in self.shadbala_data for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']):
            for planet in ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']:
                if planet in self.shadbala_data:
                    planet_data[planet] = self.shadbala_data[planet]
        
        # Look for summary in top level
        if not summary and 'summary' in self.shadbala_data:
            summary = self.shadbala_data['summary']
        
        return planet_data, summary
    
    def analyze_shadbala(self, domain=None):
        """
        Analyze shadbala for all planets and match with rules
        
        Args:
            domain: Optional domain for filtering (not currently used for shadbala)
        
        Returns:
            dict with shadbala analysis results
        """
        if not self.initialized or not self.load_success:
            return {
                'error': 'Shadbala engine not initialized or failed to load',
                'shadbala_loaded': False
            }
        
        if not self.shadbala_data:
            return {
                'error': 'No shadbala data available',
                'shadbala_loaded': False
            }
        
        # Extract planet data and summary
        planet_data, summary = self.extract_planet_data()
        
        if not planet_data:
            return {
                'error': 'No planet shadbala data found',
                'shadbala_loaded': False
            }
        
        analysis_results = []
        matched_rules = []
        
        # Process each planet
        planets_analyzed = list(planet_data.keys())
        
        for planet_name, planet_info in planet_data.items():
            # Try to get rupa value from different possible field names
            rupa_value = None
            
            # Try different field names for rupa
            for field_name in ['rupa', 'Rupa', 'rupas', 'Rupas', 'shadbala_rupa', 'shadbalaRupa']:
                if field_name in planet_info:
                    rupa_value = planet_info[field_name]
                    break
            
            # If not found, try to calculate from total_shadbala
            if rupa_value is None and 'total_shadbala' in planet_info:
                total_shadbala = planet_info['total_shadbala']
                # Approximate rupa: total_shadbala / 60 (standard conversion)
                rupa_value = total_shadbala / 60.0
            
            # If still not found, use default
            if rupa_value is None:
                rupa_value = 0
                print(f"Warning: No rupa value found for {planet_name}, using default 0")
            
            # Get total shadbala
            total_shadbala = planet_info.get('total_shadbala', 0)
            
            # Get components if available
            components = planet_info.get('components', {})
            
            # Determine range
            range_str = self.get_rupa_range(rupa_value)
            strength_label = self.get_strength_label(range_str)
            
            # Look for matching rule
            key = f"{planet_name.lower()}_{range_str}"
            matched_rule = None
            
            if key in self.shadbala_rules:
                matched_rule = self.shadbala_rules[key]
            else:
                # Try to find by rule string
                rule_string = f"{planet_name} Shadbala {range_str} Rupas"
                for rule_data in self.shadbala_rules.values():
                    if rule_data.get('rule') == rule_string:
                        matched_rule = rule_data
                        break
            
            # Add to matched rules list
            if matched_rule:
                matched_rules.append(matched_rule)
            
            # Prepare planet analysis
            planet_analysis = {
                'planet': planet_name,
                'rupa': round(float(rupa_value), 2),
                'total_shadbala': round(float(total_shadbala), 2),
                'range': range_str,
                'strength_label': strength_label,
                'components': {
                    'sthana_bala': components.get('sthana_bala', 0),
                    'dig_bala': components.get('dig_bala', 0),
                    'kala_bala': components.get('kala_bala', 0),
                    'chesta_bala': components.get('chesta_bala', 0),
                    'naisargika_bala': components.get('naisargika_bala', 0),
                    'drik_bala': components.get('drik_bala', 0)
                },
                'matched_rule': matched_rule,
                'raw_data': planet_info  # Keep raw data for debugging
            }
            
            analysis_results.append(planet_analysis)
        
        # Sort by rupa value (descending)
        analysis_results.sort(key=lambda x: x['rupa'], reverse=True)
        
        # Store matched rules for logging
        self.matched_rules = matched_rules
        
        # Calculate summary statistics if not provided
        if not summary:
            total_rupa = sum(p['rupa'] for p in analysis_results)
            total_shadbala_sum = sum(p['total_shadbala'] for p in analysis_results)
            avg_rupa = total_rupa / len(analysis_results) if analysis_results else 0
            
            summary = {
                'average_shadbala': round(total_shadbala_sum / len(analysis_results), 2) if analysis_results else 0,
                'total_shadbala': round(total_shadbala_sum, 2),
                'calculation_method': 'extracted_from_data',
                'planets_analyzed': planets_analyzed,
                'average_rupa': round(avg_rupa, 2)
            }
        
        return {
            'shadbala_loaded': True,
            'planets_analyzed': planets_analyzed,
            'planets_count': len(planets_analyzed),
            'matched_rules_count': len(matched_rules),
            'analysis_results': analysis_results,
            'matched_rules': matched_rules,
            'summary': summary
        }
    
    def get_shadbala_summary(self):
        """Get formatted shadbala summary"""
        if not self.shadbala_data or not self.initialized:
            return "Shadbala engine not initialized"
        
        analysis = self.analyze_shadbala()
        if 'error' in analysis:
            return analysis['error']
        
        summary_lines = []
        summary = analysis.get('summary', {})
        
        summary_lines.append(f"Shadbala Summary:")
        summary_lines.append(f"  Calculation Method: {summary.get('calculation_method', 'Extracted from data')}")
        summary_lines.append(f"  Average Shadbala: {summary.get('average_shadbala', 0):.2f}")
        summary_lines.append(f"  Total Shadbala: {summary.get('total_shadbala', 0):.2f}")
        summary_lines.append(f"  Planets Analyzed: {', '.join(summary.get('planets_analyzed', []))}")
        
        return "\n".join(summary_lines)
    
    def get_planet_strengths_formatted(self):
        """Get formatted planet strengths"""
        if not self.shadbala_data or not self.initialized:
            return "Shadbala engine not initialized"
        
        analysis = self.analyze_shadbala()
        if 'error' in analysis:
            return analysis['error']
        
        lines = ["Planet Strengths (Shadbala):"]
        lines.append("=" * 50)
        
        analysis_results = analysis.get('analysis_results', [])
        if analysis_results:
            for planet_data in analysis_results:
                lines.append(f"{planet_data['planet']}:")
                lines.append(f"  Rupa: {planet_data['rupa']:.2f} ({planet_data['strength_label']})")
                lines.append(f"  Total Shadbala: {planet_data['total_shadbala']:.2f}")
                lines.append(f"  Range: {planet_data['range']} Rupas")
                if planet_data.get('matched_rule'):
                    rule_effect = planet_data['matched_rule'].get('effect', '').split('\n')[0]
                    lines.append(f"  Effect: {rule_effect[:60]}...")
        
        return "\n".join(lines)
    
    def get_domain_relevant_analysis(self, domain):
        """
        Get shadbala analysis filtered by domain
        
        Args:
            domain: Domain string (e.g., "D-10 (Dasamsha)")
        
        Returns:
            Filtered shadbala analysis
        """
        full_analysis = self.analyze_shadbala()
        
        if 'error' in full_analysis:
            return full_analysis
        
        # Domain filtering logic can be added here if needed
        # For now, return full analysis
        return full_analysis

# Global engine instance
shadbala_engine = None

def init_shadbala_engine():
    """Initialize the shadbala engine (lazy loading)"""
    global shadbala_engine
    try:
        shadbala_engine = ShadbalaEngine()
        success = shadbala_engine.initialize()
        return success, "Shadbala engine initialized successfully" if success else f"Shadbala engine failed: {shadbala_engine.error_message}"
    except Exception as e:
        return False, f"Error initializing Shadbala engine: {str(e)}"

def get_shadbala_analysis(domain=None):
    """Get shadbala analysis"""
    global shadbala_engine
    if shadbala_engine is None:
        success, message = init_shadbala_engine()
        if not success:
            return {
                'shadbala_loaded': False,
                'error': message
            }
    
    return shadbala_engine.analyze_shadbala(domain)

def get_shadbala_formatted():
    """Get formatted shadbala information for logging"""
    global shadbala_engine
    if shadbala_engine is None or not shadbala_engine.initialized:
        return "Shadbala engine not initialized"
    
    return shadbala_engine.get_planet_strengths_formatted()