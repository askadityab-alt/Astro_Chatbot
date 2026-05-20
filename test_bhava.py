"""
Test script to check the structure of Chart.json and bhava engine
"""
import json
import os
from pathlib import Path

def test_chart_structure():
    """Test the Chart.json structure"""
    chart_file = "input/Chart.json"
    
    if not os.path.exists(chart_file):
        print(f"ERROR: {chart_file} does not exist!")
        return False
    
    try:
        with open(chart_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print(f"Chart.json loaded successfully")
        print(f"Type of root data: {type(data)}")
        
        # Check if it's a list or dict
        if isinstance(data, list):
            print(f"Root is a list with {len(data)} items")
            if len(data) > 0:
                first_item = data[0]
                print(f"First item type: {type(first_item)}")
                if isinstance(first_item, dict):
                    print(f"Keys in first item: {list(first_item.keys())}")
                    if 'bhava_number' in first_item:
                        print("✓ Found bhava_kundali data as root list!")
                        return True
        
        elif isinstance(data, dict):
            print(f"Root is a dict with keys: {list(data.keys())}")
            
            # Look for bhava_kundali key
            if 'bhava_kundali' in data:
                print("✓ Found 'bhava_kundali' key!")
                bhava_data = data['bhava_kundali']
                print(f"Type of bhava_kundali: {type(bhava_data)}")
                if isinstance(bhava_data, list):
                    print(f"✓ bhava_kundali is a list with {len(bhava_data)} items")
                    if len(bhava_data) > 0:
                        first_bhava = bhava_data[0]
                        print(f"Keys in first bhava: {list(first_bhava.keys())}")
                        return True
            
            # Search recursively
            def search_bhava(obj, path=""):
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        key_str = str(key).lower()
                        if 'bhava' in key_str or 'kundali' in key_str or 'kundli' in key_str:
                            print(f"Found potential bhava key at {path}.{key}")
                            print(f"  Type: {type(value)}")
                            if isinstance(value, list) and len(value) > 0:
                                print(f"  Length: {len(value)}")
                                if isinstance(value[0], dict) and 'bhava_number' in value[0]:
                                    print(f"  ✓ Confirmed as bhava data!")
                                    return value
                        if isinstance(value, (dict, list)):
                            result = search_bhava(value, f"{path}.{key}")
                            if result is not None:
                                return result
                elif isinstance(obj, list):
                    for i, item in enumerate(obj):
                        if isinstance(item, (dict, list)):
                            result = search_bhava(item, f"{path}[{i}]")
                            if result is not None:
                                return result
                return None
            
            found = search_bhava(data, "root")
            if found:
                print(f"✓ Found bhava data recursively!")
                return True
            
            # Check if any top-level key contains the data
            for key, value in data.items():
                if isinstance(value, list) and len(value) > 0:
                    first_item = value[0]
                    if isinstance(first_item, dict) and 'bhava_number' in first_item:
                        print(f"✓ Found bhava data in key '{key}'!")
                        return True
        
        print("✗ Could not find bhava_kundali data in the expected format")
        return False
        
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in {chart_file}: {e}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def test_bhava_engine():
    """Test the bhava engine directly"""
    print("\n" + "="*60)
    print("Testing Bhava Engine")
    print("="*60)
    
    # Import and test the engine
    import sys
    sys.path.append('backend')
    
    from bhava_engine import BhavaEngine
    
    engine = BhavaEngine()
    
    # Test loading chart
    success, message = engine.load_chart()
    print(f"Load chart: {success} - {message}")
    
    if success:
        # Test loading rules
        success, message = engine.load_rules()
        print(f"Load rules: {success} - {message}")
        
        if success:
            # Test analysis
            analysis = engine.get_analysis()
            print(f"Analysis completed: {analysis.get('matched_rules_count', 0)} rules matched")
            
            if 'error' in analysis:
                print(f"Error in analysis: {analysis['error']}")
            else:
                print(f"✓ Bhava engine working correctly!")
                return True
    
    return False

if __name__ == "__main__":
    print("="*60)
    print("Testing Chart.json Structure")
    print("="*60)
    
    # First check if file exists
    chart_file = Path("input/Chart.json")
    if not chart_file.exists():
        print(f"Creating sample Chart.json in input folder...")
        
        # Create input folder if it doesn't exist
        chart_file.parent.mkdir(exist_ok=True)
        
        # Create a sample Chart.json
        sample_data = {
            "bhava_kundali": [
                {
                    "bhava_number": 1,
                    "center_longitude": 112.32,
                    "end_longitude": 127.32,
                    "is_lagna_bhava": True,
                    "lord": "Moon",
                    "planet_count": 1,
                    "planets_in_bhava": [
                        {
                            "longitude": 113.08,
                            "name": "Jupiter"
                        }
                    ],
                    "planets_in_sandhi": [],
                    "sign": 4,
                    "sign_name": "Cancer",
                    "start_longitude": 97.32,
                    "wraps_zero": False
                }
                # ... more bhavas would follow
            ]
        }
        
        with open(chart_file, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, indent=2)
        
        print(f"Created sample Chart.json at {chart_file}")
    
    # Test the structure
    if test_chart_structure():
        print("\n✓ Chart.json structure looks good!")
        # Test the engine
        test_bhava_engine()
    else:
        print("\n✗ Please check your Chart.json structure")
        print("\nExpected format examples:")
        print("1. Root is an object with 'bhava_kundali' key:")
        print('   {"bhava_kundali": [...]}')
        print("\n2. Root is the bhava_kundali array itself:")
        print("   [{...}, {...}]")