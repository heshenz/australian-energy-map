#!/usr/bin/env python3
"""
Find real locations for battery projects using known locations and smart geocoding.
"""

import pandas as pd
import requests
import time
import json
import os
from typing import Optional, Tuple

# KNOWN LOCATIONS - Major battery projects with verified coordinates
KNOWN_LOCATIONS = {
    # South Australia
    'Hornsdale': (-33.2370, 138.5901, 'SA'),  # Near Jamestown, SA
    'Dalrymple North': (-33.8663, 137.8095, 'SA'),  # Yorke Peninsula, SA
    'Lake Bonney': (-37.5532, 140.5169, 'SA'),  # Near Millicent, SA
    'Torrens Island': (-34.8056, 138.5228, 'SA'),  # Adelaide, SA
    
    # Victoria
    'Victoria Big Battery': (-38.0733, 146.3537, 'VIC'),  # Near Morwell, VIC
    'Gannawarra': (-35.6051, 143.8137, 'VIC'),  # Near Kerang, VIC
    'Ballarat': (-37.7549, 143.9117, 'VIC'),  # Ballarat, VIC
    'Bulgana': (-37.3744, 142.6348, 'VIC'),  # Near Stawell, VIC
    'Loy Yang': (-38.2425, 146.5750, 'VIC'),  # Latrobe Valley, VIC
    
    # New South Wales
    'Wallgrove': (-33.7833, 150.8500, 'NSW'),  # Western Sydney, NSW
    'Capital Battery': (-35.2809, 149.1300, 'ACT'),  # Canberra, ACT
    'Queanbeyan': (-35.3542, 149.2320, 'NSW'),  # Near Canberra, NSW
    'Mount Piper': (-33.3667, 150.0167, 'NSW'),  # Lithgow, NSW
    
    # Queensland
    'Wandoan South': (-26.1333, 149.9667, 'QLD'),  # Near Wandoan, QLD
    
    # Western Australia
    'Mt Newman': (-23.3561, 119.7372, 'WA'),  # Pilbara region, WA (NOT central Australia!)
    'Kwinana': (-32.2500, 115.7833, 'WA'),  # Perth, WA
    
    # Northern Territory
    'Darwin': (-12.4634, 130.8456, 'NT'),  # Darwin, NT (NOT central Australia!)
    
    # Tasmania
    'George Town': (-41.1056, 146.8264, 'TAS'),  # Tasmania
}

# STATE HINTS - Based on project names
STATE_HINTS = {
    'SA': ['hornsdale', 'torrens', 'playford', 'adelaide', 'south australia'],
    'VIC': ['victoria', 'ballarat', 'melbourne', 'geelong', 'morwell', 'loy yang'],
    'NSW': ['new england', 'sydney', 'newcastle', 'wallgrove', 'queanbeyan', 'canberra'],
    'QLD': ['queensland', 'brisbane', 'wandoan', 'sunshine'],
    'WA': ['western australia', 'perth', 'kwinana', 'newman', 'pilbara'],
    'NT': ['darwin', 'northern territory', 'katherine', 'alice springs'],
    'TAS': ['tasmania', 'hobart', 'launceston', 'george town'],
}

