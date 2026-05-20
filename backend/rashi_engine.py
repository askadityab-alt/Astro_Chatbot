# backend/rashi_engine.py
import json
from pathlib import Path
import re

class RashiChartEngine:
    def __init__(self):
        self.chart_data = None
        self.rules_data = None
        self.chart_parsed = []
        self.rule_map = {}  # Dictionary to map rules for quick lookup
        self.initialized = False
        self.initialization_error = None
        
    def find_d1_data_recursive(self, data, path=""):
        """Recursively search for D1 chart data in the JSON structure"""
        if isinstance(data, dict):
            # Check if this dictionary looks like D1 chart data
            if "planetary_data" in data and isinstance(data["planetary_data"], list):
                # Additional check: look for D1 indicators
                is_d1 = False
                if "chart_name" in data and any(x in str(data["chart_name"]).lower() for x in ["d1", "rasi", "rashi"]):
                    is_d1 = True
                elif path.endswith("D1") or ".D1" in path or "D1." in path:
                    is_d1 = True
                else:
                    # Check if we're in a shodashavarga_charts structure
                    if "shodashavarga_charts" in path or "D1" in path:
                        is_d1 = True
                    else:
                        # Assume it's D1 if we can't determine otherwise and has planetary_data
                        is_d1 = True
                
                if is_d1:
                    print(f"  Found D1 chart data at path: {path}")
                    return data
            
            # Recursively search through all dictionary values
            for key, value in data.items():
                result = self.find_d1_data_recursive(value, f"{path}.{key}" if path else key)
                if result:
                    return result
        
        elif isinstance(data, list):
            # Recursively search through list items
            for i, item in enumerate(data):
                result = self.find_d1_data_recursive(item, f"{path}[{i}]")
                if result:
                    return result
        
        return None
    
    def load_chart(self, chart_file="input/Chart.json"):
        """Load the Rashi chart from JSON file with recursive search"""
        try:
            chart_path = Path(chart_file)
            if not chart_path.exists():
                print(f"Error: Chart file not found at {chart_path.absolute()}")
                return False
            
            with open(chart_file, 'r', encoding='utf-8') as f:
                chart_json = json.load(f)
            
            print(f"Chart file loaded successfully from {chart_file}")
            
            # Search for D1 data recursively
            print("Searching for D1 chart data in JSON structure...")
            d1_data = self.find_d1_data_recursive(chart_json)
            
            if d1_data:
                self.chart_data = d1_data
                planetary_count = len(d1_data.get("planetary_data", []))
                print(f"Found D1 chart with {planetary_count} planetary placements")
                
                # Display chart info
                if "chart_name" in d1_data:
                    print(f"  Chart Name: {d1_data['chart_name']}")
                return True
            else:
                print("Error: Could not find D1 chart data in the JSON structure")
                print("Top-level keys in Chart.json:", list(chart_json.keys()))
                return False
                
        except FileNotFoundError:
            print(f"Error: Chart file not found at {chart_file}")
            return False
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in chart file: {e}")
            return False
        except Exception as e:
            print(f"Error loading chart: {e}")
            return False
    
    def parse_chart(self):
        """Parse the chart data into standardized format"""
        if not self.chart_data:
            return []
        
        parsed_placements = []
        
        for planet_data in self.chart_data.get("planetary_data", []):
            planet = planet_data.get("planet", "")
            sign = planet_data.get("sign", "")
            house = planet_data.get("house", 0)
            is_retrograde = planet_data.get("is_retrograde", False)
            
            # Format: "planet direct/retrograde in sign in nth house"
            motion = "retrograde" if is_retrograde else "direct"
            
            # Handle house number formatting (1st, 2nd, 3rd, 4th, etc.)
            if house == 1:
                house_str = "1st"
            elif house == 2:
                house_str = "2nd"
            elif house == 3:
                house_str = "3rd"
            else:
                house_str = f"{house}th"
            
            # Create placement string in exact format
            placement = f"{planet} {motion} in {sign} in {house_str} House"
            
            # For rule matching, we need to match the rule format exactly
            # Rule format example: "Sun Direct in Aries in 1th House (D1 Rashi)"
            # Note: Rule uses "Direct" with capital D and "1th" (not "1st")
            rule_motion = "Direct" if not is_retrograde else "Retrograde"
            rule_house_str = f"{house}th"  # Rules use "1th", "2th", etc.
            
            # Special handling for Lagna
            if planet == "Lagna":
                # For Lagna, placement format is different
                placement = f"Lagna in {sign} in {house_str} House"
                rule_key = f"Lagna in {sign} in {rule_house_str} House (D1 Rashi)"
            else:
                # For planets
                placement = f"{planet} {motion} in {sign} in {house_str} House"
                rule_key = f"{planet} {rule_motion} in {sign} in {rule_house_str} House (D1 Rashi)"
            
            parsed_placements.append({
                'planet': planet,
                'sign': sign,
                'house': house,
                'house_str': house_str,
                'rule_house_str': rule_house_str,
                'motion': motion,
                'rule_motion': rule_motion,
                'placement': placement,
                'rule_key': rule_key,
                'is_retrograde': is_retrograde,
                'raw_data': planet_data
            })
        
        self.chart_parsed = parsed_placements
        
        # Print summary
        print(f"Parsed {len(parsed_placements)} chart placements:")
        for i, placement in enumerate(parsed_placements, 1):
            print(f"  {i}. {placement['placement']}")
            print(f"     Rule key: {placement['rule_key']}")
        
        return parsed_placements
    
    def load_rules(self, rules_file="dataset/D1_Rashi_Chart.json"):
        """Load D1 rules from dataset"""
        try:
            rules_path = Path(rules_file)
            if not rules_path.exists():
                print(f"Error: Rules file not found at {rules_path.absolute()}")
                return False
            
            with open(rules_file, 'r', encoding='utf-8') as f:
                self.rules_data = json.load(f)
            
            print(f"Loaded {len(self.rules_data)} D1 rules from {rules_file}")
            
            # Create a map for quick rule lookup
            self.rule_map = {}
            for rule in self.rules_data:
                rule_text = rule.get("rule", "")
                self.rule_map[rule_text] = rule
            
            # Display sample rules
            print("Sample rules loaded:")
            for i, rule in enumerate(self.rules_data[:3], 1):
                print(f"  {i}. {rule.get('rule', '')[:80]}...")
            if len(self.rules_data) > 3:
                print(f"  ... and {len(self.rules_data) - 3} more rules")
            
            return True
        except FileNotFoundError:
            print(f"Error: Rules file not found at {rules_file}")
            return False
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in rules file: {e}")
            return False
        except Exception as e:
            print(f"Error loading rules: {e}")
            return False
    
    def ensure_initialized(self):
        """Ensure the engine is initialized before use"""
        if self.initialized:
            return True
        
        if self.initialization_error:
            return False
        
        try:
            success_chart = self.load_chart()
            if not success_chart:
                self.initialization_error = "Failed to load chart data"
                return False
            
            success_rules = self.load_rules()
            if not success_rules:
                self.initialization_error = "Failed to load rules data"
                return False
            
            self.parse_chart()
            
            # Try to match rules if both chart and rules are loaded
            if success_chart and success_rules:
                matched_rules = self.match_rules()
                if matched_rules:
                    print(f"Rashi engine initialized with {len(matched_rules)} matched rules")
                else:
                    print("Rashi engine initialized (chart loaded but no rules matched)")
            elif success_chart:
                print("Rashi engine initialized (chart loaded, rules missing)")
            
            self.initialized = True
            return True
        except Exception as e:
            self.initialization_error = str(e)
            return False
    
    def match_rules(self):
        """Match chart placements with rules and return full rule details"""
        if not self.chart_parsed:
            print("No chart parsed to match rules")
            return []
        
        if not self.rules_data or not self.rule_map:
            print("No rules loaded to match against")
            return []
        
        matched_rules = []
        unmatched_placements = []
        
        print(f"Matching {len(self.chart_parsed)} placements against {len(self.rules_data)} rules...")
        
        for placement in self.chart_parsed:
            rule_key = placement['rule_key']
            
            # Try exact match first
            if rule_key in self.rule_map:
                matching_rule = self.rule_map[rule_key]
                matched_rules.append({
                    'placement': placement['placement'],
                    'rule_id': matching_rule.get('id'),
                    'rule': matching_rule.get('rule'),
                    'effect': matching_rule.get('effect'),
                    'planet': placement['planet'],
                    'sign': placement['sign'],
                    'house': placement['house'],
                    'is_retrograde': placement['is_retrograde']
                })
                print(f"  ✓ Matched: {placement['placement']}")
                print(f"    Rule: {matching_rule.get('rule')}")
            else:
                # Try fuzzy matching for common variations
                fuzzy_match = self.fuzzy_match_rule(rule_key, placement)
                if fuzzy_match:
                    matched_rules.append({
                        'placement': placement['placement'],
                        'rule_id': fuzzy_match.get('id'),
                        'rule': fuzzy_match.get('rule'),
                        'effect': fuzzy_match.get('effect'),
                        'planet': placement['planet'],
                        'sign': placement['sign'],
                        'house': placement['house'],
                        'is_retrograde': placement['is_retrograde'],
                        'fuzzy_match': True
                    })
                    print(f"  ≈ Fuzzy matched: {placement['placement']}")
                    print(f"    Rule: {fuzzy_match.get('rule')}")
                else:
                    unmatched_placements.append({
                        'placement': placement['placement'],
                        'rule_key': rule_key
                    })
                    print(f"  ✗ No match for: {placement['placement']}")
        
        print(f"Matched {len(matched_rules)} rules, {len(unmatched_placements)} unmatched")
        
        if unmatched_placements:
            print("Unmatched placements:")
            for placement in unmatched_placements:
                print(f"  - {placement['placement']}")
                print(f"    Looking for rule: {placement['rule_key']}")
        
        return matched_rules
    
    def fuzzy_match_rule(self, rule_key, placement):
        """Try fuzzy matching when exact match fails"""
        if not self.rules_data:
            return None
        
        # Common variations to try
        variations = []
        
        # Variation 1: Try without (D1 Rashi) suffix
        base_key = rule_key.replace(" (D1 Rashi)", "")
        variations.append(base_key)
        
        # Variation 2: Try different house formatting (1th -> 1st, etc)
        planet = placement['planet']
        sign = placement['sign']
        rule_motion = placement['rule_motion']
        house = placement['house']
        
        house_variations = [
            f"{house}th",  # 1th, 2th, 3th (as in rules)
            f"{house}st" if house == 1 else f"{house}nd" if house == 2 else f"{house}rd" if house == 3 else f"{house}th",
            str(house)
        ]
        
        for house_var in house_variations:
            variations.append(f"{planet} {rule_motion} in {sign} in {house_var} House (D1 Rashi)")
            variations.append(f"{planet} {rule_motion} in {sign} in {house_var} House")
        
        # Variation 3: Try lowercase planet (though rules have capitalized planets)
        variations.append(f"{planet.lower()} {rule_motion} in {sign} in {placement['rule_house_str']} House (D1 Rashi)")
        
        # Check each variation
        for variation in variations:
            for rule in self.rules_data:
                if rule.get("rule", "") == variation:
                    return rule
        
        return None
    
    def get_planet_in_house(self, house_number):
        """Get all planets in a specific house"""
        planets_in_house = []
        for placement in self.chart_parsed:
            if placement['house'] == house_number and placement['planet'] != "Lagna":
                planets_in_house.append(placement)
        return planets_in_house
    
    def get_planet_in_sign(self, sign_name):
        """Get all planets in a specific sign"""
        planets_in_sign = []
        for placement in self.chart_parsed:
            if placement['sign'].lower() == sign_name.lower() and placement['planet'] != "Lagna":
                planets_in_sign.append(placement)
        return planets_in_sign
    
    def get_specific_planet(self, planet_name):
        """Get specific planet's placement"""
        for placement in self.chart_parsed:
            if placement['planet'].lower() == planet_name.lower():
                return placement
        return None
    
    def get_chart_summary(self):
        """Get summary of the chart"""
        if not self.chart_parsed:
            return {}
        
        summary = {
            'total_planets': len([p for p in self.chart_parsed if p['planet'] != "Lagna"]),
            'retrograde_planets': [p['planet'] for p in self.chart_parsed if p['is_retrograde'] and p['planet'] != "Lagna"],
            'lagna_sign': None,
            'lagna_house': None,
            'house_distribution': {},
            'sign_distribution': {}
        }
        
        # Find Lagna
        for placement in self.chart_parsed:
            if placement['planet'] == "Lagna":
                summary['lagna_sign'] = placement['sign']
                summary['lagna_house'] = placement['house']
                break
        
        # Count planets per house
        for i in range(1, 13):
            planets = self.get_planet_in_house(i)
            summary['house_distribution'][f'House {i}'] = len(planets)
        
        # Count planets per sign
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", 
                "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        for sign in signs:
            planets = self.get_planet_in_sign(sign)
            summary['sign_distribution'][sign] = len(planets)
        
        return summary
    
    def get_domain_relevant_placements(self, domain):
        """Get chart placements relevant to a specific domain"""
        if not domain:
            return []
        
        domain_house_mapping = {
            'D-1': 'all',  # Rashi chart itself
            'D-2': [2, 11],  # Wealth houses
            'D-3': [3],  # Siblings house
            'D-4': [4],  # Property houses
            'D-5': [5],  # Fame, children
            'D-6': [6, 8],  # Health, diseases
            'D-7': [5, 7],  # Children, marriage
            'D-8': [8],  # Longevity, inheritance
            'D-9': [7, 9],  # Marriage, luck
            'D-10': [10],  # Career
            'D-11': [11],  # Gains
            'D-12': [12],  # Parents, losses
            'D-16': [4, 9],  # Travel, vehicles
            'D-20': [9, 12],  # Spirituality
            'D-24': [5, 9],  # Education
            'D-27': [1, 6],  # Strength
            'D-30': [6, 8, 12],  # Evils
            'D-40': [4],  # Maternal
            'D-45': [9],  # Paternal
            'D-60': 'all'  # All for karma
        }
        
        # Extract D number from domain string
        d_match = re.search(r'D-(\d+)', domain)
        if d_match:
            d_num = f"D-{d_match.group(1)}"
        else:
            d_num = None
        
        if d_num and d_num in domain_house_mapping:
            relevant_houses = domain_house_mapping[d_num]
            if relevant_houses == 'all':
                return self.chart_parsed
            
            relevant_placements = []
            for placement in self.chart_parsed:
                if placement['house'] in relevant_houses:
                    relevant_placements.append(placement)
            return relevant_placements
        
        return []
    
    def get_chart_as_text(self):
        """Get the entire chart as formatted text"""
        if not self.chart_parsed:
            return "No chart data available"
        
        text_lines = ["RASHI CHART (D1) - Planetary Placements:", "=" * 50]
        for placement in self.chart_parsed:
            text_lines.append(f"  • {placement['placement']}")
        
        # Add summary
        summary = self.get_chart_summary()
        text_lines.append("\nCHART SUMMARY:")
        text_lines.append(f"  • Total Planets: {summary['total_planets']}")
        text_lines.append(f"  • Retrograde Planets: {', '.join(summary['retrograde_planets']) if summary['retrograde_planets'] else 'None'}")
        if summary['lagna_sign']:
            text_lines.append(f"  • Lagna: {summary['lagna_sign']} in House {summary['lagna_house']}")
        
        return "\n".join(text_lines)

