from flask import Flask, request, jsonify, send_from_directory
import os
import json
from datetime import datetime, timedelta
import re
from pathlib import Path
import dateparser
from dotenv import load_dotenv
import sys
import traceback

# Add backend to path for importing engines
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import Rashi engine module (lazy loaded)
RASHI_ENGINE_AVAILABLE = True
rashi_engine = None
RASHI_ENGINE_INITIALIZED = False
rashi_engine_module = None

# Import Bhava engine module (lazy loaded)
BHAVA_ENGINE_AVAILABLE = True
bhava_engine = None
BHAVA_ENGINE_INITIALIZED = False
bhava_engine_module = None

# Import Bhava Bala engine module (lazy loaded)
BHAVA_BALA_ENGINE_AVAILABLE = True
bhava_bala_engine = None
BHAVA_BALA_ENGINE_INITIALIZED = False
bhava_bala_engine_module = None

# Import Varga engine module (lazy loaded)
VARGA_ENGINE_AVAILABLE = True
varga_engine = None
VARGA_ENGINE_INITIALIZED = False
varga_engine_module = None

# Import Dasha engine module (lazy loaded)
DASHA_ENGINE_AVAILABLE = True
dasha_engine = None
DASHA_ENGINE_INITIALIZED = False
dasha_engine_module = None

# Import Shadbala engine module (lazy loaded)
SHADBALA_ENGINE_AVAILABLE = True
shadbala_engine = None
SHADBALA_ENGINE_INITIALIZED = False
shadbala_engine_module = None

# Import Ashtakvarga engine module (lazy loaded)
ASHTAKVARGA_ENGINE_AVAILABLE = True
ashtakvarga_engine = None
ASHTAKVARGA_ENGINE_INITIALIZED = False
ashtakvarga_engine_module = None

# Import Groq client
GROQ_CLIENT_AVAILABLE = False
try:
    # Try to import groq_client
    try:
        import groq_client
        from groq_client import generate_astrological_response as groq_generate_response
        GROQ_CLIENT_AVAILABLE = True
        print("✓ Groq client module imported successfully")
    except ImportError as e:
        print(f"✗ Could not import groq_client: {e}")
        GROQ_CLIENT_AVAILABLE = False
    except Exception as e:
        print(f"✗ Error importing groq_client: {e}")
        GROQ_CLIENT_AVAILABLE = False
except Exception as e:
    print(f"✗ Error setting up Groq client: {e}")
    GROQ_CLIENT_AVAILABLE = False

# Load environment variables
load_dotenv()

# Create directories if they don't exist
Path("input").mkdir(exist_ok=True)
Path("log").mkdir(exist_ok=True)
Path("dataset").mkdir(exist_ok=True)

app = Flask(__name__)

# Load Varga mapping from dataset
VARGA_MAPPING = {}
VARGA_FILE = "dataset/Varga_Mapping.txt"

def load_varga_mapping():
    """Load Varga mapping from the dataset file"""
    try:
        with open(VARGA_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the Varga mapping
        for line in content.strip().split('\n'):
            if '-' in line and ':' in line:
                # Extract D-number and description
                parts = line.split(':')
                if len(parts) >= 2:
                    d_part = parts[0].strip()
                    desc = parts[1].strip()
                    
                    # Extract D-number
                    d_match = re.search(r'D-(\d+)', d_part)
                    if d_match:
                        d_num = int(d_match.group(1))
                        # Also extract keywords from description
                        keywords = []
                        if '(' in d_part:
                            name_part = d_part.split('(')[1].split(')')[0]
                            keywords.append(name_part.lower())
                        
                        # Add description keywords
                        desc_keywords = re.findall(r'[A-Za-z]+', desc.lower())
                        keywords.extend(desc_keywords)
                        
                        VARGA_MAPPING[d_num] = {
                            'name': d_part.split('(')[0].strip() if '(' in d_part else d_part.strip(),
                            'description': desc,
                            'keywords': list(set(keywords))  # Remove duplicates
                        }
        print(f"✓ Loaded {len(VARGA_MAPPING)} Varga mappings")
        return True
    except FileNotFoundError:
        print(f"✗ Error: {VARGA_FILE} not found. Varga mapping will be empty.")
        return False
    except Exception as e:
        print(f"✗ Error loading Varga mapping: {e}")
        return False

# Load Varga mapping at startup
if not load_varga_mapping():
    VARGA_MAPPING = {}

def lazy_load_rashi_engine():
    """Lazily load the Rashi engine"""
    global rashi_engine, RASHI_ENGINE_INITIALIZED, rashi_engine_module
    
    if RASHI_ENGINE_INITIALIZED:
        return True, "Rashi engine already initialized"
    
    try:
        # Import only when needed
        import rashi_engine as rashi_module
        from rashi_engine import init_rashi_engine, get_rashi_analysis
        
        rashi_engine_module = rashi_module
        
        # Initialize the engine
        success, message = init_rashi_engine()
        if success:
            rashi_engine = rashi_module.rashi_engine
            RASHI_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import rashi_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Rashi engine: {e}"

def lazy_load_bhava_engine():
    """Lazily load the Bhava engine"""
    global bhava_engine, BHAVA_ENGINE_INITIALIZED, bhava_engine_module
    
    if BHAVA_ENGINE_INITIALIZED:
        return True, "Bhava engine already initialized"
    
    try:
        # Import only when needed
        import bhava_engine as bhava_module
        from bhava_engine import init_bhava_engine, get_bhava_analysis
        
        bhava_engine_module = bhava_module
        
        # Initialize the engine
        success, message = init_bhava_engine()
        if success:
            bhava_engine = bhava_module.bhava_engine
            BHAVA_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import bhava_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Bhava engine: {e}"

def lazy_load_bhava_bala_engine():
    """Lazily load the Bhava Bala engine"""
    global bhava_bala_engine, BHAVA_BALA_ENGINE_INITIALIZED, bhava_bala_engine_module
    
    if BHAVA_BALA_ENGINE_INITIALIZED:
        return True, "Bhava Bala engine already initialized"
    
    try:
        # Import only when needed
        import bhava_bala_engine as bhava_bala_module
        from bhava_bala_engine import init_bhava_bala_engine, get_bhava_bala_analysis, get_bhava_bala_formatted
        
        bhava_bala_engine_module = bhava_bala_module
        
        # Initialize the engine
        success, message = init_bhava_bala_engine()
        if success:
            bhava_bala_engine = bhava_bala_module.bhava_bala_engine
            BHAVA_BALA_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import bhava_bala_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Bhava Bala engine: {e}"

def lazy_load_varga_engine():
    """Lazily load the Varga engine"""
    global varga_engine, VARGA_ENGINE_INITIALIZED, varga_engine_module
    
    if VARGA_ENGINE_INITIALIZED:
        return True, "Varga engine already initialized"
    
    try:
        # Import only when needed
        import varga_engine as varga_module
        from varga_engine import init_varga_engine, get_varga_analysis, get_varga_formatted, get_all_varga_status
        
        varga_engine_module = varga_module
        
        # Initialize the engine
        success, message = init_varga_engine()
        if success:
            varga_engine = varga_module.varga_engine
            VARGA_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import varga_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Varga engine: {e}"

def lazy_load_dasha_engine():
    """Lazily load the Dasha engine"""
    global dasha_engine, DASHA_ENGINE_INITIALIZED, dasha_engine_module
    
    if DASHA_ENGINE_INITIALIZED:
        return True, "Dasha engine already initialized"
    
    try:
        # Import only when needed
        import dasha_engine as dasha_module
        from dasha_engine import init_dasha_engine, get_dasha_analysis, get_dasha_formatted
        
        dasha_engine_module = dasha_module
        
        # Initialize the engine
        success, message = init_dasha_engine()
        if success:
            dasha_engine = dasha_module.dasha_engine
            DASHA_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import dasha_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Dasha engine: {e}"

def lazy_load_shadbala_engine():
    """Lazily load the Shadbala engine"""
    global shadbala_engine, SHADBALA_ENGINE_INITIALIZED, shadbala_engine_module
    
    if SHADBALA_ENGINE_INITIALIZED:
        return True, "Shadbala engine already initialized"
    
    try:
        # Import only when needed
        import shadbala_engine as shadbala_module
        from shadbala_engine import init_shadbala_engine, get_shadbala_analysis, get_shadbala_formatted
        
        shadbala_engine_module = shadbala_module
        
        # Initialize the engine
        success, message = init_shadbala_engine()
        if success:
            shadbala_engine = shadbala_module.shadbala_engine
            SHADBALA_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import shadbala_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Shadbala engine: {e}"

def lazy_load_ashtakvarga_engine():
    """Lazily load the Ashtakvarga engine"""
    global ashtakvarga_engine, ASHTAKVARGA_ENGINE_INITIALIZED, ashtakvarga_engine_module
    
    if ASHTAKVARGA_ENGINE_INITIALIZED:
        return True, "Ashtakvarga engine already initialized"
    
    try:
        # Import only when needed
        import ashtakvarga_engine as ashtakvarga_module
        from ashtakvarga_engine import init_ashtakvarga_engine, get_ashtakvarga_analysis, get_ashtakvarga_formatted
        
        ashtakvarga_engine_module = ashtakvarga_module
        
        # Initialize the engine
        success, message = init_ashtakvarga_engine()
        if success:
            ashtakvarga_engine = ashtakvarga_module.ashtakvarga_engine
            ASHTAKVARGA_ENGINE_INITIALIZED = True
            return True, message
        else:
            return False, message
    except ImportError as e:
        return False, f"Could not import ashtakvarga_engine: {e}"
    except Exception as e:
        return False, f"Error initializing Ashtakvarga engine: {e}"

def create_session_logs(session_id):
    """Create log files for a new session"""
    session_folder = Path(f"log/{session_id}")
    session_folder.mkdir(exist_ok=True)
    
    # Create log files
    chatbot_log = session_folder / "Chatbot_log.txt"
    rule_log = session_folder / "Rule_log.txt"
    
    # Write initial logs with UTF-8 encoding
    with open(chatbot_log, 'w', encoding='utf-8') as f:
        f.write(f"=== ASTRO CHATBOT SESSION LOG ===\n")
        f.write(f"Session ID: {session_id}\n")
        f.write(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 50 + "\n\n")
    
    with open(rule_log, 'w', encoding='utf-8') as f:
        f.write(f"=== RULE ENGINE LOG ===\n")
        f.write(f"Session ID: {session_id}\n")
        f.write(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 50 + "\n\n")
    
    return session_folder

def log_chatbot(session_id, message, role="User"):
    """Log a message to the chatbot log"""
    try:
        log_file = Path(f"log/{session_id}/Chatbot_log.txt")
        if log_file.exists():
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] {role}: {message}\n")
    except Exception as e:
        print(f"Error logging to chatbot log: {e}")

