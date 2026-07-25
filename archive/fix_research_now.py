#!/usr/bin/env python3
"""
Fix the research - find real coordinates for projects with placeholder coordinates.
"""

import csv
import requests
import time
import json
from datetime import datetime

print("="*60)
print("FIXING BATTERY RESEARCH")
print("="*60)
print("Finding real coordinates for projects with placeholder coordinates")
print("="*60)

# Read the CSV file
input_file = "australia_battery_storage_with_coords.csv"
output_file = "australia_battery_storage_FIXED.csv"
backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

# Read all data
data = []
with open(input_file, 'r') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for row in reader:
        data.append(row)

print(f"Loaded {len(data)} projects")

# Identify projects with suspicious coordinates
projects_to_fix = []
for i, row in enumerate(data):
    lat = row.get('latitude', '').strip()
    lon = row.get('longitude', '').strip()
    title = row.get('title', '').strip()
    state = row.get('state', 'Unknown').strip()
    
    if lat and lon:
        try:
            lat_val = float(lat)
            lon_val = float(lon)
            # Check if in suspicious area (middle of Australia placeholder)
            if (-26 < lat_val < -24) and (134 < lon_val < 136):
                projects_to_fix.append({
                    'index': i,
                    'title': title,
                    'state': state,
                    'current_lat': lat_val,
                    'current_lon': lon_val
                })
        except:
            pass

print(f"\nFound {len(projects_to_fix)} projects with placeholder coordinates")
print(f"That's {len(projects_to_fix)/len(data)*100:.1f}% of all projects")

if not projects_to_fix:
    print("No projects need fixing!")
    exit()

# Simple geocoding function
def search_location(project_name, state):
    """Search for a project location."""
    
    # Clean up the project name
    project_name = project_name.replace('  ', ' ').strip()
    
    # Try different search queries
    queries = []
    
    # Add state if known
    if state != 'Unknown':
        queries.append(f"{project_name} {state} Australia")
        queries.append(f"{project_name} battery {state} Australia")
    
    # General queries
    queries.append(f"{project_name} battery Australia")
    queries.append(f"{project_name} energy storage Australia")
    queries.append(f"{project_name} Australia")
    
    for query in queries:
        print(f"  Trying: {query}")
        
        try:
            # Use OpenStreetMap Nominatim
            url = "https://nominatim.openstreetmap.org/search"
            params = {
                'q': query,
                'format': 'json',
                'limit': 1,
                'countrycodes': 'au'
            }
            headers = {
                'User-Agent': 'AustralianBatteryResearch/1.0 (contact@example.com)'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            time.sleep(1)  # Respect rate limits
            
            if response.status_code == 200:
                result = response.json()
                if result:
                    lat = float(result[0]['lat'])
                    lon = float(result[0]['lon'])
                    
                    # Check if this is a reasonable location (not in the ocean, not placeholder)
                    # Australia is roughly between 110°E and 155°E, 10°S and 45°S
                    if 110 <= lon <= 155 and -45 <= lat <= -10:
                        print(f"    Found: ({lat:.4f}, {lon:.4f})")
                        return lat, lon
        except Exception as e:
            print(f"    Error: {e}")
            continue
    
    return None, None

# Start fixing projects
print(f"\nStarting to fix {len(projects_to_fix)} projects...")
print("Press Ctrl+C to stop at any time")
print("-" * 60)

fixed_count = 0
failed_count = 0
results = []

for i, project in enumerate(projects_to_fix):
    idx = project['index']
    title = project['title']
    state = project['state']
    
    print(f"\n[{i+1}/{len(projects_to_fix)}] {title}")
    print(f"  Current: ({project['current_lat']:.4f}, {project['current_lon']:.4f})")
    print(f"  State: {state}")
    
    # Search for real location
    new_lat, new_lon = search_location(title, state)
    
    if new_lat is not None and new_lon is not None:
        # Update the data
        data[idx]['latitude'] = str(new_lat)
        data[idx]['longitude'] = str(new_lon)
        
        # Try to determine state from coordinates
        if state == 'Unknown':
            # Simple state detection
            if 141 < new_lon < 154 and -37.5 < new_lat < -28:
                data[idx]['state'] = 'NSW'
            elif 140.5 < new_lon < 150 and -39 < new_lat < -33.5:
                data[idx]['state'] = 'VIC'
            elif 153 < new_lon < 154 and -29 < new_lat < -27.5:
                data[idx]['state'] = 'QLD'
            elif 113 < new_lon < 129 and -35 < new_lat < -13:
                data[idx]['state'] = 'WA'
            elif 129 < new_lon < 141 and -26 < new_lat < -10:
                data[idx]['state'] = 'NT'
            elif 136 < new_lon < 141 and -38 < new_lat < -26:
                data[idx]['state'] = 'SA'
            elif 144 < new_lon < 149 and -43 < new_lat < -39:
                data[idx]['state'] = 'TAS'
            elif 149 < new_lon < 149.5 and -35.5 < new_lat < -35:
                data[idx]['state'] = 'ACT'
        
        fixed_count += 1
        result = 'SUCCESS'
    else:
        print(f"  Could not find location")
        failed_count += 1
        result = 'FAILED'
    
    results.append({
        'project': title,
        'result': result,
        'new_lat': new_lat,
        'new_lon': new_lon,
        'timestamp': datetime.now().isoformat()
    })
    
    # Save progress every 10 projects
    if (i + 1) % 10 == 0:
        print(f"\nSaving progress...")
        
        # Create backup
        with open(backup_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        
        print(f"  Backup saved to {backup_file}")
        print(f"  Fixed so far: {fixed_count}/{i+1}")
        
        # Ask if user wants to continue
        if (i + 1) < len(projects_to_fix):
            try:
                cont = input(f"\nContinue with next 10 projects? (y/n): ")
                if cont.lower() != 'y':
                    print("Stopping research.")
                    break
            except KeyboardInterrupt:
                print("\nStopped by user.")
                break
            except EOFError:
                print("\nStopped.")
                break

# Final save
print(f"\nSaving final results...")

# Save fixed data
with open(output_file, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)

print(f"✓ Fixed data saved to {output_file}")

# Save results log
results_file = f"fix_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
with open(results_file, 'w', newline='') as f:
    fieldnames = ['project', 'result', 'new_lat', 'new_lon', 'timestamp']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

print(f"✓ Results log saved to {results_file}")

print("\n" + "="*60)
print("FIX COMPLETE!")
print("="*60)

print(f"\nResults:")
print(f"  Successfully fixed: {fixed_count}")
print(f"  Failed to fix: {failed_count}")
print(f"  Success rate: {fixed_count/len(projects_to_fix)*100:.1f}%")

print(f"\nNext steps:")
print(f"1. Check the fixed data: {output_file}")
print(f"2. Create a new map with the fixed data")
print(f"3. Manually research any failed projects")

print(f"\nTo create a map with the fixed data, run:")
print(f"  cp {output_file} australia_battery_storage_with_coords.csv")
print(f"  python3 create_map_with_what_we_have.py")
print(f"  xdg-open CURRENT_MAP.html")