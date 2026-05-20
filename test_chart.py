import json
from pathlib import Path

def test_chart_structure():
    chart_file = Path("input/Chart.json")
    
    if not chart_file.exists():
        print(f"❌ ERROR: Chart.json not found at: {chart_file.absolute()}")
        print(f"Make sure the file exists at: {chart_file}")
        return False
    
    try:
        with open(chart_file, 'r') as f:
            chart_data = json.load(f)
        
        print("✅ Chart.json found and is valid JSON")
        print(f"Top-level keys: {list(chart_data.keys())}")
        
        if "shodashavarga_charts" in chart_data:
            print("✅ Found 'shodashavarga_charts' key")
            d_charts = chart_data["shodashavarga_charts"]
            print(f"D-chart keys: {list(d_charts.keys())}")
            
            if "D1" in d_charts:
                print("✅ Found D1 chart")
                d1_data = d_charts["D1"]
                print(f"D1 chart keys: {list(d1_data.keys())}")
                
                if "planetary_data" in d1_data:
                    print(f"✅ Found planetary_data with {len(d1_data['planetary_data'])} placements")
                    for i, planet in enumerate(d1_data['planetary_data'][:3]):  # Show first 3
                        print(f"  {i+1}. {planet.get('planet')} in {planet.get('sign')} in house {planet.get('house')}")
                    return True
                else:
                    print("❌ ERROR: 'planetary_data' not found in D1 chart")
            else:
                print("❌ ERROR: 'D1' not found in shodashavarga_charts")
        else:
            print("❌ ERROR: 'shodashavarga_charts' key not found in Chart.json")
            
    except json.JSONDecodeError as e:
        print(f"❌ ERROR: Invalid JSON in Chart.json: {e}")
    except Exception as e:
        print(f"❌ ERROR: {e}")
    
    return False

if __name__ == "__main__":
    print("Testing Chart.json structure...")
    print("=" * 60)
    success = test_chart_structure()
    print("=" * 60)
    if success:
        print("✅ Chart structure is correct!")
    else:
        print("❌ Chart structure has issues. Please check your Chart.json file.")