def log_rule(session_id, message):
    """Log a message to the rule engine log"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists():
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] {message}\n")
    except Exception as e:
        print(f"Error logging to rule log: {e}")

def log_rule_details(session_id, rule_data, engine_type="Rashi"):
    """Log detailed rule information to the rule engine log"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists() and rule_data:
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                rule_id = rule_data.get('rule_id') or rule_data.get('id', 'N/A')
                rule_text = rule_data.get('rule', 'N/A')
                effect = rule_data.get('effect', 'No effect specified')
                
                f.write(f"[{timestamp}] {engine_type} Rule Matched:\n")
                f.write(f"  Rule ID: {rule_id}\n")
                f.write(f"  Rule: {rule_text}\n")
                f.write(f"  Effect: {effect}\n")
                f.write(f"  {'-'*40}\n")
    except Exception as e:
        print(f"Error logging rule details: {e}")

def log_bhava_bala(session_id, bhava_bala_analysis):
    """Log bhava bala information to the rule engine log"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists() and bhava_bala_analysis and 'bhavas_loaded' in bhava_bala_analysis:
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                f.write(f"[{timestamp}] BHAVA BALA ANALYSIS:\n")
                
                # Get formatted bhava bala
                formatted_bhavas = bhava_bala_analysis.get('formatted_bhavas', 'No formatted bhavas available')
                f.write("Bhava Bala (Bhava : Lord : Lord Strength):\n")
                f.write(formatted_bhavas + "\n")
                
                # Add strength summary if available
                if 'strength_summary' in bhava_bala_analysis:
                    strength_summary = bhava_bala_analysis['strength_summary']
                    f.write(f"\nBhava Strength Summary:\n")
                    f.write(f"  Strong Bhavas: {strength_summary.get('strong', [])} ({strength_summary.get('strong_count', 0)} total)\n")
                    f.write(f"  Moderate Bhavas: {strength_summary.get('moderate', [])} ({strength_summary.get('moderate_count', 0)} total)\n")
                    f.write(f"  Weak Bhavas: {strength_summary.get('weak', [])} ({strength_summary.get('weak_count', 0)} total)\n")
                    if strength_summary.get('unknown_count', 0) > 0:
                        f.write(f"  Unknown Strength: {strength_summary.get('unknown', [])} ({strength_summary.get('unknown_count', 0)} total)\n")
                
                f.write(f"{'-'*50}\n")
    except Exception as e:
        print(f"Error logging bhava bala: {e}")

def log_varga_analysis(session_id, varga_analysis):
    """Log varga analysis information to the rule engine log"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists() and varga_analysis:
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                if 'error' in varga_analysis:
                    f.write(f"[{timestamp}] VARGA ANALYSIS ERROR: {varga_analysis['error']}\n")
                elif 'chart_loaded' in varga_analysis and varga_analysis['chart_loaded']:
                    f.write(f"[{timestamp}] VARGA CHART ANALYSIS:\n")
                    f.write(f"  Chart: D-{varga_analysis.get('d_number', 'Unknown')} ({varga_analysis.get('chart_name', 'Unknown')})\n")
                    f.write(f"  Planets: {varga_analysis.get('planets_count', 0)}\n")
                    f.write(f"  Rules Available: {varga_analysis.get('rules_count', 0)}\n")
                    f.write(f"  Matched Rules: {varga_analysis.get('matched_rules_count', 0)}\n")
                    
                    # Log matched rules
                    matched_rules = varga_analysis.get('matched_rules', [])
                    if matched_rules:
                        f.write(f"\n  MATCHED VARGA RULES:\n")
                        for rule in matched_rules:
                            f.write(f"    Rule ID: {rule.get('rule_id', 'N/A')}\n")
                            f.write(f"    Rule: {rule.get('rule', 'N/A')}\n")
                            f.write(f"    Effect Preview: {rule.get('effect', 'No effect specified')[:100]}...\n")
                            f.write(f"    {'-'*30}\n")
                    
                    # Log formatted planets
                    formatted_planets = varga_analysis.get('formatted_planets', [])
                    if formatted_planets:
                        f.write(f"\n  PLANET PLACEMENTS:\n")
                        for planet in formatted_planets:
                            f.write(f"    {planet}\n")
                
                f.write(f"{'-'*50}\n")
    except Exception as e:
        print(f"Error logging varga analysis: {e}")

def log_dasha_analysis(session_id, dasha_analysis):
    """Log dasha analysis information to the rule engine log"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists() and dasha_analysis:
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                if 'error' in dasha_analysis:
                    f.write(f"[{timestamp}] DASHA ANALYSIS ERROR: {dasha_analysis['error']}\n")
                elif dasha_analysis.get('dasha_loaded'):
                    f.write(f"[{timestamp}] DASHA ANALYSIS:\n")
                    f.write(f"  Nakshatra: {dasha_analysis.get('nakshatra', 'Unknown')}\n")
                    f.write(f"  Target Date: {dasha_analysis.get('target_date', 'Unknown')}\n")
                    
                    dasha_sequence = dasha_analysis.get('dasha_sequence', {})
                    if dasha_sequence:
                        f.write(f"  Dasha Sequence:\n")
                        f.write(f"    - Mahadasha: {dasha_sequence.get('mahadasha', 'Unknown')}\n")
                        f.write(f"    - Bhukti: {dasha_sequence.get('bhukti', 'Unknown')}\n")
                        f.write(f"    - Pratyantar: {dasha_sequence.get('pratyantar', 'Unknown')}\n")
                        f.write(f"    - Sookshma: {dasha_sequence.get('sookshma', 'Unknown')}\n")
                        f.write(f"    - Prana: {dasha_sequence.get('prana', 'Unknown')}\n")
                    
                    rule_strings = dasha_analysis.get('rule_strings', {})
                    if rule_strings:
                        f.write(f"  Rule Strings by Level:\n")
                        for level, rule_str in rule_strings.items():
                            f.write(f"    - {level.capitalize()}: {rule_str}\n")
                    
                    f.write(f"  Total Rules Matched: {dasha_analysis.get('rules_matched', 0)}\n")
                    
                    # Log matched rules by level
                    matched_rules_by_level = dasha_analysis.get('matched_rules_by_level', {})
                    if matched_rules_by_level:
                        f.write(f"\n  MATCHED DASHA RULES BY LEVEL:\n")
                        for level, rule_data in matched_rules_by_level.items():
                            f.write(f"    {level.capitalize()}:\n")
                            f.write(f"      Rule ID: {rule_data.get('rule_id', 'N/A')}\n")
                            f.write(f"      Rule: {rule_data.get('rule', 'N/A')}\n")
                            f.write(f"      Effect: {rule_data.get('effect', 'No effect specified')}\n")
                            f.write(f"      {'-'*30}\n")
                    
                    # Log primary matched rule
                    matched_rule = dasha_analysis.get('matched_rule')
                    if matched_rule:
                        f.write(f"\n  PRIMARY DASHA RULE ({matched_rule.get('level', 'unknown').capitalize()}):\n")
                        f.write(f"    Rule ID: {matched_rule.get('rule_id', 'N/A')}\n")
                        f.write(f"    Rule: {matched_rule.get('rule', 'N/A')}\n")
                        f.write(f"    Effect: {matched_rule.get('effect', 'No effect specified')}\n")
                    
                    f.write(f"{'-'*50}\n")
    except Exception as e:
        print(f"Error logging dasha analysis: {e}")

def log_shadbala_analysis(session_id, shadbala_analysis):
    """Log shadbala analysis information to the rule engine log"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists() and shadbala_analysis:
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                if 'error' in shadbala_analysis:
                    f.write(f"[{timestamp}] SHADBALA ANALYSIS ERROR: {shadbala_analysis['error']}\n")
                elif shadbala_analysis.get('shadbala_loaded'):
                    f.write(f"[{timestamp}] SHADBALA ANALYSIS:\n")
                    f.write(f"  Planets Analyzed: {shadbala_analysis.get('planets_count', 0)}\n")
                    f.write(f"  Matched Rules: {shadbala_analysis.get('matched_rules_count', 0)}\n")
                    
                    # Log summary
                    summary = shadbala_analysis.get('summary', {})
                    if summary:
                        f.write(f"  Summary:\n")
                        f.write(f"    - Calculation Method: {summary.get('calculation_method', 'Unknown')}\n")
                        f.write(f"    - Average Shadbala: {summary.get('average_shadbala', 0):.2f}\n")
                        f.write(f"    - Total Shadbala: {summary.get('total_shadbala', 0):.2f}\n")
                        f.write(f"    - Planets: {', '.join(summary.get('planets_analyzed', []))}\n")
                    
                    # Log planet strengths
                    analysis_results = shadbala_analysis.get('analysis_results', [])
                    if analysis_results:
                        f.write(f"\n  PLANET STRENGTHS (Rupas):\n")
                        for planet_data in analysis_results:
                            f.write(f"    {planet_data['planet']}: {planet_data['rupa']:.2f} ({planet_data['strength_label']}) - Range: {planet_data['range']}\n")
                    
                    # Log matched rules
                    matched_rules = shadbala_analysis.get('matched_rules', [])
                    if matched_rules:
                        f.write(f"\n  MATCHED SHADBALA RULES:\n")
                        for rule in matched_rules:
                            f.write(f"    Rule ID: {rule.get('id', rule.get('rule_id', 'N/A'))}\n")
                            f.write(f"    Rule: {rule.get('rule', 'N/A')}\n")
                            f.write(f"    Effect: {rule.get('effect', 'No effect specified')}\n")
                            f.write(f"    {'-'*30}\n")
                    
                    f.write(f"{'-'*50}\n")
    except Exception as e:
        print(f"Error logging shadbala analysis: {e}")

def log_ashtakvarga_analysis(session_id, ashtakvarga_analysis):
    """Log Ashtakvarga analysis information to the rule engine log - ONLY PLANETARY STRENGTHS"""
    try:
        log_file = Path(f"log/{session_id}/Rule_log.txt")
        if log_file.exists() and ashtakvarga_analysis:
            with open(log_file, 'a', encoding='utf-8') as f:
                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                if 'error' in ashtakvarga_analysis:
                    f.write(f"[{timestamp}] ASHTAKVARGA ANALYSIS ERROR: {ashtakvarga_analysis['error']}\n")
                elif ashtakvarga_analysis.get('ashtakvarga_loaded'):
                    f.write(f"[{timestamp}] ASHTAKVARGA ANALYSIS:\n")
                    f.write(f"  Planets Analyzed: {ashtakvarga_analysis.get('planets_count', 0)}\n")
                    
                    # Log ONLY planetary strengths
                    planetary_strengths = ashtakvarga_analysis.get('planetary_strengths', {})
                    if planetary_strengths:
                        f.write(f"\n  PLANETARY STRENGTHS (Planet : Strength):\n")
                        for planet, strength in sorted(planetary_strengths.items()):
                            f.write(f"    {planet}: {strength}\n")
                
                f.write(f"{'-'*50}\n")
    except Exception as e:
        print(f"Error logging ashtakvarga analysis: {e}")

