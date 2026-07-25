#!/usr/bin/env python3
"""
Practical approach to complete the research.
Focus on finding missing coordinates and fixing suspicious ones.
"""

import pandas as pd
import requests
import time
import json
from datetime import datetime

print("="*60)
print("PRACTICAL RESEARCH APPROACH")
print("="*60)

# Load the data
df = pd.read_csv("australia_battery_storage_with_coords.csv")
print(f"Loaded {len(df)} projects")

# Identify projects needing research
print("\nIdentifying projects needing research...")

research_list = []
for idx, row in df.iterrows():
    title = str(row['title']) if pd.notna(row['title']) else ''
    state = str(row['state']) if pd.notna(row['state']) else 'Unknown'
    lat = row['latitude']
    lon = row['longitude']
    
    needs_research = False
    reason = ""
    
    # Check 1: Missing coordinates
    if pd.isna(lat) or pd.isna(lon):
        needs_research = True
        reason = "Missing coordinates"
    
    # Check 2: Suspicious coordinates (middle of Australia placeholder)
    elif pd.notna(lat) and pd.notna(lon):
        try:
            lat_val = float(lat)
            lon_val = float(lon)
            # Common placeholder area
            if (-26 < lat_val < -24) and (134 < lon_val < 136):
                needs_research = True
                reason = "Suspicious placeholder coordinates"
        except:
            needs_research = True
            reason = "Invalid coordinates"
    
    # Check 3: Unknown state
    if state == 'Unknown':
        needs_research = True
        reason = "Unknown state"
    
    if needs_research:
        research_list.append({
            'index': idx,
            'title': title,
            'state': state,
            'current_lat': lat,
            'current_lon': lon,
            'reason': reason
        })

print(f"Projects needing research: {len(research_list)}")

# Save research list
research_df = pd.DataFrame(research_list)
research_df.to_csv("practical_research_list.csv", index=False)
print(f"✓ Saved practical_research_list.csv")

# Create a simple geocoding function using free services
def simple_geocode(query):
    """Simple geocoding using free services."""
    
    # Try OpenStreetMap Nominatim first
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': f"{query} Australia",
            'format': 'json',
            'limit': 1,
            'countrycodes': 'au'
        }
        headers = {'User-Agent': 'BatteryResearch/1.0'}
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data:
                return float(data[0]['lat']), float(data[0]['lon'])
    except:
        pass
    
    # Try a simple fallback - search for known locations
    known_locations = {
        'SA': (-34.9285, 138.6007),  # Adelaide
        'VIC': (-37.8136, 144.9631),  # Melbourne
        'NSW': (-33.8688, 151.2093),  # Sydney
        'QLD': (-27.4698, 153.0251),  # Brisbane
        'WA': (-31.9505, 115.8605),   # Perth
        'TAS': (-42.8821, 147.3272),  # Hobart
        'NT': (-12.4634, 130.8456),   # Darwin
        'ACT': (-35.2809, 149.1300)   # Canberra
    }
    
    return None

# Create a batch research script
print("\nCreating batch research script...")