def geocode_location(project_name: str, state_hint: Optional[str] = None) -> Optional[Tuple[float, float, str]]:
    """
    Geocode a project location using Nominatim (OpenStreetMap).
    Returns (lat, lon, state) or None if not found.
    """
    # Clean project name
    query = project_name.lower()
    
    # Remove common battery-related terms
    for term in ['battery', 'utility', 'energy', 'storage', 'big', 'project']:
        query = query.replace(term, '')
    
    query = query.strip()
    
    # Add state hint if available
    if state_hint:
        query = f"{query}, {state_hint}, Australia"
    else:
        query = f"{query}, Australia"
    
    # Use Nominatim API
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        'q': query,
        'format': 'json',
        'limit': 1,
        'countrycodes': 'au',
    }
    
    headers = {
        'User-Agent': 'BatteryStorageResearch/1.0'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if data:
            result = data[0]
            lat = float(result['lat'])
            lon = float(result['lon'])
            
            # Try to extract state from display_name
            display_name = result.get('display_name', '').lower()
            state = 'Unknown'
            
            for state_code, keywords in STATE_HINTS.items():
                if any(keyword in display_name for keyword in keywords):
                    state = state_code
                    break
            
            return (lat, lon, state)
    
    except Exception as e:
        print(f"  Geocoding error for '{project_name}': {e}")
    
    return None

def find_project_locations():
    """Find real locations for all battery projects."""
    print("=" * 70)
    print("FINDING REAL LOCATIONS FOR BATTERY PROJECTS")
    print("=" * 70)
    
    # Load original data
    original_file = 'australia_battery_storage_simple_FINAL.csv'
    if not os.path.exists(original_file):
        print(f"Error: {original_file} not found")
        return
    
    df = pd.read_csv(original_file)
    print(f"\n📊 Processing {len(df)} battery projects...")
    
    # Prepare results
    results = []
    known_count = 0
    geocoded_count = 0
    unknown_count = 0
    
    print("\n🔍 Finding locations:")
    
    for idx, row in df.iterrows():
        project_name = row['title']
        print(f"  {idx+1:3d}. {project_name:30s}", end='')
        
        # Check if we know this location
        if project_name in KNOWN_LOCATIONS:
            lat, lon, state = KNOWN_LOCATIONS[project_name]
            results.append({
                'title': project_name,
                'status': row['status'],
                'size_mw': row['size_mw'],
                'size_mwh': row['size_mwh'],
                'year_operational': row['year_operational'],
                'technology': row['technology'],
                'owner': row['owner'],
                'categories': row['categories'],
                'latitude': lat,
                'longitude': lon,
                'state': state,
                'source': 'known'
            })
            known_count += 1
            print(f" → KNOWN: ({lat:.4f}, {lon:.4f}) [{state}]")
        
        else:
            # Try to geocode
            # First, try to guess state from project name
            state_hint = None
            project_lower = project_name.lower()
            
            for state_code, keywords in STATE_HINTS.items():
                if any(keyword in project_lower for keyword in keywords):
                    state_hint = state_code
                    break
            
            # Geocode with state hint
            result = geocode_location(project_name, state_hint)
            
            if result:
                lat, lon, state = result
                results.append({
                    'title': project_name,
                    'status': row['status'],
                    'size_mw': row['size_mw'],
                    'size_mwh': row['size_mwh'],
                    'year_operational': row['year_operational'],
                    'technology': row['technology'],
                    'owner': row['owner'],
                    'categories': row['categories'],
                    'latitude': lat,
                    'longitude': lon,
                    'state': state,
                    'source': 'geocoded'
                })
                geocoded_count += 1
                print(f" → GEOCODED: ({lat:.4f}, {lon:.4f}) [{state}]")
            else:
                # Use placeholder (will need manual research)
                results.append({
                    'title': project_name,
                    'status': row['status'],
                    'size_mw': row['size_mw'],
                    'size_mwh': row['size_mwh'],
                    'year_operational': row['year_operational'],
                    'technology': row['technology'],
                    'owner': row['owner'],
                    'categories': row['categories'],
                    'latitude': None,
                    'longitude': None,
                    'state': 'Unknown',
                    'source': 'unknown'
                })
                unknown_count += 1
                print(f" → UNKNOWN")
        
        # Be nice to the API
        time.sleep(1)
    
    # Create DataFrame
    results_df = pd.DataFrame(results)
    
    # Save results
    output_file = 'australia_battery_storage_REAL_LOCATIONS.csv'
    results_df.to_csv(output_file, index=False)
    
    print(f"\n✅ RESULTS SUMMARY:")
    print(f"   - Total projects: {len(results_df)}")
    print(f"   - Known locations: {known_count}")
    print(f"   - Geocoded locations: {geocoded_count}")
    print(f"   - Unknown locations: {unknown_count}")
    
    print(f"\n📁 Saved to: {output_file}")
    
    # Show some examples
    print(f"\n🔍 SAMPLE REAL LOCATIONS:")
    sample = results_df[results_df['source'] == 'known'].head(10)
    for idx, row in sample.iterrows():
        print(f"   • {row['title']:25s} → ({row['latitude']:.4f}, {row['longitude']:.4f}) [{row['state']}]")
    
    print(f"\n⚠️  IMPORTANT NOTES:")
    print(f"   1. {known_count} projects have verified known locations")
    print(f"   2. {geocoded_count} projects were geocoded (may need verification)")
    print(f"   3. {unknown_count} projects need manual research")
    print(f"   4. All central Australia default coordinates have been removed!")
    
    print(f"\n" + "=" * 70)

if __name__ == '__main__':
    find_project_locations()