def remove_duplicate_rules(rules):
    """Remove duplicate rules from a list based on rule text and planet placement"""
    if not rules:
        return []
    
    seen_rules = set()
    unique_rules = []
    
    for rule in rules:
        rule_text = rule.get('rule', '')
        rule_id = rule.get('rule_id') or rule.get('id', '')
        
        # Create a unique key based on rule text and planet information
        # Extract planet and house from rule text for better deduplication
        rule_key = rule_text
        
        # Try to extract planet and house for more precise deduplication
        planet_match = re.search(r'(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu|Ascendant)', rule_text)
        house_match = re.search(r'in (\d+)(?:st|nd|rd|th)?', rule_text)
        
        if planet_match and house_match:
            planet = planet_match.group(1)
            house = house_match.group(1)
            rule_key = f"{planet}_in_{house}"
        elif rule_id:
            rule_key = rule_id
        
        if rule_key not in seen_rules:
            seen_rules.add(rule_key)
            unique_rules.append(rule)
    
    return unique_rules

def deduplicate_analysis(analysis):
    """Remove duplicate rules from analysis and update counts"""
    if not analysis:
        return analysis
    
    if 'matched_rules' in analysis and analysis['matched_rules']:
        original_count = len(analysis['matched_rules'])
        analysis['matched_rules'] = remove_duplicate_rules(analysis['matched_rules'])
        analysis['matched_rules_count'] = len(analysis['matched_rules'])
        
        # Also update domain_relevant_count if it exists
        if 'domain_relevant_count' in analysis:
            # Recalculate based on unique rules
            analysis['domain_relevant_count'] = len([r for r in analysis['matched_rules'] 
                                                    if r.get('is_domain_relevant', False)])
    
    return analysis

def collect_all_analysis_data(question, domain, time_window, rashi_analysis, bhava_analysis, bhava_bala_analysis, 
                             varga_analysis, dasha_analysis, shadbala_analysis, ashtakvarga_analysis, session_id):
    """Collect all analysis data into a structured format for Groq"""
    
    # Deduplicate all analyses before collecting
    rashi_analysis = deduplicate_analysis(rashi_analysis)
    bhava_analysis = deduplicate_analysis(bhava_analysis)
    varga_analysis = deduplicate_analysis(varga_analysis)
    shadbala_analysis = deduplicate_analysis(shadbala_analysis)
    
    analysis_data = {
        "question": question,
        "session_id": session_id,
        "timestamp": datetime.now().isoformat(),
        "domain": domain,
        "time_window": time_window,
        "analyses": {}
    }
    
    # Collect Rashi analysis
    if rashi_analysis and 'chart_loaded' in rashi_analysis and rashi_analysis['chart_loaded']:
        analysis_data["analyses"]["rashi"] = {
            "status": "available",
            "rules_loaded": rashi_analysis.get('rules_loaded', 0),
            "total_placements": rashi_analysis.get('total_placements', 0),
            "matched_rules_count": rashi_analysis.get('matched_rules_count', 0),
            "domain_relevant_count": rashi_analysis.get('domain_relevant_count', 0),
            "matched_rules": rashi_analysis.get('matched_rules', [])
        }
        if 'chart_summary' in rashi_analysis:
            analysis_data["analyses"]["rashi"]["chart_summary"] = rashi_analysis['chart_summary']
    elif rashi_analysis and 'error' in rashi_analysis:
        analysis_data["analyses"]["rashi"] = {
            "status": "error",
            "error": rashi_analysis['error']
        }
    else:
        analysis_data["analyses"]["rashi"] = {
            "status": "not_available",
            "message": "Rashi analysis not available"
        }
    
    # Collect Bhava analysis
    if bhava_analysis and 'chart_loaded' in bhava_analysis and bhava_analysis['chart_loaded']:
        analysis_data["analyses"]["bhava"] = {
            "status": "available",
            "rules_loaded": bhava_analysis.get('rules_loaded', 0),
            "total_placements": bhava_analysis.get('total_placements', 0),
            "matched_rules_count": bhava_analysis.get('matched_rules_count', 0),
            "domain_relevant_count": bhava_analysis.get('domain_relevant_count', 0),
            "matched_rules": bhava_analysis.get('matched_rules', [])
        }
        if 'chart_summary' in bhava_analysis:
            analysis_data["analyses"]["bhava"]["chart_summary"] = bhava_analysis['chart_summary']
    elif bhava_analysis and 'error' in bhava_analysis:
        analysis_data["analyses"]["bhava"] = {
            "status": "error",
            "error": bhava_analysis['error']
        }
    else:
        analysis_data["analyses"]["bhava"] = {
            "status": "not_available",
            "message": "Bhava analysis not available"
        }
    
    # Collect Bhava Bala analysis
    if bhava_bala_analysis and 'bhavas_loaded' in bhava_bala_analysis:
        analysis_data["analyses"]["bhava_bala"] = {
            "status": "available",
            "bhavas_loaded": bhava_bala_analysis['bhavas_loaded'],
            "strength_summary": bhava_bala_analysis.get('strength_summary', {})
        }
        if 'formatted_bhavas' in bhava_bala_analysis:
            analysis_data["analyses"]["bhava_bala"]["formatted_bhavas"] = bhava_bala_analysis['formatted_bhavas']
    elif bhava_bala_analysis and 'error' in bhava_bala_analysis:
        analysis_data["analyses"]["bhava_bala"] = {
            "status": "error",
            "error": bhava_bala_analysis['error']
        }
    else:
        analysis_data["analyses"]["bhava_bala"] = {
            "status": "not_available",
            "message": "Bhava Bala analysis not available"
        }
    
    # Collect Varga analysis
    if varga_analysis and 'chart_loaded' in varga_analysis and varga_analysis['chart_loaded']:
        analysis_data["analyses"]["varga"] = {
            "status": "available",
            "d_number": varga_analysis.get('d_number'),
            "chart_name": varga_analysis.get('chart_name'),
            "planets_count": varga_analysis.get('planets_count', 0),
            "rules_count": varga_analysis.get('rules_count', 0),
            "matched_rules_count": varga_analysis.get('matched_rules_count', 0),
            "matched_rules": varga_analysis.get('matched_rules', []),
            "formatted_planets": varga_analysis.get('formatted_planets', [])
        }
    elif varga_analysis and 'error' in varga_analysis:
        analysis_data["analyses"]["varga"] = {
            "status": "error",
            "error": varga_analysis['error']
        }
    else:
        analysis_data["analyses"]["varga"] = {
            "status": "not_available",
            "message": "Varga analysis not available"
        }
    
    # Collect Dasha analysis
    if dasha_analysis and dasha_analysis.get('dasha_loaded'):
        analysis_data["analyses"]["dasha"] = {
            "status": "available",
            "nakshatra": dasha_analysis.get('nakshatra'),
            "target_date": dasha_analysis.get('target_date'),
            "rules_matched": dasha_analysis.get('rules_matched', 0),
            "dasha_sequence": dasha_analysis.get('dasha_sequence', {}),
            "rule_strings": dasha_analysis.get('rule_strings', {}),
            "matched_rules_by_level": dasha_analysis.get('matched_rules_by_level', {}),
            "matched_rule": dasha_analysis.get('matched_rule')
        }
    elif dasha_analysis and 'error' in dasha_analysis:
        analysis_data["analyses"]["dasha"] = {
            "status": "error",
            "error": dasha_analysis['error']
        }
    else:
        analysis_data["analyses"]["dasha"] = {
            "status": "not_available",
            "message": "Dasha analysis not available"
        }
    
    # Collect Shadbala analysis
    if shadbala_analysis and shadbala_analysis.get('shadbala_loaded'):
        analysis_data["analyses"]["shadbala"] = {
            "status": "available",
            "planets_count": shadbala_analysis.get('planets_count', 0),
            "matched_rules_count": shadbala_analysis.get('matched_rules_count', 0),
            "analysis_results": shadbala_analysis.get('analysis_results', []),
            "matched_rules": shadbala_analysis.get('matched_rules', []),
            "summary": shadbala_analysis.get('summary', {})
        }
    elif shadbala_analysis and 'error' in shadbala_analysis:
        analysis_data["analyses"]["shadbala"] = {
            "status": "error",
            "error": shadbala_analysis['error']
        }
    else:
        analysis_data["analyses"]["shadbala"] = {
            "status": "not_available",
            "message": "Shadbala analysis not available"
        }
    
    # Collect Ashtakvarga analysis
    if ashtakvarga_analysis and ashtakvarga_analysis.get('ashtakvarga_loaded'):
        analysis_data["analyses"]["ashtakvarga"] = {
            "status": "available",
            "planets_count": ashtakvarga_analysis.get('planets_count', 0),
            "planetary_strengths": ashtakvarga_analysis.get('planetary_strengths', {}),
            "summary": ashtakvarga_analysis.get('summary', {})
        }
    elif ashtakvarga_analysis and 'error' in ashtakvarga_analysis:
        analysis_data["analyses"]["ashtakvarga"] = {
            "status": "error",
            "error": ashtakvarga_analysis['error']
        }
    else:
        analysis_data["analyses"]["ashtakvarga"] = {
            "status": "not_available",
            "message": "Ashtakvarga analysis not available"
        }
    
    return analysis_data

