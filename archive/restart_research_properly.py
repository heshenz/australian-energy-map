#!/usr/bin/env python3
"""
Restart research properly - complete all missing coordinates.
"""

import pandas as pd
import json
import time
import requests
from datetime import datetime
import sys

print("="*60)
print("RESTARTING RESEARCH PROPERLY")
print("="*60)

# Read the CSV file
print("\n1. Loading battery data...")
df = pd.read_csv("australia_battery_storage_with_coords.csv")
print(f"   ✓ Loaded {len(df)} battery projects")

# Analyze current state
print("\n2. Analyzing current data coverage...")
has_coords = df['latitude'].notna() & df['longitude'].notna()
coord_count = has_coords.sum()
no_coords = len(df) - coord_count

print(f"   Projects WITH coordinates: {coord_count} ({coord_count/len(df)*100:.1f}%)")
print(f"   Projects WITHOUT coordinates: {no_coords} ({no_coords/len(df)*100:.1f}%)")

# Check for suspicious coordinates (likely placeholders)
print("\n3. Checking for suspicious coordinates...")
suspicious_count = 0
for idx, row in df.iterrows():
    if pd.notna(row['latitude']) and pd.notna(row['longitude']):
        lat = float(row['latitude'])
        lon = float(row['longitude'])
        # Check if coordinates are in the middle of Australia (common placeholder)
        if (-26 < lat < -24) and (134 < lon < 136):
            suspicious_count += 1

print(f"   Suspicious coordinates (likely placeholders): {suspicious_count}")

# Create a clean research list
print("\n4. Creating research list...")
research_needed = []

for idx, row in df.iterrows():
    title = str(row['title']) if pd.notna(row['title']) else ''
    state = str(row['state']) if pd.notna(row['state']) else 'Unknown'
    lat = row['latitude']
    lon = row['longitude']
    
    needs_research = False
    
    # Check if coordinates are missing
    if pd.isna(lat) or pd.isna(lon):
        needs_research = True
    # Check if coordinates are suspicious placeholders
    elif pd.notna(lat) and pd.notna(lon):
        lat_val = float(lat)
        lon_val = float(lon)
        if (-26 < lat_val < -24) and (134 < lon_val < 136):
            needs_research = True
    
    if needs_research:
        research_needed.append({
            'index': idx,
            'title': title,
            'state': state,
            'current_lat': lat,
            'current_lon': lon,
            'reason': 'Missing coordinates' if pd.isna(lat) or pd.isna(lon) else 'Suspicious placeholder coordinates'
        })

print(f"   Projects needing research: {len(research_needed)}")

# Save research list
research_df = pd.DataFrame(research_needed)
research_df.to_csv("research_list_priority.csv", index=False)
print(f"   ✓ Saved research_list_priority.csv")

# Create a research strategy
print("\n5. Creating research strategy...")
print(f"""
RESEARCH STRATEGY:
------------------
1. Use Google Maps Geocoding API (if you have API key)
2. Use OpenStreetMap Nominatim (free, but rate-limited)
3. Use web search for specific project locations
4. Cross-reference with known locations database

For each project, we need to:
1. Search for "{project_name} battery Australia location"
2. Extract coordinates from search results
3. Verify coordinates are in the correct state
4. Update the CSV file

IMPLEMENTATION PLAN:
-------------------
We'll create a research script that:
1. Reads research_list_priority.csv
2. For each project, searches for coordinates
3. Updates the main CSV file
4. Logs all research results
5. Creates backup after each batch

NEXT STEPS:
-----------
1. Get Google Maps API key (optional but recommended)
2. Run research script in batches
3. Verify results
4. Create final map with complete data
""")

# Create the research script
print("\n6. Creating research script...")

