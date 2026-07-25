#!/usr/bin/env python3
"""
Start research NOW - simple, direct approach.
"""

import pandas as pd
import requests
import time
from datetime import datetime

print("="*60)
print("START RESEARCH NOW")
print("="*60)

# Load data
df = pd.read_csv("australia_battery_storage_with_coords.csv")
print(f"Loaded {len(df)} projects")

# Find projects needing research
print("\nFinding projects that need coordinates...")

needs_research = []
for idx, row in df.iterrows():
    title = str(row['title']) if pd.notna(row['title']) else ''
    
    # Check if coordinates are missing or suspicious
    has_coords = pd.notna(row['latitude']) and pd.notna(row['longitude'])
    suspicious = False
    
    if has_coords:
        try:
            lat = float(row['latitude'])
            lon = float(row['longitude'])
            # Check if in suspicious area (middle of Australia)
            if (-26 < lat < -24) and (134 < lon < 136):
                suspicious = True
        except:
            suspicious = True
    
    if not has_coords or suspicious:
        needs_research.append({
            'index': idx,
            'title': title,
            'state': str(row['state']) if pd.notna(row['state']) else 'Unknown',
            'has_coords': has_coords,
            'suspicious': suspicious
        })

print(f"Found {len(needs_research)} projects needing research")

# Simple geocoding function
def find_coordinates(project_name, state):
    """Try to find coordinates for a project."""
    
    # Clean the project name
    project_name = project_name.strip()
    
    # Try different search queries
    queries = [
        f"{project_name} battery Australia",
        f"{project_name} energy storage Australia",
        f"{project_name} {state} Australia" if state != 'Unknown' else None
    ]
    
    for query in queries:
        if not query:
            continue
            
        print(f"  Searching: {query}")
        
        try:
            # Use OpenStreetMap Nominatim
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': query,
                'format': 'json',
                'limit': 1,
                'countrycodes': 'au'
            }
            headers = {'User-Agent': 'BatteryResearch/1.0'}
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            time.sleep(1)  # Respect rate limits
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    lat = float(data[0]['lat'])
                    lon = float(data[0]['lon'])
                    return lat, lon
        except Exception as e:
            print(f"  Error: {e}")
            continue
    
    return None, None

# Start researching
print(f"\nStarting research on {len(needs_research)} projects...")
print("Press Ctrl+C to stop at any time")
print("-" * 60)

success_count = 0
failed_count = 0

for i, project in enumerate(needs_research):
    idx = project['index']
    title = project['title']
    state = project['state']
    
    print(f"\n[{i+1}/{len(needs_research)}] {title}")
    print(f"  State: {state}")
    
    # Try to find coordinates
    lat, lon = find_coordinates(title, state)
    
    if lat is not None and lon is not None:
        print(f"  ✓ Found coordinates: ({lat:.6f}, {lon:.6f})")
        
        # Update the dataframe
        df.at[idx, 'latitude'] = lat
        df.at[idx, 'longitude'] = lon
        
        # Try to determine state if unknown
        if state == 'Unknown':
            # Simple state detection based on coordinates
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
            elif 144 < lon < 149 and -43 < lat < -39:
                df.at[idx, 'state'] = 'TAS'
            elif 149 < lon < 149.5 and -35.5 < lat < -35:
                df.at[idx, 'state'] = 'ACT'
        
        success_count += 1
        
        # Save progress every 10 projects
        if (i + 1) % 10 == 0:
            print(f"\nSaving progress...")
            df.to_csv("australia_battery_storage_with_coords.csv", index=False)
            print(f"  ✓ Saved {i+1} projects so far")
            print(f"  ✓ {success_count} successes, {failed_count} failures")
            
            # Ask if user wants to continue
            if (i + 1) < len(needs_research):
                try:
                    cont = input(f"\nContinue? (y/n): ")
                    if cont.lower() != 'y':
                        print("Stopping research.")
                        break
                except KeyboardInterrupt:
                    print("\nStopping research.")
                    break
    else:
        print(f"  ✗ Could not find coordinates")
        failed_count += 1

# Final save
print(f"\nSaving final results...")
df.to_csv("australia_battery_storage_with_coords.csv", index=False)

print("\n" + "="*60)
print("RESEARCH COMPLETE!")
print("="*60)

# Count final results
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

print(f"\nFinal results:")
print(f"  Total projects: {len(df)}")
print(f"  With valid coordinates: {valid_coords} ({valid_coords/len(df)*100:.1f}%)")
print(f"  Research session:")
print(f"    Successfully found: {success_count}")
print(f"    Failed to find: {failed_count}")
print(f"    Success rate: {success_count/(success_count+failed_count)*100:.1f}%" if (success_count+failed_count) > 0 else "    No projects researched")

print(f"\nTo create updated map:")
print("  python create_map_with_what_we_have.py")
print("  xdg-open CURRENT_MAP.html")

print(f"\nTo continue research later, run this script again.")