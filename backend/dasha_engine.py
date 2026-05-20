import json
from datetime import datetime
from pathlib import Path
import re

class DashaEngine:
    def __init__(self):
        self.dasha_data = None
        self.chart_metadata = None
        self.dasha_rules = {}
        self.initialized = False
        self.load_success = False
        self.error_message = ""
        
    def initialize(self):
        """Initialize the Dasha engine by loading all required files"""
        try:
            # Load Dasha.json
            dasha_path = Path("input/Dasha.json")
            if not dasha_path.exists():
                self.error_message = f"Dasha.json not found at: {dasha_path.absolute()}"
                return False
            
            with open(dasha_path, 'r', encoding='utf-8') as f:
                self.dasha_data = json.load(f)
            
            # Load Chart.json for nakshatra
            chart_path = Path("input/Chart.json")
            if not chart_path.exists():
                self.error_message = f"Chart.json not found at: {chart_path.absolute()}"
                return False
            
            with open(chart_path, 'r', encoding='utf-8') as f:
                chart_data = json.load(f)
                self.chart_metadata = chart_data.get('metadata', {})
            
            # Load Dasha_Nakshatra rules from JSON file
            rules_path = Path("dataset/Dasha_Nakshatra.json")
            if not rules_path.exists():
                print(f"Warning: Dasha_Nakshatra.json not found. Creating sample rules.")
                self._create_sample_rules_json()
            else:
                self._load_dasha_rules_json(rules_path)
            
            self.initialized = True
            self.load_success = True
            print("✓ Dasha engine initialized successfully")
            print(f"  - Nakshatra: {self.chart_metadata.get('nakshatra', 'Unknown')}")
            print(f"  - Loaded {len(self.dasha_rules)} dasha rules")
            return True
            
        except Exception as e:
            self.error_message = str(e)
            print(f"✗ Dasha engine initialization error: {e}")
            return False
    
    def _create_sample_rules_json(self):
        """Create sample dasha rules JSON file if doesn't exist"""
        sample_rules = []
        # Create rules for each combination of nakshatra and level
        nakshatras = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", 
                     "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha", "Mula"]
        
        # Define sample planets for each level
        level_planets = {
            "mahadasha": ["Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus"],
            "bhukti": ["Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus", "Sun"],
            "pratyantar": ["Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus", "Sun", "Moon"],
            "sookshma": ["Mercury", "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn"],
            "prana": ["Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu"]
        }
        
        rule_id_counter = 1
        
        # Create rules for each nakshatra and each level
        for nakshatra in nakshatras:
            for level, planets in level_planets.items():
                for planet in planets[:3]:  # Create 3 rules per level for each nakshatra
                    rule_string = f"{nakshatra} Nakshatra × {planet} {level.capitalize()}"
                    
                    # Create appropriate effect based on level
                    if level == "mahadasha":
                        effect = f"This Mahadasha period of {planet} for {nakshatra} Nakshatra indicates a major life phase. "
                        if planet == "Sun":
                            effect += "Focus on leadership, authority, and self-expression."
                        elif planet == "Moon":
                            effect += "Emotional growth, family matters, and intuition are highlighted."
                        elif planet == "Mars":
                            effect += "Energy, initiative, and competitive activities are emphasized."
                        elif planet == "Mercury":
                            effect += "Communication, learning, and intellectual pursuits are favored."
                        elif planet == "Jupiter":
                            effect += "Growth, expansion, wisdom, and spiritual development."
                        elif planet == "Venus":
                            effect += "Relationships, arts, luxury, and harmony are prominent."
                        elif planet == "Saturn":
                            effect += "Discipline, hard work, responsibility, and long-term gains."
                        elif planet in ["Rahu", "Ketu"]:
                            effect += "Unexpected changes, transformation, and karmic lessons."
                    elif level == "bhukti":
                        effect = f"This Bhukti period of {planet} within the current Mahadasha brings focus on specific areas. "
                        effect += "It represents a sub-period with more refined influences."
                    elif level == "pratyantar":
                        effect = f"This Pratyantar period of {planet} refines the Bhukti influences further. "
                        effect += "Short-term trends and daily activities are highlighted."
                    elif level == "sookshma":
                        effect = f"This Sookshma period of {planet} deals with subtle influences and mental states. "
                        effect += "Inner growth and subconscious patterns are active."
                    elif level == "prana":
                        effect = f"This Prana period of {planet} represents the most subtle level of influence. "
                        effect += "Spiritual insights and energy flow are emphasized."
                    
                    rule_data = {
                        "id": rule_id_counter,
                        "rule": rule_string,
                        "effect": effect,
                        "nakshatra": nakshatra,
                        "level": level,
                        "planet": planet
                    }
                    sample_rules.append(rule_data)
                    rule_id_counter += 1
        
        # Save to JSON file
        rules_path = Path("dataset/Dasha_Nakshatra.json")
        rules_path.parent.mkdir(exist_ok=True, parents=True)
        
        with open(rules_path, 'w', encoding='utf-8') as f:
            json.dump(sample_rules, f, indent=2)
        
        print(f"Created sample Dasha_Nakshatra.json with {len(sample_rules)} rules")
        
        # Load the created rules
        self._load_dasha_rules_json(rules_path)
    
    def _load_dasha_rules_json(self, rules_path):
        """Load dasha rules from JSON file"""
        try:
            with open(rules_path, 'r', encoding='utf-8') as f:
                rules_data = json.load(f)
            
            # Clear existing rules
            self.dasha_rules = {}
            
            for rule_data in rules_data:
                # Extract nakshatra, level, and planet from the rule string
                rule_text = rule_data.get('rule', '')
                nakshatra = None
                level = None
                planet = None
                
                # Parse the rule string to extract components
                if rule_text:
                    # Format: "Ashwini Nakshatra × Sun Mahadasha"
                    # or similar patterns
                    if '×' in rule_text:
                        parts = rule_text.split('×')
                        if len(parts) == 2:
                            # Parse nakshatra from first part
                            nakshatra_part = parts[0].strip()
                            if 'Nakshatra' in nakshatra_part:
                                nakshatra = nakshatra_part.replace('Nakshatra', '').strip()
                            else:
                                nakshatra = nakshatra_part
                            
                            # Parse planet and level from second part
                            level_planet_part = parts[1].strip()
                            level_planet_words = level_planet_part.split()
                            
                            # The level is usually the last word (Mahadasha, Bhukti, etc.)
                            if level_planet_words:
                                level = level_planet_words[-1].lower()
                                planet = ' '.join(level_planet_words[:-1]).strip()
                
                # If parsing from rule string failed, try to get from explicit fields
                if not nakshatra:
                    nakshatra = rule_data.get('nakshatra', '')
                if not level:
                    level = rule_data.get('level', '')
                if not planet:
                    planet = rule_data.get('planet', '')
                
                # Use rule_id or id field
                rule_id = rule_data.get('rule_id') or rule_data.get('id')
                
                if nakshatra and level and planet and rule_text:
                    # Create a key for quick lookup
                    key = f"{nakshatra.lower()}_{level.lower()}_{planet.lower()}"
                    
                    # Store the rule data with parsed fields
                    self.dasha_rules[key] = {
                        'rule_id': str(rule_id) if rule_id else f"RULE-{len(self.dasha_rules)+1:03d}",
                        'rule': rule_text,
                        'effect': rule_data.get('effect', ''),
                        'nakshatra': nakshatra,
                        'level': level,
                        'planet': planet
                    }
            
            print(f"Loaded {len(self.dasha_rules)} dasha rules from {rules_path}")
            
        except Exception as e:
            print(f"Error loading dasha rules from JSON: {e}")
            import traceback
            traceback.print_exc()
            self.dasha_rules = {}
    
    def parse_time_window(self, time_window):
        """
        Parse time window into start and end dates
        
        Args:
            time_window: dict from app.py with either:
                - 'day': "yyyy-mm-dd"
                - 'start_date': "yyyy-mm-dd", 'end_date': "yyyy-mm-dd"
        
        Returns:
            dict with start_date, end_date, and is_single_day flag
        """
        if not time_window:
            return None
        
        result = {
            'start_date': None,
            'end_date': None,
            'is_single_day': False
        }
        
        try:
            if 'day' in time_window:
                # Single day
                day_str = time_window['day']
                day_date = datetime.strptime(day_str, '%Y-%m-%d')
                result['start_date'] = day_date
                result['end_date'] = day_date
                result['is_single_day'] = True
            elif 'start_date' in time_window and 'end_date' in time_window:
                # Date range
                start_str = time_window['start_date']
                end_str = time_window['end_date']
                result['start_date'] = datetime.strptime(start_str, '%Y-%m-%d')
                result['end_date'] = datetime.strptime(end_str, '%Y-%m-%d')
                result['is_single_day'] = (result['start_date'] == result['end_date'])
            
            return result
            
        except Exception as e:
            print(f"Error parsing time window: {e}")
            return None
    
    def find_dasha_period(self, target_date, level="mahadasha"):
        """
        Find dasha period for a specific level at target date
        
        Args:
            target_date: datetime object
            level: "mahadasha", "bhukti", "pratyantar", "sookshma", or "prana"
        
        Returns:
            dict with period details or None if not found
        """
        if not self.dasha_data or 'periods' not in self.dasha_data:
            return None
        
        target_timestamp = target_date.timestamp()
        
        for period in self.dasha_data['periods']:
            if period.get('l') == level:
                start_date_str = period.get('start_date')
                end_date_str = period.get('end_date')
                
                if start_date_str and end_date_str:
                    try:
                        # Parse dates
                        start_date = self._parse_date_string(start_date_str)
                        end_date = self._parse_date_string(end_date_str)
                        
                        start_ts = start_date.timestamp()
                        end_ts = end_date.timestamp()
                        
                        # Check if target date is within this period
                        if start_ts <= target_timestamp < end_ts:
                            return {
                                'planet': period.get('p', 'Unknown'),
                                'start_date': start_date,
                                'end_date': end_date,
                                'level': level,
                                'period_data': period
                            }
                    except Exception as e:
                        print(f"Error parsing date for level {level}: {e}")
                        continue
        
        return None
    
    def _parse_date_string(self, date_str):
        """Parse date string in various formats"""
        # Try different formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d',
            '%d/%m/%Y %H:%M:%S',
            '%d/%m/%Y'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except:
                continue
        
        # If all formats fail, try to parse just the date part
        try:
            date_only = date_str.split(' ')[0]
            return datetime.strptime(date_only, '%Y-%m-%d')
        except:
            raise ValueError(f"Cannot parse date string: {date_str}")
    
    def get_dasha_sequence(self, time_window):
        """
        Get complete dasha sequence for the given time window
        
        Args:
            time_window: dict from parse_time_window
        
        Returns:
            dict with dasha sequence and matched rules for each level
        """
        if not time_window or not self.dasha_data:
            return {
                'error': 'No time window provided or dasha data not loaded',
                'dasha_sequence': None,
                'matched_rules': None
            }
        
        # Get nakshatra from chart metadata
        nakshatra = self.chart_metadata.get('nakshatra', 'Unknown')
        nakshatra_lower = nakshatra.lower()
        
        # Use start date for dasha calculation
        target_date = time_window['start_date']
        
        # Find dasha periods at each level
        dasha_sequence = {}
        matched_rules = {}
        rule_strings = {}
        levels = ['mahadasha', 'bhukti', 'pratyantar', 'sookshma', 'prana']
        
        for level in levels:
            period = self.find_dasha_period(target_date, level)
            if period:
                planet = period['planet']
                dasha_sequence[level] = planet
                
                # Build rule string for this level
                rule_string = f"{nakshatra} Nakshatra × {planet} {level.capitalize()}"
                rule_strings[level] = rule_string
                
                # Find matching rule for this level
                key = f"{nakshatra_lower}_{level}_{planet.lower()}"
                
                if key in self.dasha_rules:
                    matched_rules[level] = self.dasha_rules[key]
                else:
                    # Try more flexible matching
                    matched_rule = None
                    for rule_key, rule_data in self.dasha_rules.items():
                        rule_nakshatra = rule_data.get('nakshatra', '').lower()
                        rule_level = rule_data.get('level', '').lower()
                        rule_planet = rule_data.get('planet', '').lower()
                        
                        if (rule_nakshatra == nakshatra_lower and 
                            rule_level == level and
                            rule_planet == planet.lower()):
                            matched_rule = rule_data
                            break
                    
                    if not matched_rule:
                        # Try case-insensitive partial matching
                        for rule_key, rule_data in self.dasha_rules.items():
                            rule_text = rule_data.get('rule', '').lower()
                            search_pattern = f"{nakshatra_lower}.*{planet.lower()}.*{level}"
                            if re.search(search_pattern, rule_text, re.IGNORECASE):
                                matched_rule = rule_data
                                break
                    
                    matched_rules[level] = matched_rule
            else:
                dasha_sequence[level] = 'Unknown'
                rule_strings[level] = f"{nakshatra} Nakshatra × Unknown {level.capitalize()}"
                matched_rules[level] = None
        
        return {
            'dasha_sequence': dasha_sequence,
            'nakshatra': nakshatra,
            'rule_strings': rule_strings,
            'matched_rules': matched_rules,
            'target_date': target_date.strftime('%Y-%m-%d')
        }
    
    def get_dasha_analysis(self, time_window=None):
        """
        Main function to get dasha analysis
        
        Args:
            time_window: dict from app.py time_window detection
        
        Returns:
            dict with dasha analysis results
        """
        if not self.initialized or not self.load_success:
            return {
                'error': 'Dasha engine not initialized or failed to load',
                'dasha_loaded': False
            }
        
        # Parse time window if provided
        parsed_window = None
        if time_window:
            parsed_window = self.parse_time_window(time_window)
        
        # If no time window provided, use current date
        if not parsed_window:
            parsed_window = {
                'start_date': datetime.now(),
                'end_date': datetime.now(),
                'is_single_day': True
            }
        
        # Get dasha sequence
        dasha_result = self.get_dasha_sequence(parsed_window)
        
        if 'error' in dasha_result:
            return {
                'dasha_loaded': False,
                'error': dasha_result['error']
            }
        
        # Count matched rules
        matched_rules = dasha_result['matched_rules']
        matched_count = sum(1 for rule in matched_rules.values() if rule is not None)
        
        # Format response
        response = {
            'dasha_loaded': True,
            'nakshatra': dasha_result['nakshatra'],
            'target_date': dasha_result['target_date'],
            'dasha_sequence': dasha_result['dasha_sequence'],
            'rule_strings': dasha_result['rule_strings'],
            'rules_matched': matched_count
        }
        
        # Add matched rules by level
        if matched_count > 0:
            response['matched_rules_by_level'] = {}
            for level, rule in matched_rules.items():
                if rule:
                    response['matched_rules_by_level'][level] = {
                        'rule_id': rule.get('rule_id', 'N/A'),
                        'rule': rule.get('rule', ''),
                        'effect': rule.get('effect', ''),
                        'planet': rule.get('planet', ''),
                        'nakshatra': rule.get('nakshatra', '')
                    }
        
        # Add summary matched rule (use Mahadasha as primary)
        if 'mahadasha' in matched_rules and matched_rules['mahadasha']:
            mahadasha_rule = matched_rules['mahadasha']
            response['matched_rule'] = {
                'rule_id': mahadasha_rule.get('rule_id', 'N/A'),
                'rule': mahadasha_rule.get('rule', ''),
                'effect': mahadasha_rule.get('effect', ''),
                'planet': mahadasha_rule.get('planet', ''),
                'nakshatra': mahadasha_rule.get('nakshatra', ''),
                'level': 'mahadasha'
            }
        elif matched_count > 0:
            # Use the first matched rule found
            for level, rule in matched_rules.items():
                if rule:
                    response['matched_rule'] = {
                        'rule_id': rule.get('rule_id', 'N/A'),
                        'rule': rule.get('rule', ''),
                        'effect': rule.get('effect', ''),
                        'planet': rule.get('planet', ''),
                        'nakshatra': rule.get('nakshatra', ''),
                        'level': level
                    }
                    break
        else:
            response['matched_rule'] = None
        
        return response

# Global engine instance
dasha_engine = None

def init_dasha_engine():
    """Initialize the dasha engine (lazy loading)"""
    global dasha_engine
    try:
        dasha_engine = DashaEngine()
        success = dasha_engine.initialize()
        return success, "Dasha engine initialized successfully" if success else f"Dasha engine failed: {dasha_engine.error_message}"
    except Exception as e:
        return False, f"Error initializing Dasha engine: {str(e)}"

def get_dasha_analysis(time_window=None):
    """Get dasha analysis for the given time window"""
    global dasha_engine
    if dasha_engine is None:
        success, message = init_dasha_engine()
        if not success:
            return {
                'dasha_loaded': False,
                'error': message
            }
    
    return dasha_engine.get_dasha_analysis(time_window)

def get_dasha_formatted():
    """Get formatted dasha information for logging"""
    global dasha_engine
    if dasha_engine is None or not dasha_engine.initialized:
        return "Dasha engine not initialized"
    
    nakshatra = dasha_engine.chart_metadata.get('nakshatra', 'Unknown')
    return f"Nakshatra: {nakshatra}\nDasha rules loaded: {len(dasha_engine.dasha_rules)}"