research_script = '''#!/usr/bin/env python3
"""
Research script for finding battery project coordinates.
"""

import pandas as pd
import requests
import time
import json
import re
from datetime import datetime
import sys

# Configuration
GOOGLE_API_KEY = ""  # Add your Google Maps API key here
USE_GOOGLE_API = False  # Set to True if you have API key
BATCH_SIZE = 10  # Number of projects to research per batch
DELAY_SECONDS = 2  # Delay between requests to avoid rate limiting

def geocode_google(address):
    """Geocode using Google Maps API."""
    if not GOOGLE_API_KEY:
        return None
    
    url = f"https://maps.googleapis.com/maps/api/geocode/json"
    params = {
        'address': address,
        'key': GOOGLE_API_KEY,
        'region': 'au'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if data['status'] == 'OK' and data['results']:
            location = data['results'][0]['geometry']['location']
            return location['lat'], location['lng']
    except Exception as e:
        print(f"Google API error: {e}")
    
    return None

def geocode_nominatim(address):
    """Geocode using OpenStreetMap Nominatim (free)."""
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        'q': address,
        'format': 'json',
        'limit': 1,
        'countrycodes': 'au'
    }
    
    headers = {
        'User-Agent': 'AustralianBatteryResearch/1.0'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=10)
        data = response.json()
        
        if data:
            return float(data[0]['lat']), float(data[0]['lon'])
    except Exception as e:
        print(f"Nominatim error: {e}")
    
    return None

def search_project_location(project_name, state):
    """Search for project location using various methods."""
    
    # Method 1: Try with full project name
    search_queries = [
        f"{project_name} battery Australia",
        f"{project_name} energy storage Australia",
        f"{project_name} {state} Australia" if state != 'Unknown' else f"{project_name} Australia"
    ]
    
    for query in search_queries:
        print(f"  Searching: {query}")
        
        # Try Google API if available
        if USE_GOOGLE_API:
            coords = geocode_google(query)
            if coords:
                return coords
        
        # Try Nominatim
        coords = geocode_nominatim(query)
        if coords:
            return coords
        
        time.sleep(DELAY_SECONDS)
    
    return None

def main():
    print("="*60)
    print("BATTERY PROJECT COORDINATE RESEARCH")
    print("="*60)
    
    # Load research list
    try:
        research_df = pd.read_csv("research_list_priority.csv")
        print(f"Loaded {len(research_df)} projects needing research")
    except FileNotFoundError:
        print("Error: research_list_priority.csv not found")
        print("Run restart_research_properly.py first")
        return
    
    # Load main data
    main_df = pd.read_csv("australia_battery_storage_with_coords.csv")
    
    # Create results log
    results = []
    
    # Process projects
    for i, row in research_df.iterrows():
        idx = int(row['index'])
        project_name = row['title']
        state = row['state']
        
        print(f"\n[{i+1}/{len(research_df)}] Researching: {project_name}")
        print(f"  State: {state}")
        
        # Search for coordinates
        coords = search_project_location(project_name, state)
        
        if coords:
            lat, lon = coords
            print(f"  ✓ Found coordinates: ({lat:.6f}, {lon:.6f})")
            
            # Update main dataframe
            main_df.at[idx, 'latitude'] = lat
            main_df.at[idx, 'longitude'] = lon
            
            result = {
                'project': project_name,
                'status': 'SUCCESS',
                'coordinates': f"{lat},{lon}",
                'method': 'Geocoding API',
                'timestamp': datetime.now().isoformat()
            }
        else:
            print(f"  ✗ Could not find coordinates")
            result = {
                'project': project_name,
                'status': 'FAILED',
                'coordinates': None,
                'method': 'None',
                'timestamp': datetime.now().isoformat()
            }
        
        results.append(result)
        
        # Save progress every BATCH_SIZE projects
        if (i + 1) % BATCH_SIZE == 0 or (i + 1) == len(research_df):
            print(f"\nSaving progress...")
            
            # Save updated main CSV
            main_df.to_csv("australia_battery_storage_with_coords.csv", index=False)
            print(f"  ✓ Updated main CSV")
            
            # Save results log
            results_df = pd.DataFrame(results)
            results_df.to_csv(f"research_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", index=False)
            print(f"  ✓ Saved results log")
            
            # Create backup
            backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            main_df.to_csv(backup_file, index=False)
            print(f"  ✓ Created backup: {backup_file}")
        
        # Delay to avoid rate limiting
        time.sleep(DELAY_SECONDS)
    
    print("\n" + "="*60)
    print("RESEARCH COMPLETE!")
    print("="*60)
    
    # Final summary
    success_count = sum(1 for r in results if r['status'] == 'SUCCESS')
    failed_count = len(results) - success_count
    
    print(f"\nResults:")
    print(f"  Successfully researched: {success_count}")
    print(f"  Failed to research: {failed_count}")
    print(f"  Success rate: {success_count/len(results)*100:.1f}%")
    
    # Save final results
    final_results_df = pd.DataFrame(results)
    final_results_df.to_csv("final_research_results.csv", index=False)
    print(f"\n✓ Saved final results to final_research_results.csv")

if __name__ == "__main__":
    main()
'''

with open("research_coordinates.py", "w") as f:
    f.write(research_script)

print(f"   ✓ Created research_coordinates.py")

# Create instructions
print("\n7. Creating instructions...")

instructions = f"""
COMPLETE RESEARCH INSTRUCTIONS
===============================

STEP 1: GET API KEYS (OPTIONAL BUT RECOMMENDED)
-----------------------------------------------
1. Google Maps Geocoding API:
   - Go to: https://console.cloud.google.com/
   - Create a project
   - Enable Geocoding API
   - Create API key
   - Add billing (first $200/month is free)

2. Add API key to research_coordinates.py:
   - Open research_coordinates.py
   - Set GOOGLE_API_KEY = "YOUR_API_KEY_HERE"
   - Set USE_GOOGLE_API = True

STEP 2: RUN THE RESEARCH
------------------------
1. First, analyze current data:
   python analyze_coverage.py

2. Run the research script:
   python research_coordinates.py

3. The script will:
   - Research {len(research_needed)} projects
   - Process in batches of 10
   - Save progress after each batch
   - Create backups
   - Log all results

STEP 3: VERIFY RESULTS
----------------------
1. Check research results:
   - final_research_results.csv
   - Individual batch results

2. Create updated map:
   python create_map_with_what_we_have.py

3. Open map in browser:
   xdg-open CURRENT_MAP.html

STEP 4: MANUAL RESEARCH (IF NEEDED)
-----------------------------------
For projects that fail automated research:
1. Open research_list_priority.csv
2. Manually search for each project
3. Update coordinates in australia_battery_storage_with_coords.csv

RESEARCH PRIORITY:
------------------
Projects are prioritized by:
1. Missing coordinates
2. Suspicious placeholder coordinates
3. Projects with "Unknown" state

TOTAL PROJECTS TO RESEARCH: {len(research_needed)}
"""

with open("RESEARCH_INSTRUCTIONS.md", "w") as f:
    f.write(instructions)

print(f"   ✓ Created RESEARCH_INSTRUCTIONS.md")

print("\n" + "="*60)
print("RESEARCH SYSTEM READY!")
print("="*60)
print(f"""
Next steps:
1. Review RESEARCH_INSTRUCTIONS.md
2. Get Google Maps API key (optional)
3. Run: python research_coordinates.py
4. Monitor progress in research_results_*.csv files
5. Create final map when research is complete

Total projects needing research: {len(research_needed)}
This will complete the research properly.
""")