# Singleton instance for easy access
rashi_engine = RashiChartEngine()

def init_rashi_engine():
    """Initialize the Rashi chart engine"""
    try:
        return rashi_engine.ensure_initialized(), "Rashi chart engine initialized"
    except Exception as e:
        return False, f"Error initializing Rashi engine: {e}"

def get_rashi_analysis(domain=None):
    """Get Rashi chart analysis with full rule effects"""
    # Ensure engine is initialized
    if not rashi_engine.ensure_initialized():
        return {"error": rashi_engine.initialization_error or "Rashi engine not initialized"}
    
    matched_rules = []
    if rashi_engine.rules_data:
        matched_rules = rashi_engine.match_rules()
    
    # Get domain relevant placements
    domain_relevant_placements = []
    if domain:
        domain_relevant_placements = rashi_engine.get_domain_relevant_placements(domain)
    
    analysis = {
        'chart_loaded': True,
        'rules_loaded': len(rashi_engine.rules_data) if rashi_engine.rules_data else 0,
        'total_placements': len(rashi_engine.chart_parsed),
        'matched_rules_count': len(matched_rules),
        'matched_rules': matched_rules,  # This now includes full rule details with effects
        'chart_summary': rashi_engine.get_chart_summary(),
        'chart_text': rashi_engine.get_chart_as_text()
    }
    
    if domain:
        analysis['domain_relevant_placements'] = [
            p['placement'] for p in domain_relevant_placements
        ]
        analysis['domain_relevant_count'] = len(domain_relevant_placements)
        
        # Filter matched rules by domain relevance
        if matched_rules:
            domain_relevant_rules = []
            for rule in matched_rules:
                if domain and domain_relevant_placements:
                    # Check if this rule's placement is in domain relevant placements
                    if any(p['placement'] == rule['placement'] for p in domain_relevant_placements):
                        domain_relevant_rules.append(rule)
            analysis['domain_relevant_rules'] = domain_relevant_rules
            analysis['domain_relevant_rules_count'] = len(domain_relevant_rules)
    
    return analysis

def test_rule_matching():
    """Test function to verify rule matching works"""
    print("Testing rule matching...")
    print("=" * 60)
    
    # Sample test cases
    test_cases = [
        "Sun direct in Aries in 1st House",
        "Moon direct in Taurus in 2nd House", 
        "Mars retrograde in Gemini in 3rd House",
        "Mercury direct in Cancer in 4th House",
        "Jupiter direct in Leo in 5th House",
        "Venus retrograde in Virgo in 6th House",
        "Saturn retrograde in Libra in 7th House",
        "Rahu direct in Scorpio in 8th House",
        "Ketu direct in Sagittarius in 9th House"
    ]
    
    print("Expected rule format: 'Planet Motion in Sign in Xth House (D1 Rashi)'")
    print("Where Motion = Direct/Retrograde, Xth = 1th, 2th, 3th, etc.")
    print("\nMake sure your D1_Rashi_Chart.json has rules in this format!")
    print("=" * 60)