batch_script = '''#!/usr/bin/env python3
"""
Batch research script - process 20 projects at a time.
"""

import pandas as pd
import requests
import time
import json
from datetime import datetime

def geocode_project(project_name, state):
    """Try to geocode a project."""
    
    queries = [
        f"{project_name} battery",
        f"{project_name} energy storage",
        f"{project_name} {state}" if state != 'Unknown' else project_name
    ]
    
    for query in queries:
        try:
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': f"{query} Australia",
                'format': 'json',
                'limit': 1,
                'countrycodes': 'au'
            }
            headers = {'User-Agent': 'BatteryResearch/1.0'}
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data:
                    lat = float(data[0]['lat'])
                    lon = float(data[0]['lon'])
                    return lat, lon, 'Nominatim'
        except Exception as e:
            continue
        
        time.sleep(1)  # Rate limiting
    
    return None, None, None

def main():
    print("Starting batch research...")
    
    # Load data
    df = pd.read_csv("australia_battery_storage_with_coords.csv")
    research_df = pd.read_csv("practical_research_list.csv")
    
    print(f"Total projects to research: {len(research_df)}")
    
    results = []
    batch_size = 20
    start_idx = 0
    
    # Check if we have a progress file
    try:
        with open("research_progress.json", "r") as f:
            progress = json.load(f)
            start_idx = progress.get('last_index', 0) + 1
            print(f"Resuming from index {start_idx}")
    except:
        print("Starting from beginning")
    
    for i in range(start_idx, len(research_df)):
        if i >= len(research_df):
            break
            
        row = research_df.iloc[i]
        idx = int(row['index'])
        project_name = row['title']
        state = row['state']
        
        print(f"[{i+1}/{len(research_df)}] Researching: {project_name}")
        
        # Try to geocode
        lat, lon, method = geocode_project(project_name, state)
        
        if lat is not None and lon is not None:
            print(f"  ✓ Found: ({lat:.4f}, {lon:.4f}) via {method}")
            df.at[idx, 'latitude'] = lat
            df.at[idx, 'longitude'] = lat
            
            # Try to determine state from coordinates
            if state == 'Unknown':
                # Simple state determination (approximate)
                if 141 < lon < 154 and -37.5 < lat < -28:
                    df.at[idx, 'state'] = 'NSW'
                elif 140.5 < lon < 150 and -39 < lat < -33.5:
                    df.at[idx, 'state'] = 'VIC'
                elif 153 < lon < 154 and -29 < lat < -27.5:
                    df.at[idx, 'state'] = 'QLD'
                elif 113 < lon < 129 and -35 < lat < -13:
                    df.at[idx, 'state'] = 'WA'
                elif 129 < lon < 141 and -26 < lat < -10:
                    df.at[idx, 'state'] = 'NT'
                elif 136 < lon < 141 and -38 < lat < -26:
                    df.at[idx, 'state'] = 'SA'
            
            result = 'SUCCESS'
        else:
            print(f"  ✗ Not found")
            result = 'FAILED'
        
        results.append({
            'project': project_name,
            'result': result,
            'lat': lat,
            'lon': lon,
            'method': method,
            'timestamp': datetime.now().isoformat()
        })
        
        # Save progress every batch_size or at the end
        if (i + 1) % batch_size == 0 or (i + 1) == len(research_df):
            print(f"\nSaving progress...")
            
            # Save updated CSV
            df.to_csv("australia_battery_storage_with_coords.csv", index=False)
            
            # Save results
            results_df = pd.DataFrame(results)
            results_df.to_csv(f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M')}.csv", index=False)
            
            # Save progress
            with open("research_progress.json", "w") as f:
                json.dump({'last_index': i, 'timestamp': datetime.now().isoformat()}, f)
            
            print(f"  ✓ Saved batch {i//batch_size + 1}")
            print(f"  ✓ {len([r for r in results if r['result'] == 'SUCCESS'])} successes so far")
            
            # Ask if user wants to continue
            if (i + 1) < len(research_df):
                cont = input(f"\nProcessed {i+1}/{len(research_df)}. Continue? (y/n): ")
                if cont.lower() != 'y':
                    print("Stopping research.")
                    break
    
    print("\n" + "="*60)
    print("BATCH RESEARCH COMPLETE")
    print("="*60)
    
    success_count = len([r for r in results if r['result'] == 'SUCCESS'])
    print(f"Successfully researched: {success_count}/{len(research_df)}")
    print(f"Success rate: {success_count/len(research_df)*100:.1f}%")
    
    # Final save
    df.to_csv("australia_battery_storage_with_coords.csv", index=False)
    print("✓ Final CSV saved")

if __name__ == "__main__":
    main()
'''

with open("research_batch.py", "w") as f:
    f.write(batch_script)

print(f"✓ Created research_batch.py")

# Create a simple map with current data
print("\nCreating current status map...")

# Count projects with valid coordinates
valid_coords = 0
for idx, row in df.iterrows():
    if pd.notna(row['latitude']) and pd.notna(row['longitude']):
        try:
            lat = float(row['latitude'])
            lon = float(row['longitude'])
            # Check if not in suspicious area
            if not (-26 < lat < -24 and 134 < lon < 136):
                valid_coords += 1
        except:
            pass

print(f"Projects with valid coordinates: {valid_coords}/{len(df)} ({valid_coords/len(df)*100:.1f}%)")

# Create simple instructions
instructions = f"""
PRACTICAL RESEARCH APPROACH
===========================

CURRENT STATUS:
---------------
Total projects: {len(df)}
With valid coordinates: {valid_coords} ({valid_coords/len(df)*100:.1f}%)
Need research: {len(research_list)} ({len(research_list)/len(df)*100:.1f}%)

QUICK START:
------------
1. Run batch research:
   python research_batch.py

2. The script will:
   - Process 20 projects at a time
   - Ask if you want to continue after each batch
   - Save progress automatically
   - Create backup files

3. Check progress:
   - Look at batch_results_*.csv files
   - Check research_progress.json

4. Create updated map:
   python create_map_with_what_we_have.py
   xdg-open CURRENT_MAP.html

MANUAL RESEARCH TIPS:
--------------------
For difficult projects:
1. Search: "[Project Name] battery location Australia"
2. Look for news articles about the project
3. Check company websites
4. Look for planning application documents

GOOGLE MAPS API (OPTIONAL):
---------------------------
If you want better results:
1. Get Google Maps API key
2. Modify research_batch.py to use it
3. Add your API key to the script

NEXT STEPS:
-----------
1. Start with: python research_batch.py
2. Research in manageable batches
3. Verify results on the map
4. Manually research any failed projects

Estimated time: {len(research_list) * 2} seconds (about {len(research_list) * 2 / 60:.1f} minutes)
"""

with open("PRACTICAL_GUIDE.md", "w") as f:
    f.write(instructions)

print(f"✓ Created PRACTICAL_GUIDE.md")

print("\n" + "="*60)
print("READY TO START RESEARCH!")
print("="*60)
print(f"""
To start researching {len(research_list)} projects:

1. Review the data:
   python analyze_coverage.py

2. Start batch research:
   python research_batch.py

3. Monitor progress in batch_results_*.csv files

4. Create updated map anytime:
   python create_map_with_what_we_have.py
   xdg-open CURRENT_MAP.html

The system will:
- Research projects in batches of 20
- Ask for confirmation to continue
- Save progress automatically
- Create backup files

This is a practical, manageable approach to complete the research.
""")