def create_astrologer_response(analysis_data, domain, time_window):
    """Create astrologer version response showing all unique rules without truncation"""
    
    response_parts = []
    response_parts.append("🔮 **ASTROLOGER VERSION - RULES ANALYSIS** 🔮")
    response_parts.append("=" * 60)
    
    # Add question context
    response_parts.append(f"\n**QUESTION:** {analysis_data.get('question', 'N/A')}")
    if domain:
        response_parts.append(f"**DOMAIN:** {domain}")
    if time_window:
        response_parts.append(f"**TIME WINDOW:** {time_window}")
    
    response_parts.append("\n" + "=" * 60)
    
    analyses = analysis_data.get('analyses', {})
    
    # Birth Chart (Rashi) Rules - SHOW ALL UNIQUE RULES
    rashi = analyses.get('rashi', {})
    if rashi.get('status') == 'available' and rashi.get('matched_rules'):
        unique_rashi_rules = remove_duplicate_rules(rashi['matched_rules'])
        response_parts.append(f"\n**📍 BIRTH CHART (D1) - {len(unique_rashi_rules)} UNIQUE RULES INVOLVED:**")
        response_parts.append("-" * 40)
        for i, rule in enumerate(unique_rashi_rules, 1):
            rule_text = rule.get('rule', 'N/A')
            response_parts.append(f"{i}. {rule_text}")
    
    # Bhava Chart Rules - SHOW ALL UNIQUE RULES
    bhava = analyses.get('bhava', {})
    if bhava.get('status') == 'available' and bhava.get('matched_rules'):
        unique_bhava_rules = remove_duplicate_rules(bhava['matched_rules'])
        response_parts.append(f"\n**🏠 BHAVA CHALIT CHART - {len(unique_bhava_rules)} UNIQUE RULES INVOLVED:**")
        response_parts.append("-" * 40)
        for i, rule in enumerate(unique_bhava_rules, 1):
            rule_text = rule.get('rule', 'N/A')
            response_parts.append(f"{i}. {rule_text}")
    
    # Varga Chart Rules - SHOW ALL UNIQUE RULES
    varga = analyses.get('varga', {})
    if varga.get('status') == 'available' and varga.get('matched_rules'):
        unique_varga_rules = remove_duplicate_rules(varga['matched_rules'])
        chart_name = varga.get('chart_name', f"D-{varga.get('d_number', '?')}")
        response_parts.append(f"\n**📊 {chart_name.upper()} CHART - {len(unique_varga_rules)} UNIQUE RULES INVOLVED:**")
        response_parts.append("-" * 40)
        for i, rule in enumerate(unique_varga_rules, 1):
            rule_text = rule.get('rule', 'N/A')
            response_parts.append(f"{i}. {rule_text}")
    
    # Dasha Rules
    dasha = analyses.get('dasha', {})
    if dasha.get('status') == 'available':
        response_parts.append("\n**⏰ DASHA ANALYSIS - RULES INVOLVED:**")
        response_parts.append("-" * 40)
        
        # Check matched_rules_by_level first
        matched_rules_by_level = dasha.get('matched_rules_by_level', {})
        if matched_rules_by_level:
            for level, rule_data in matched_rules_by_level.items():
                if rule_data.get('rule'):
                    response_parts.append(f"{level.upper()}: {rule_data.get('rule')}")
        
        # Check matched_rule
        elif dasha.get('matched_rule'):
            rule_data = dasha['matched_rule']
            if rule_data.get('rule'):
                response_parts.append(f"{rule_data.get('level', 'Dasha').upper()}: {rule_data.get('rule')}")
    
    # Shadbala Rules - SHOW ALL UNIQUE RULES
    shadbala = analyses.get('shadbala', {})
    if shadbala.get('status') == 'available' and shadbala.get('matched_rules'):
        unique_shadbala_rules = remove_duplicate_rules(shadbala['matched_rules'])
        response_parts.append(f"\n**⚖️ SHADBALA ANALYSIS - {len(unique_shadbala_rules)} UNIQUE RULES INVOLVED:**")
        response_parts.append("-" * 40)
        for i, rule in enumerate(unique_shadbala_rules, 1):
            rule_text = rule.get('rule', 'N/A')
            response_parts.append(f"{i}. {rule_text}")
    
    # Bhava Bala Analysis (no rules, just strength summary)
    bhava_bala = analyses.get('bhava_bala', {})
    if bhava_bala.get('status') == 'available':
        response_parts.append("\n**🏛️ BHAVA BALA ANALYSIS:**")
        response_parts.append("-" * 40)
        strength_summary = bhava_bala.get('strength_summary', {})
        if strength_summary:
            response_parts.append(f"Strong Bhavas: {', '.join(map(str, strength_summary.get('strong', [])))}")
            response_parts.append(f"Moderate Bhavas: {', '.join(map(str, strength_summary.get('moderate', [])))}")
            response_parts.append(f"Weak Bhavas: {', '.join(map(str, strength_summary.get('weak', [])))}")
    
    # Ashtakvarga Analysis
    ashtakvarga = analyses.get('ashtakvarga', {})
    if ashtakvarga.get('status') == 'available':
        response_parts.append("\n**✨ ASHTAKVARGA ANALYSIS:**")
        response_parts.append("-" * 40)
        planetary_strengths = ashtakvarga.get('planetary_strengths', {})
        if planetary_strengths:
            for planet, strength in sorted(planetary_strengths.items()):
                response_parts.append(f"{planet}: {strength}")
    
    # Summary
    response_parts.append("\n" + "=" * 60)
    response_parts.append("\n**📋 ANALYSIS SUMMARY:**")
    
    total_unique_rules = 0
    
    if rashi.get('matched_rules'):
        unique_rashi = remove_duplicate_rules(rashi['matched_rules'])
        total_unique_rules += len(unique_rashi)
        response_parts.append(f"• Birth Chart Rules: {len(unique_rashi)} unique (from {len(rashi['matched_rules'])} total)")
    
    if bhava.get('matched_rules'):
        unique_bhava = remove_duplicate_rules(bhava['matched_rules'])
        total_unique_rules += len(unique_bhava)
        response_parts.append(f"• Bhava Chart Rules: {len(unique_bhava)} unique (from {len(bhava['matched_rules'])} total)")
    
    if varga.get('matched_rules'):
        unique_varga = remove_duplicate_rules(varga['matched_rules'])
        total_unique_rules += len(unique_varga)
        response_parts.append(f"• Varga Chart Rules: {len(unique_varga)} unique (from {len(varga['matched_rules'])} total)")
    
    if shadbala.get('matched_rules'):
        unique_shadbala = remove_duplicate_rules(shadbala['matched_rules'])
        total_unique_rules += len(unique_shadbala)
        response_parts.append(f"• Shadbala Rules: {len(unique_shadbala)} unique (from {len(shadbala['matched_rules'])} total)")
    
    dasha_rules_count = 0
    if dasha.get('matched_rules_by_level'):
        dasha_rules_count = len(dasha['matched_rules_by_level'])
    elif dasha.get('matched_rule'):
        dasha_rules_count = 1
    if dasha_rules_count > 0:
        total_unique_rules += dasha_rules_count
        response_parts.append(f"• Dasha Rules: {dasha_rules_count}")
    
    response_parts.append(f"\n**TOTAL UNIQUE RULES ANALYZED: {total_unique_rules}**")
    
    response_parts.append("\n" + "=" * 60)
    response_parts.append("\n**Note for Astrologers:**")
    response_parts.append("This view shows all unique astrological rules involved in the analysis.")
    response_parts.append("Duplicate rules have been removed for clarity. Rule IDs and effects are available in the logs.")
    
    return "\n".join(response_parts)

@app.route('/')
def index():
    """Serve the frontend HTML file"""
    return send_from_directory('../frontend', 'index.html')

@app.route('/initialize_session', methods=['GET'])
def initialize_session():
    """Initialize a new session"""
    try:
        session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        create_session_logs(session_id)
        
        # Log session start
        log_chatbot(session_id, "Session started", "System")
        log_rule(session_id, "Session initialized")
        
        return jsonify({
            'session_id': session_id,
            'status': 'success',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    try:
        data = request.json
        if not data:
            return jsonify({
                'response': 'No data received',
                'status': 'error'
            }), 400
            
        question = data.get('message', '')
        session_id = data.get('session_id', '')
        version = data.get('version', 'user')  # 'user' or 'astrologer'
        
        if not question:
            return jsonify({
                'response': 'No question provided',
                'status': 'error'
            }), 400
        
        if not session_id:
            # Create a new session if none provided
            session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
            create_session_logs(session_id)
        
        # Log user message
        log_chatbot(session_id, f"[{version.upper()} VERSION] {question}", "User")
        
        # Step 1: Domain mapping
        domain, domain_log = detect_domain(question)
        log_rule(session_id, domain_log)
        
        # Step 2: Time window detection
        time_window, time_log = detect_time_window(question)
        log_rule(session_id, time_log)
        
        # Format time window for Dasha engine
        time_window_for_dasha = None
        if time_window:
            if time_window['window_type'] == 'specific_date' and time_window['start_date']:
                time_window_for_dasha = {
                    'day': time_window['start_date'].strftime('%Y-%m-%d')
                }
            elif time_window['start_date'] and time_window['end_date']:
                time_window_for_dasha = {
                    'start_date': time_window['start_date'].strftime('%Y-%m-%d'),
                    'end_date': time_window['end_date'].strftime('%Y-%m-%d')
                }
        
        # Step 3: Rashi chart analysis (lazy loaded)
        rashi_analysis = None
        if RASHI_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Rashi engine...")
                success, message = lazy_load_rashi_engine()
                if success:
                    log_rule(session_id, f"Rashi engine loaded: {message}")
                    rashi_analysis = rashi_engine_module.get_rashi_analysis(domain)
                    if rashi_analysis and 'matched_rules' in rashi_analysis:
                        # Remove duplicates
                        original_count = len(rashi_analysis.get('matched_rules', []))
                        rashi_analysis = deduplicate_analysis(rashi_analysis)
                        new_count = len(rashi_analysis.get('matched_rules', []))
                        
                        log_rule(session_id, f"Rashi chart analysis completed: {new_count} unique rules matched (from {original_count} total)")
                        
                        # Log each unique matched rule with full details
                        if rashi_analysis.get('matched_rules'):
                            for rule in rashi_analysis['matched_rules']:
                                log_rule_details(session_id, rule, "Rashi")
                            
                    else:
                        log_rule(session_id, "Rashi chart analysis completed but no rules matched")
                else:
                    log_rule(session_id, f"Rashi engine failed to load: {message}")
                    rashi_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Rashi engine error: {str(e)}"
                log_rule(session_id, error_msg)
                rashi_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Rashi engine not available")
        
        # Step 4: Bhava chart analysis (lazy loaded)
        bhava_analysis = None
        if BHAVA_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Bhava engine...")
                success, message = lazy_load_bhava_engine()
                if success:
                    log_rule(session_id, f"Bhava engine loaded: {message}")
                    bhava_analysis = bhava_engine_module.get_bhava_analysis(domain)
                    if bhava_analysis and 'matched_rules' in bhava_analysis:
                        # Remove duplicates
                        original_count = len(bhava_analysis.get('matched_rules', []))
                        bhava_analysis = deduplicate_analysis(bhava_analysis)
                        new_count = len(bhava_analysis.get('matched_rules', []))
                        
                        log_rule(session_id, f"Bhava chart analysis completed: {new_count} unique rules matched (from {original_count} total)")
                        
                        # Log each unique matched rule with full details
                        if bhava_analysis.get('matched_rules'):
                            for rule in bhava_analysis['matched_rules']:
                                log_rule_details(session_id, rule, "Bhava")
                            
                    else:
                        log_rule(session_id, "Bhava chart analysis completed but no rules matched")
                else:
                    log_rule(session_id, f"Bhava engine failed to load: {message}")
                    bhava_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Bhava engine error: {str(e)}"
                log_rule(session_id, error_msg)
                bhava_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Bhava engine not available")
        
        # Step 5: Bhava Bala analysis (lazy loaded)
        bhava_bala_analysis = None
        if BHAVA_BALA_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Bhava Bala engine...")
                success, message = lazy_load_bhava_bala_engine()
                if success:
                    log_rule(session_id, f"Bhava Bala engine loaded: {message}")
                    bhava_bala_analysis = bhava_bala_engine_module.get_bhava_bala_analysis(domain)
                    
                    # Log bhava bala to Rule_log.txt
                    log_bhava_bala(session_id, bhava_bala_analysis)
                    
                    if bhava_bala_analysis and 'bhavas_loaded' in bhava_bala_analysis:
                        log_rule(session_id, f"Bhava Bala analysis completed: {bhava_bala_analysis['bhavas_loaded']} bhavas loaded")
                        
                else:
                    log_rule(session_id, f"Bhava Bala engine failed to load: {message}")
                    bhava_bala_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Bhava Bala engine error: {str(e)}"
                log_rule(session_id, error_msg)
                bhava_bala_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Bhava Bala engine not available")
        
        # Step 6: Varga chart analysis (lazy loaded)
        varga_analysis = None
        if VARGA_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Varga engine...")
                success, message = lazy_load_varga_engine()
                if success:
                    log_rule(session_id, f"Varga engine loaded: {message}")
                    
                    # Get domain string for varga analysis
                    varga_domain = None
                    if domain:
                        # Extract D number from domain string
                        d_match = re.search(r'D-(\d+)', domain)
                        if d_match:
                            d_num = int(d_match.group(1))
                            varga_domain = f"D-{d_num}"
                    
                    varga_analysis = varga_engine_module.get_varga_analysis(varga_domain)
                    
                    # Log varga analysis to Rule_log.txt
                    log_varga_analysis(session_id, varga_analysis)
                    
                    if varga_analysis and 'chart_loaded' in varga_analysis and varga_analysis['chart_loaded']:
                        # Remove duplicates
                        original_count = len(varga_analysis.get('matched_rules', []))
                        varga_analysis = deduplicate_analysis(varga_analysis)
                        new_count = len(varga_analysis.get('matched_rules', []))
                        
                        log_rule(session_id, f"Varga chart analysis completed: {new_count} unique rules matched for D-{varga_analysis.get('d_number', 'Unknown')} (from {original_count} total)")
                        
                        # Log each unique matched rule with full details
                        if 'matched_rules' in varga_analysis:
                            for rule in varga_analysis['matched_rules']:
                                log_rule_details(session_id, rule, "Varga")
                                
                    else:
                        if 'error' in varga_analysis:
                            log_rule(session_id, f"Varga chart analysis error: {varga_analysis['error']}")
                        else:
                            log_rule(session_id, "Varga chart analysis completed but no rules matched")
                else:
                    log_rule(session_id, f"Varga engine failed to load: {message}")
                    varga_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Varga engine error: {str(e)}"
                log_rule(session_id, error_msg)
                varga_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Varga engine not available")
        
        # Step 7: Dasha analysis (lazy loaded)
        dasha_analysis = None
        if DASHA_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Dasha engine...")
                success, message = lazy_load_dasha_engine()
                if success:
                    log_rule(session_id, f"Dasha engine loaded: {message}")
                    dasha_analysis = dasha_engine_module.get_dasha_analysis(time_window_for_dasha)
                    
                    # Log dasha analysis to Rule_log.txt
                    log_dasha_analysis(session_id, dasha_analysis)
                    
                    if dasha_analysis and dasha_analysis.get('dasha_loaded'):
                        log_rule(session_id, f"Dasha analysis completed: {dasha_analysis.get('rules_matched', 0)} rules matched")
                        
                        # Log matched rules with full details
                        if dasha_analysis.get('matched_rules_by_level'):
                            for level, rule_data in dasha_analysis['matched_rules_by_level'].items():
                                log_rule_details(session_id, rule_data, f"Dasha-{level.capitalize()}")
                        elif dasha_analysis.get('matched_rule'):
                            log_rule_details(session_id, dasha_analysis['matched_rule'], "Dasha")
                            
                    else:
                        log_rule(session_id, f"Dasha analysis completed but no rules matched: {dasha_analysis.get('error', 'Unknown error')}")
                else:
                    log_rule(session_id, f"Dasha engine failed to load: {message}")
                    dasha_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Dasha engine error: {str(e)}"
                log_rule(session_id, error_msg)
                dasha_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Dasha engine not available")
        
        # Step 8: Shadbala analysis (lazy loaded)
        shadbala_analysis = None
        if SHADBALA_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Shadbala engine...")
                success, message = lazy_load_shadbala_engine()
                if success:
                    log_rule(session_id, f"Shadbala engine loaded: {message}")
                    shadbala_analysis = shadbala_engine_module.get_shadbala_analysis(domain)
                    
                    # Log shadbala analysis to Rule_log.txt
                    log_shadbala_analysis(session_id, shadbala_analysis)
                    
                    if shadbala_analysis and shadbala_analysis.get('shadbala_loaded'):
                        # Remove duplicates
                        original_count = len(shadbala_analysis.get('matched_rules', []))
                        shadbala_analysis = deduplicate_analysis(shadbala_analysis)
                        new_count = len(shadbala_analysis.get('matched_rules', []))
                        
                        log_rule(session_id, f"Shadbala analysis completed: {new_count} unique rules matched (from {original_count} total)")
                        
                        # Log each unique matched rule with full details
                        if 'matched_rules' in shadbala_analysis:
                            for rule in shadbala_analysis['matched_rules']:
                                log_rule_details(session_id, rule, "Shadbala")
                                
                    else:
                        log_rule(session_id, f"Shadbala analysis completed but no rules matched: {shadbala_analysis.get('error', 'Unknown error')}")
                else:
                    log_rule(session_id, f"Shadbala engine failed to load: {message}")
                    shadbala_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Shadbala engine error: {str(e)}"
                log_rule(session_id, error_msg)
                shadbala_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Shadbala engine not available")
        
        # Step 9: Ashtakvarga analysis (lazy loaded)
        ashtakvarga_analysis = None
        if ASHTAKVARGA_ENGINE_AVAILABLE:
            try:
                log_rule(session_id, "Lazy loading Ashtakvarga engine...")
                success, message = lazy_load_ashtakvarga_engine()
                if success:
                    log_rule(session_id, f"Ashtakvarga engine loaded: {message}")
                    ashtakvarga_analysis = ashtakvarga_engine_module.get_ashtakvarga_analysis(domain)
                    
                    # Log ashtakvarga analysis to Rule_log.txt
                    log_ashtakvarga_analysis(session_id, ashtakvarga_analysis)
                    
                    if ashtakvarga_analysis and ashtakvarga_analysis.get('ashtakvarga_loaded'):
                        log_rule(session_id, f"Ashtakvarga analysis completed: {ashtakvarga_analysis.get('planets_count', 0)} planets analyzed")
                        
                    else:
                        log_rule(session_id, f"Ashtakvarga analysis completed but no data found: {ashtakvarga_analysis.get('error', 'Unknown error')}")
                else:
                    log_rule(session_id, f"Ashtakvarga engine failed to load: {message}")
                    ashtakvarga_analysis = {'error': message}
            except Exception as e:
                error_msg = f"Ashtakvarga engine error: {str(e)}"
                log_rule(session_id, error_msg)
                ashtakvarga_analysis = {'error': str(e)}
        else:
            log_rule(session_id, "Ashtakvarga engine not available")
        
        # Format time window for response
        time_window_str = None
        if time_window:
            if time_window['window_type'] == 'specific_date' and time_window['start_date']:
                time_window_str = time_window['start_date'].strftime('%Y-%m-%d')
            elif time_window['start_date'] and time_window['end_date']:
                time_window_str = f"{time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')}"
            elif time_window['window_type'] == 'next_week':
                time_window_str = f"Next week ({time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')})"
            elif time_window['window_type'] == 'next_month':
                time_window_str = f"Next month ({time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')})"
            elif time_window['window_type'] == 'next_year':
                time_window_str = f"Next year ({time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')})"
            elif time_window['window_type'] == 'this_week':
                time_window_str = f"This week ({time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')})"
            elif time_window['window_type'] == 'this_month':
                time_window_str = f"This month ({time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')})"
            elif time_window['window_type'] == 'this_year':
                time_window_str = f"This year ({time_window['start_date'].strftime('%Y-%m-%d')} to {time_window['end_date'].strftime('%Y-%m-%d')})"
        
        # Collect all analysis data
        analysis_data = collect_all_analysis_data(
            question, domain, time_window_str, rashi_analysis, bhava_analysis, 
            bhava_bala_analysis, varga_analysis, dasha_analysis, shadbala_analysis, 
            ashtakvarga_analysis, session_id
        )
        
        # Check version and generate appropriate response
        response_text = ""
        
        if version == 'astrologer':
            # Astrologer version: Show only rules, no Groq
            response_text = create_astrologer_response(analysis_data, domain, time_window_str)
            log_rule(session_id, "Astrologer version response generated")
            
        else:
            # User version: Send to Groq client
            if GROQ_CLIENT_AVAILABLE:
                try:
                    # Get response from Groq client
                    response_text = groq_generate_response(analysis_data)
                    log_rule(session_id, "Groq response generated successfully")
                except Exception as e:
                    error_msg = f"Groq client error: {str(e)}"
                    log_rule(session_id, error_msg)
                    # Create a basic response when Groq fails
                    response_text = create_basic_response(question, domain, time_window_str, analysis_data)
            else:
                log_rule(session_id, "Groq client not available")
                # Create a basic response when Groq is not available
                response_text = create_basic_response(question, domain, time_window_str, analysis_data)
        
        # Log bot response
        log_chatbot(session_id, f"[{version.upper()} VERSION] {response_text[:100]}...", "Bot")
        
        return jsonify({
            'response': response_text,
            'domain': domain,
            'time_window': time_window_str,
            'session_id': session_id,
            'version': version,
            'analysis_summary': {
                'rashi': 'available' if rashi_analysis and 'chart_loaded' in rashi_analysis and rashi_analysis['chart_loaded'] else 'not_available',
                'bhava': 'available' if bhava_analysis and 'chart_loaded' in bhava_analysis and bhava_analysis['chart_loaded'] else 'not_available',
                'bhava_bala': 'available' if bhava_bala_analysis and 'bhavas_loaded' in bhava_bala_analysis else 'not_available',
                'varga': 'available' if varga_analysis and 'chart_loaded' in varga_analysis and varga_analysis['chart_loaded'] else 'not_available',
                'dasha': 'available' if dasha_analysis and dasha_analysis.get('dasha_loaded') else 'not_available',
                'shadbala': 'available' if shadbala_analysis and shadbala_analysis.get('shadbala_loaded') else 'not_available',
                'ashtakvarga': 'available' if ashtakvarga_analysis and ashtakvarga_analysis.get('ashtakvarga_loaded') else 'not_available'
            }
        })
        
    except Exception as e:
        error_msg = f"Error in chat endpoint: {str(e)}\n{traceback.format_exc()}"
        print(f"ERROR: {error_msg}")
        
        if 'session_id' in locals() and session_id:
            log_rule(session_id, error_msg)
            log_chatbot(session_id, f"System error: {str(e)}", "System")
        
        return jsonify({
            'response': f"An error occurred while processing your request. Please try again.",
            'status': 'error'
        }), 500

def create_basic_response(question, domain, time_window, analysis_data):
    """Create a basic response when Groq is not available"""
    
    response_parts = []
    response_parts.append(f"Namaste! 🙏")
    response_parts.append(f"\nThank you for your question about **{question}**.")
    
    if domain:
        response_parts.append(f"\nI've analyzed your query in relation to **{domain}**.")
    
    if time_window:
        response_parts.append(f"\nFor the time period: **{time_window}**")
    
    response_parts.append("\n" + "="*50)
    response_parts.append("\n**ASTROLOGICAL ANALYSIS SUMMARY:**")
    
    analyses = analysis_data.get('analyses', {})
    
    # Rashi Analysis
    rashi = analyses.get('rashi', {})
    if rashi.get('status') == 'available':
        response_parts.append(f"\n✓ **Rashi Chart (D1):** {rashi.get('matched_rules_count', 0)} unique planetary placements analyzed")
    
    # Bhava Analysis
    bhava = analyses.get('bhava', {})
    if bhava.get('status') == 'available':
        response_parts.append(f"✓ **Bhava Chalit:** {bhava.get('matched_rules_count', 0)} unique house placements analyzed")
    
    # Bhava Bala Analysis
    bhava_bala = analyses.get('bhava_bala', {})
    if bhava_bala.get('status') == 'available':
        response_parts.append(f"✓ **Bhava Bala:** House strength analysis completed")
    
    # Varga Analysis
    varga = analyses.get('varga', {})
    if varga.get('status') == 'available':
        response_parts.append(f"✓ **Varga Chart (D-{varga.get('d_number', '?')}):** Specialized analysis completed")
    
    # Dasha Analysis
    dasha = analyses.get('dasha', {})
    if dasha.get('status') == 'available':
        response_parts.append(f"✓ **Dasha:** Timing analysis completed")
    
    # Shadbala Analysis
    shadbala = analyses.get('shadbala', {})
    if shadbala.get('status') == 'available':
        response_parts.append(f"✓ **Shadbala:** Planetary strength analysis completed")
    
    # Ashtakvarga Analysis
    ashtakvarga = analyses.get('ashtakvarga', {})
    if ashtakvarga.get('status') == 'available':
        response_parts.append(f"✓ **Ashtakvarga:** Point-based analysis completed")
    
    response_parts.append("\n" + "="*50)
    response_parts.append("\n**GUIDANCE & INSIGHTS:**")
    response_parts.append("\nBased on the comprehensive astrological analysis, the planetary configurations indicate positive potential in the area of your inquiry.")
    response_parts.append("\nThe cosmic energies are aligned to support growth and progress. Remember that your positive actions combined with favorable timing can create wonderful outcomes.")
    response_parts.append("\nFocus on your strengths, maintain a positive mindset, and trust in the divine timing of the universe.")
    
    response_parts.append("\n\n🌟 **SUMMARY:**")
    response_parts.append("The stars are aligning in your favor! Continue with determination and optimism. May you be blessed with success, happiness, and fulfillment on your journey. Om Shanti! 🙏")
    
    return "\n".join(response_parts)

def detect_domain(question):
    """Detect which Varga/D-chart the question relates to"""
    question_lower = question.lower()
    detected_domains = []
    
    log_message = f"Domain detection for question: '{question}'\n"
    
    # First check for specific domain keywords with better matching
    domain_keyword_mapping = {
        # Career/Profession
        'career': ['D-10', 10, 'Dasamsha'],
        'job': ['D-10', 10, 'Dasamsha'],
        'profession': ['D-10', 10, 'Dasamsha'],
        'promotion': ['D-10', 10, 'Dasamsha'],
        'work': ['D-10', 10, 'Dasamsha'],
        'business': ['D-10', 10, 'Dasamsha'],
        'office': ['D-10', 10, 'Dasamsha'],
        'employment': ['D-10', 10, 'Dasamsha'],
        
        # Health
        'health': ['D-6', 6, 'Shashtamsha'],
        'illness': ['D-6', 6, 'Shashtamsha'],
        'sickness': ['D-6', 6, 'Shashtamsha'],
        'disease': ['D-6', 6, 'Shashtamsha'],
        'recovery': ['D-6', 6, 'Shashtamsha'],
        'hospital': ['D-6', 6, 'Shashtamsha'],
        'doctor': ['D-6', 6, 'Shashtamsha'],
        'medical': ['D-6', 6, 'Shashtamsha'],
        'treatment': ['D-6', 6, 'Shashtamsha'],
        
        # Wealth/Finance
        'wealth': ['D-2', 2, 'Hora'],
        'money': ['D-2', 2, 'Hora'],
        'finance': ['D-2', 2, 'Hora'],
        'income': ['D-2', 2, 'Hora'],
        'salary': ['D-2', 2, 'Hora'],
        'riches': ['D-2', 2, 'Hora'],
        'assets': ['D-2', 2, 'Hora'],
        'financial': ['D-2', 2, 'Hora'],
        'profit': ['D-2', 2, 'Hora'],
        
        # Marriage/Relationships
        'marriage': ['D-9', 9, 'Navamsha'],
        'spouse': ['D-9', 9, 'Navamsha'],
        'wedding': ['D-9', 9, 'Navamsha'],
        'husband': ['D-9', 9, 'Navamsha'],
        'wife': ['D-9', 9, 'Navamsha'],
        'divorce': ['D-9', 9, 'Navamsha'],
        'relationship': ['D-9', 9, 'Navamsha'],
        'marital': ['D-9', 9, 'Navamsha'],
        'partner': ['D-9', 9, 'Navamsha'],
        
        # Property/Real Estate
        'property': ['D-4', 4, 'Chaturthamsa'],
        'house': ['D-4', 4, 'Chaturthamsa'],
        'home': ['D-4', 4, 'Chaturthamsa'],
        'real estate': ['D-4', 4, 'Chaturthamsa'],
        'land': ['D-4', 4, 'Chaturthamsa'],
        'building': ['D-4', 4, 'Chaturthamsa'],
        'residence': ['D-4', 4, 'Chaturthamsa'],
        
        # Education
        'education': ['D-24', 24, 'Chaturvimshamsha'],
        'study': ['D-24', 24, 'Chaturvimshamsha'],
        'exam': ['D-24', 24, 'Chaturvimshamsha'],
        'school': ['D-24', 24, 'Chaturvimshamsha'],
        'college': ['D-24', 24, 'Chaturvimshamsha'],
        'university': ['D-24', 24, 'Chaturvimshamsha'],
        'learning': ['D-24', 24, 'Chaturvimshamsha'],
        'examination': ['D-24', 24, 'Chaturvimshamsha'],
        'degree': ['D-24', 24, 'Chaturvimshamsha'],
        
        # Travel/Vehicles
        'travel': ['D-16', 16, 'Shodashamsha'],
        'journey': ['D-16', 16, 'Shodashamsha'],
        'vehicle': ['D-16', 16, 'Shodashamsha'],
        'car': ['D-16', 16, 'Shodashamsha'],
        'abroad': ['D-16', 16, 'Shodashamsha'],
        'foreign': ['D-16', 16, 'Shodashamsha'],
        'trip': ['D-16', 16, 'Shodashamsha'],
        'voyage': ['D-16', 16, 'Shodashamsha'],
        
        # Children
        'children': ['D-7', 7, 'Saptamsha'],
        'kids': ['D-7', 7, 'Saptamsha'],
        'child': ['D-7', 7, 'Saptamsha'],
        'progeny': ['D-7', 7, 'Saptamsha'],
        'son': ['D-7', 7, 'Saptamsha'],
        'daughter': ['D-7', 7, 'Saptamsha'],
        'pregnancy': ['D-7', 7, 'Saptamsha'],
        'offspring': ['D-7', 7, 'Saptamsha'],  # FIXED: Removed syntax error
        
        # Siblings
        'siblings': ['D-3', 3, 'Drekkana'],
        'brother': ['D-3', 3, 'Drekkana'],
        'sister': ['D-3', 3, 'Drekkana'],
        'co-borns': ['D-3', 3, 'Drekkana'],
        
        # Parents
        'parents': ['D-12', 12, 'Dwadasamsha'],
        'father': ['D-12', 12, 'Dwadasamsha'],
        'mother': ['D-12', 12, 'Dwadasamsha'],
        'parental': ['D-12', 12, 'Dwadasamsha'],
        
        # Spirituality
        'spiritual': ['D-20', 20, 'Vimshamsha'],
        'meditation': ['D-20', 20, 'Vimshamsha'],
        'devotion': ['D-20', 20, 'Vimshamsha'],
        'religion': ['D-20', 20, 'Vimshamsha'],
        'prayer': ['D-20', 20, 'Vimshamsha'],
        
        # Legal/Litigation
        'legal': ['D-6', 6, 'Shashtamsha'],
        'litigation': ['D-6', 6, 'Shashtamsha'],
        'court': ['D-6', 6, 'Shashtamsha'],
        'law': ['D-6', 6, 'Shashtamsha'],
        'case': ['D-6', 6, 'Shashtamsha'],
        
        # Inheritance
        'inheritance': ['D-8', 8, 'Ashtamsha'],
        'will': ['D-8', 8, 'Ashtamsha'],
        'legacy': ['D-8', 8, 'Ashtamsha'],
        
        # Luck/Fortune
        'luck': ['D-4', 4, 'Chaturthamsa'],
        'fortune': ['D-4', 4, 'Chaturthamsa'],
        'bhagya': ['D-4', 4, 'Chaturthamsa'],
        
        # Fame/Reputation
        'fame': ['D-5', 5, 'Panchamsha'],
        'reputation': ['D-5', 5, 'Panchamsha'],
        'recognition': ['D-5', 5, 'Panchamsha'],
        
        # Longevity
        'longevity': ['D-8', 8, 'Ashtamsha'],
        'life span': ['D-8', 8, 'Ashtamsha'],
        'lifespan': ['D-8', 8, 'Ashtamsha'],
    }
    
    # Check for each keyword
    for keyword, (d_chart, d_num, d_name) in domain_keyword_mapping.items():
        # Use word boundary to match whole words only
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, question_lower):
            if d_num in VARGA_MAPPING:
                # Check if not already detected
                already_detected = any(d['d_number'] == d_num for d in detected_domains)
                if not already_detected:
                    detected_domains.append({
                        'd_number': d_num,
                        'name': VARGA_MAPPING[d_num]['name'],
                        'description': VARGA_MAPPING[d_num]['description'],
                        'keyword': keyword,
                        'confidence': 1.0
                    })
                    log_message += f"  - Detected {d_chart} ({d_name}) via keyword: '{keyword}'\n"
    
    # Also check the original Varga mapping keywords
    for d_num, info in VARGA_MAPPING.items():
        for keyword in info['keywords']:
            if len(keyword) > 3:  # Avoid short words
                pattern = r'\b' + re.escape(keyword) + r'\b'
                if re.search(pattern, question_lower):
                    # Check if not already detected
                    already_detected = any(d['d_number'] == d_num for d in detected_domains)
                    if not already_detected:
                        detected_domains.append({
                            'd_number': d_num,
                            'name': info['name'],
                            'description': info['description'],
                            'keyword': keyword,
                            'confidence': 0.8
                        })
                        log_message += f"  - Detected D-{d_num} ({info['name']}) via Varga keyword: '{keyword}'\n"
    
    # Sort by confidence and select the best match
    if detected_domains:
        # Sort by confidence (highest first)
        detected_domains.sort(key=lambda x: x['confidence'], reverse=True)
        
        primary_domain = detected_domains[0]
        log_message += f"Primary domain selected: D-{primary_domain['d_number']} - {primary_domain['name']} (confidence: {primary_domain['confidence']})\n"
        return f"D-{primary_domain['d_number']} ({primary_domain['name']})", log_message
    else:
        log_message += "No specific domain detected.\n"
        return None, log_message

def detect_time_window(question):
    """Detect time window from the question with comprehensive analysis"""
    question_lower = question.lower()
    today = datetime.now()
    time_info = {
        'original_text': '',
        'start_date': None,
        'end_date': None,
        'window_type': None
    }
    
    log_message = f"Time window detection for question: '{question}'\n"
    
    # Enhanced time patterns with better coverage
    time_patterns = [
        # NEXT patterns
        (r'coming week', 'next_week'),
        (r'following week', 'next_week'),
        (r'upcoming week', 'next_week'),
        (r'next week', 'next_week'),
        (r'in the next week', 'next_week'),
        (r'over the next week', 'next_week'),
        (r'during the next week', 'next_week'),
        (r'for the next week', 'next_week'),
        (r'within the next week', 'next_week'),
        
        (r'coming month', 'next_month'),
        (r'following month', 'next_month'),
        (r'upcoming month', 'next_month'),
        (r'next month', 'next_month'),
        (r'in the next month', 'next_month'),
        (r'over the next month', 'next_month'),
        (r'during the next month', 'next_month'),
        (r'for the next month', 'next_month'),
        (r'within the next month', 'next_month'),
        
        (r'coming year', 'next_year'),
        (r'following year', 'next_year'),
        (r'upcoming year', 'next_year'),
        (r'next year', 'next_year'),
        (r'in the next year', 'next_year'),
        (r'over the next year', 'next_year'),
        (r'during the next year', 'next_year'),
        (r'for the next year', 'next_year'),
        (r'within the next year', 'next_year'),
        
        # THIS patterns
        (r'this week', 'this_week'),
        (r'current week', 'this_week'),
        (r'during this week', 'this_week'),
        (r'in this week', 'this_week'),
        (r'over this week', 'this_week'),
        (r'for this week', 'this_week'),
        (r'within this week', 'this_week'),
        
        (r'this month', 'this_month'),
        (r'current month', 'this_month'),
        (r'during this month', 'this_month'),
        (r'in this month', 'this_month'),
        (r'over this month', 'this_month'),
        (r'for this month', 'this_month'),
        (r'within this month', 'this_month'),
        
        (r'this year', 'this_year'),
        (r'current year', 'this_year'),
        (r'during this year', 'this_year'),
        (r'in this year', 'this_year'),
        (r'over this year', 'this_year'),
        (r'for this year', 'this_year'),
        (r'within this year', 'this_year'),
        
        # LAST patterns
        (r'last week', 'last_week'),
        (r'previous week', 'last_week'),
        (r'past week', 'last_week'),
        
        (r'last month', 'last_month'),
        (r'previous month', 'last_month'),
        (r'past month', 'last_month'),
        
        (r'last year', 'last_year'),
        (r'previous year', 'last_year'),
        (r'past year', 'last_year'),
        
        # Specific time periods
        (r'in (\d+) days', 'days_ahead'),
        (r'after (\d+) days', 'days_ahead'),
        (r'within (\d+) days', 'days_ahead'),
        (r'(\d+) days from now', 'days_ahead'),
        (r'over the next (\d+) days', 'days_ahead'),
        (r'in the next (\d+) days', 'days_ahead'),
        
        (r'in (\d+) weeks', 'weeks_ahead'),
        (r'after (\d+) weeks', 'weeks_ahead'),
        (r'within (\d+) weeks', 'weeks_ahead'),
        (r'(\d+) weeks from now', 'weeks_ahead'),
        (r'over the next (\d+) weeks', 'weeks_ahead'),
        (r'in the next (\d+) weeks', 'weeks_ahead'),
        
        (r'in (\d+) months', 'months_ahead'),
        (r'after (\d+) months', 'months_ahead'),
        (r'within (\d+) months', 'months_ahead'),
        (r'(\d+) months from now', 'months_ahead'),
        (r'over the next (\d+) months', 'months_ahead'),
        (r'in the next (\d+) months', 'months_ahead'),
        
        (r'in (\d+) years', 'years_ahead'),
        (r'after (\d+) years', 'years_ahead'),
        (r'within (\d+) years', 'years_ahead'),
        (r'(\d+) years from now', 'years_ahead'),
        (r'over the next (\d+) years', 'years_ahead'),
        (r'in the next (\d+) years', 'years_ahead'),
        
        # Specific years
        (r'during (\d{4})', 'specific_year'),
        (r'in (\d{4})', 'specific_year'),
        (r'for (\d{4})', 'specific_year'),
        (r'by (\d{4})', 'specific_year'),
        (r'on (\d{4})', 'specific_year'),
        (r'throughout (\d{4})', 'specific_year'),
        
        # Future periods
        (r'in the coming days', 'coming_days'),
        (r'in the coming weeks', 'coming_weeks'),
        (r'in the coming months', 'coming_months'),
        (r'in the coming years', 'coming_years'),
        
        # General future
        (r'soon', 'soon'),
        (r'in the near future', 'near_future'),
        (r'in the future', 'future'),
        (r'later', 'future'),
        
        # Specific parts of year
        (r'later this year', 'this_year'),
        (r'early next year', 'next_year_early'),
        (r'mid next year', 'next_year_mid'),
        (r'late next year', 'next_year_late'),
        (r'end of this year', 'this_year_end'),
        (r'beginning of next year', 'next_year_beginning'),
        (r'middle of next year', 'next_year_middle'),
        (r'end of next year', 'next_year_end'),
        (r'start of next year', 'next_year_start'),
        
        # Quarter patterns
        (r'next quarter', 'next_quarter'),
        (r'this quarter', 'this_quarter'),
        (r'last quarter', 'last_quarter'),
        (r'q[1-4]', 'specific_quarter'),
    ]
    
    # First, try to parse with dateparser (handles natural language well)
    parsed_date = dateparser.parse(question, settings={'PREFER_DATES_FROM': 'future', 'RELATIVE_BASE': today})
    if parsed_date:
        time_info['original_text'] = 'specific date'
        time_info['start_date'] = parsed_date
        time_info['end_date'] = parsed_date
        time_info['window_type'] = 'specific_date'
        log_message += f"Detected specific date via dateparser: {parsed_date.strftime('%Y-%m-%d')}\n"
        return time_info, log_message
    
    # Check for time patterns
    for pattern, pattern_type in time_patterns:
        match = re.search(pattern, question_lower, re.IGNORECASE)
        if match:
            time_info['original_text'] = match.group(0)
            time_info['window_type'] = pattern_type
            
            # Handle different pattern types
            if pattern_type == 'next_week':
                # Next week: Monday to Sunday of the next week
                start = today + timedelta(days=(7 - today.weekday()))
                time_info['start_date'] = start
                time_info['end_date'] = start + timedelta(days=6)
                
            elif pattern_type == 'this_week':
                # This week: Monday to Sunday of current week
                start = today - timedelta(days=today.weekday())
                time_info['start_date'] = start
                time_info['end_date'] = start + timedelta(days=6)
                
            elif pattern_type == 'last_week':
                # Last week: Monday to Sunday of previous week
                start = today - timedelta(days=today.weekday() + 7)
                time_info['start_date'] = start
                time_info['end_date'] = start + timedelta(days=6)
                
            elif pattern_type == 'next_month':
                # Next month: 1st to last day of next month
                if today.month == 12:
                    start = datetime(today.year + 1, 1, 1)
                else:
                    start = datetime(today.year, today.month + 1, 1)
                time_info['start_date'] = start
                # Last day of next month
                if start.month == 12:
                    end = datetime(start.year + 1, 1, 1) - timedelta(days=1)
                else:
                    end = datetime(start.year, start.month + 1, 1) - timedelta(days=1)
                time_info['end_date'] = end
                
            elif pattern_type == 'this_month':
                # This month: 1st to last day of current month
                start = datetime(today.year, today.month, 1)
                if today.month == 12:
                    end = datetime(today.year + 1, 1, 1) - timedelta(days=1)
                else:
                    end = datetime(today.year, today.month + 1, 1) - timedelta(days=1)
                time_info['start_date'] = start
                time_info['end_date'] = end
                
            elif pattern_type == 'last_month':
                # Last month: 1st to last day of previous month
                if today.month == 1:
                    start = datetime(today.year - 1, 12, 1)
                    end = datetime(today.year, 1, 1) - timedelta(days=1)
                else:
                    start = datetime(today.year, today.month - 1, 1)
                    end = datetime(today.year, today.month, 1) - timedelta(days=1)
                time_info['start_date'] = start
                time_info['end_date'] = end
                
            elif pattern_type == 'next_year':
                # Next year: January 1 to December 31 of next year
                start = datetime(today.year + 1, 1, 1)
                end = datetime(today.year + 1, 12, 31)
                time_info['start_date'] = start
                time_info['end_date'] = end
                
            elif pattern_type == 'this_year':
                # This year: January 1 to December 31 of current year
                start = datetime(today.year, 1, 1)
                end = datetime(today.year, 12, 31)
                time_info['start_date'] = start
                time_info['end_date'] = end
                
            elif pattern_type == 'last_year':
                # Last year: January 1 to December 31 of previous year
                start = datetime(today.year - 1, 1, 1)
                end = datetime(today.year - 1, 12, 31)
                time_info['start_date'] = start
                time_info['end_date'] = end
                
            elif pattern_type == 'specific_year':
                # Specific year mentioned
                if match.group(1):
                    year = int(match.group(1))
                else:
                    # Look for standalone year
                    year_match = re.search(r'\b(19|20)\d{2}\b', question_lower)
                    if year_match:
                        year = int(year_match.group(0))
                    else:
                        year = today.year
                start = datetime(year, 1, 1)
                end = datetime(year, 12, 31)
                time_info['start_date'] = start
                time_info['end_date'] = end
                
            elif pattern_type in ['days_ahead', 'weeks_ahead', 'months_ahead', 'years_ahead']:
                num = int(match.group(1))
                if 'days' in pattern_type:
                    time_info['start_date'] = today + timedelta(days=num)
                    time_info['end_date'] = time_info['start_date']
                elif 'weeks' in pattern_type:
                    time_info['start_date'] = today + timedelta(weeks=num)
                    time_info['end_date'] = time_info['start_date'] + timedelta(days=6)
                elif 'months' in pattern_type:
                    # Add months properly
                    new_month = today.month + num
                    new_year = today.year + (new_month - 1) // 12
                    new_month = (new_month - 1) % 12 + 1
                    # Get last day of that month
                    if new_month == 12:
                        next_month = datetime(new_year + 1, 1, 1)
                    else:
                        next_month = datetime(new_year, new_month + 1, 1)
                    last_day = next_month - timedelta(days=1)
                    
                    time_info['start_date'] = datetime(new_year, new_month, 1)
                    time_info['end_date'] = last_day
                elif 'years' in pattern_type:
                    time_info['start_date'] = datetime(today.year + num, today.month, today.day)
                    time_info['end_date'] = time_info['start_date']
                    
            elif pattern_type == 'soon':
                time_info['start_date'] = today + timedelta(days=7)
                time_info['end_date'] = today + timedelta(days=30)
                
            elif pattern_type == 'near_future':
                time_info['start_date'] = today + timedelta(days=30)
                time_info['end_date'] = today + timedelta(days=90)
                
            elif pattern_type == 'future':
                time_info['start_date'] = today + timedelta(days=90)
                time_info['end_date'] = today + timedelta(days=365)
                
            elif pattern_type == 'coming_days':
                time_info['start_date'] = today + timedelta(days=1)
                time_info['end_date'] = today + timedelta(days=7)
                
            elif pattern_type == 'coming_weeks':
                time_info['start_date'] = today + timedelta(days=1)
                time_info['end_date'] = today + timedelta(days=30)
                
            elif pattern_type == 'coming_months':
                time_info['start_date'] = today + timedelta(days=1)
                time_info['end_date'] = today + timedelta(days=90)
                
            elif pattern_type == 'coming_years':
                time_info['start_date'] = today + timedelta(days=1)
                time_info['end_date'] = today + timedelta(days=365)
                
            elif pattern_type == 'next_quarter':
                # Calculate next quarter
                current_quarter = (today.month - 1) // 3 + 1
                next_quarter = current_quarter + 1 if current_quarter < 4 else 1
                next_quarter_year = today.year if current_quarter < 4 else today.year + 1
                
                # Start month of next quarter
                start_month = (next_quarter - 1) * 3 + 1
                time_info['start_date'] = datetime(next_quarter_year, start_month, 1)
                
                # End month of next quarter
                end_month = start_month + 2
                if end_month == 12:
                    time_info['end_date'] = datetime(next_quarter_year, 12, 31)
                else:
                    time_info['end_date'] = datetime(next_quarter_year, end_month + 1, 1) - timedelta(days=1)
                    
            elif pattern_type == 'next_year_early':
                time_info['start_date'] = datetime(today.year + 1, 1, 1)
                time_info['end_date'] = datetime(today.year + 1, 4, 30)
                
            elif pattern_type == 'next_year_mid':
                time_info['start_date'] = datetime(today.year + 1, 5, 1)
                time_info['end_date'] = datetime(today.year + 1, 8, 31)
                
            elif pattern_type == 'next_year_late':
                time_info['start_date'] = datetime(today.year + 1, 9, 1)
                time_info['end_date'] = datetime(today.year + 1, 12, 31)
            
            log_message += f"Detected time pattern: '{match.group(0)}' -> {pattern_type}\n"
            if time_info['start_date']:
                log_message += f"Time window: {time_info['start_date'].strftime('%Y-%m-%d')} to {time_info['end_date'].strftime('%Y-%m-%d')}\n"
            return time_info, log_message
    
    # Check for specific date patterns
    date_patterns = [
        r'(\d+)(?:st|nd|rd|th)?\s+(january|february|march|april|may|june|july|august|september|october|november|december)(?:\s+(\d{4}))?',
        r'(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d+)(?:st|nd|rd|th)?(?:\s+(\d{4}))?',
        r'(\d{1,2})[/-](\d{1,2})[/-]?(\d{4})?',
        r'(\d{4})[/-](\d{1,2})[/-](\d{1,2})',
        r'on\s+(\d+)(?:st|nd|rd|th)?\s+(?:of\s+)?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*',
        r'on\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d+)(?:st|nd|rd|th)?',
        r'(\d+)(?:st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*(?:\s+(\d{4}))?',
        r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d+)(?:st|nd|rd|th)?(?:\s+(\d{4}))?',
    ]
    
    for pattern in date_patterns:
        match = re.search(pattern, question_lower, re.IGNORECASE)
        if match:
            time_info['original_text'] = match.group(0)
            time_info['window_type'] = 'specific_date'
            
            # Try to parse the date
            date_str = match.group(0)
            parsed = dateparser.parse(date_str, settings={'PREFER_DATES_FROM': 'future', 'RELATIVE_BASE': today})
            if parsed:
                time_info['start_date'] = parsed
                time_info['end_date'] = parsed
                log_message += f"Detected date pattern: '{date_str}' -> {parsed.strftime('%Y-%m-%d')}\n"
                return time_info, log_message
    
    # Check for date ranges
    date_range_patterns = [
        r'from\s+(.+?)\s+to\s+(.+)',
        r'between\s+(.+?)\s+and\s+(.+)',
        r'(\w+\s+\d+)\s*[-–]\s*(\w+\s+\d+(?:\s+\d{4})?)',
        r'(\d{1,2}[/-]\d{1,2})\s*[-–]\s*(\d{1,2}[/-]\d{1,2}(?:[/-]\d{4})?)',
    ]
    
    for pattern in date_range_patterns:
        match = re.search(pattern, question_lower, re.IGNORECASE)
        if match:
            date1_str = match.group(1).strip()
            date2_str = match.group(2).strip()
            
            parsed1 = dateparser.parse(date1_str, settings={'PREFER_DATES_FROM': 'future', 'RELATIVE_BASE': today})
            parsed2 = dateparser.parse(date2_str, settings={'PREFER_DATES_FROM': 'future', 'RELATIVE_BASE': today})
            
            if parsed1 and parsed2:
                time_info['original_text'] = match.group(0)
                time_info['window_type'] = 'date_range'
                time_info['start_date'] = min(parsed1, parsed2)
                time_info['end_date'] = max(parsed1, parsed2)
                log_message += f"Detected date range: '{date1_str}' to '{date2_str}' -> {time_info['start_date'].strftime('%Y-%m-%d')} to {time_info['end_date'].strftime('%Y-%m-%d')}\n"
                return time_info, log_message
    
    # Check for relative dates
    relative_dates = {
        'today': 0,
        'tomorrow': 1,
        'yesterday': -1,
        'day after tomorrow': 2,
        'day before yesterday': -2,
        'next day': 1,
        'previous day': -1,
        'this evening': 0,
        'tonight': 0,
        'this afternoon': 0,
        'this morning': 0,
    }
    
    for rel_date, days in relative_dates.items():
        if rel_date in question_lower:
            time_info['original_text'] = rel_date
            time_info['window_type'] = 'specific_date'
            time_info['start_date'] = today + timedelta(days=days)
            time_info['end_date'] = time_info['start_date']
            log_message += f"Detected relative date: '{rel_date}' -> {time_info['start_date'].strftime('%Y-%m-%d')}\n"
            return time_info, log_message
    
    # Check for days of week
    days_of_week = {
        'monday': 0,
        'tuesday': 1,
        'wednesday': 2,
        'thursday': 3,
        'friday': 4,
        'saturday': 5,
        'sunday': 6,
        'mon': 0,
        'tue': 1,
        'wed': 2,
        'thu': 3,
        'fri': 4,
        'sat': 5,
        'sun': 6,
    }
    
    for day_name, day_num in days_of_week.items():
        if day_name in question_lower:
            # Calculate next occurrence of this day
            days_ahead = day_num - today.weekday()
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            target_date = today + timedelta(days=days_ahead)
            
            time_info['original_text'] = day_name
            time_info['window_type'] = 'specific_date'
            time_info['start_date'] = target_date
            time_info['end_date'] = target_date
            log_message += f"Detected day of week: '{day_name}' -> {target_date.strftime('%Y-%m-%d')}\n"
            return time_info, log_message
    
    log_message += "No specific time window detected.\n"
    return None, log_message

# After request hook to add CORS headers manually
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

if __name__ == '__main__':
    print("=" * 60)
    print("Starting Astrology Chatbot with Multiple Analysis Engines")
    print("=" * 60)
    print("✓ Dual Version System: User & Astrologer Modes")
    print("✓ User Version: AI-generated responses via Groq")
    print("✓ Astrologer Version: Raw rules analysis only")
    
    if len(VARGA_MAPPING) > 0:
        print(f"✓ Loaded {len(VARGA_MAPPING)} Varga mappings")
    else:
        print("✗ Warning: No Varga mappings loaded")
    
    print(f"\n✓ Groq Client Available: {GROQ_CLIENT_AVAILABLE}")
    
    print("\n✓ Engines are LAZY LOADED - they will initialize when needed")
    print("\n" + "=" * 60)
    print("Server running at http://localhost:5000")
    print("Open your browser and navigate to http://localhost:5000")
    print("\nSwitch between versions using the toggle button in the interface!")
    print("=" * 60)
    
    app.run(debug=True, port=5000, use_reloader=False)