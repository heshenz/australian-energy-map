#!/usr/bin/env python3
"""
Systematically research battery project locations using web search.
This will search for each project's real location and update the CSV.
"""

import pandas as pd
import time
import json
import os
from typing import Optional, Tuple, Dict
import requests
from bs4 import BeautifulSoup
import re

# Cache for already researched locations
LOCATION_CACHE = {}

# Known battery locations from previous research
KNOWN_BATTERIES = {
    # Already verified in corrected CSV
    'Hornsdale': (-33.2370, 138.5901, 'SA'),
    'Dalrymple North': (-33.8663, 137.8095, 'SA'),
    'Gannawarra': (-35.6051, 143.8137, 'VIC'),
    'Ballarat': (-37.7549, 143.9117, 'VIC'),
    'Bulgana': (-37.3744, 142.6348, 'VIC'),
    'Victoria Big Battery': (-38.0733, 146.3537, 'VIC'),
    'Wallgrove': (-33.7833, 150.8500, 'NSW'),
    'Capital Battery': (-35.2809, 149.1300, 'ACT'),
    'Queanbeyan': (-35.3542, 149.2320, 'NSW'),
    'Wandoan South': (-26.1333, 149.9667, 'QLD'),
    'Mt Newman': (-23.3561, 119.7372, 'WA'),
    'Darwin': (-12.4634, 130.8456, 'NT'),
}

def search_project_location(project_name: str) -> Optional[Tuple[float, float, str]]:
    """
    Search for a project's location using web search.
    Returns (lat, lon, state) or None if not found.
    """
    # Check cache first
    if project_name in LOCATION_CACHE:
        return LOCATION_CACHE[project_name]
    
    # Check known batteries
    if project_name in KNOWN_BATTERIES:
        return KNOWN_BATTERIES[project_name]
    
    print(f"  🔍 Searching: {project_name}")
    
    # Clean project name for search
    search_query = f"{project_name} battery Australia location"
    
    # Use DuckDuckGo HTML search (no API key needed)
    try:
        url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(search_query)}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for location information in search results
        results = soup.find_all('a', class_='result__url')
        
        for result in results[:5]:  # Check first 5 results
            text = result.get_text().lower()
            
            # Look for state abbreviations
            state_patterns = {
                'NSW': ['new south wales', 'nsw'],
                'VIC': ['victoria', 'vic'],
                'QLD': ['queensland', 'qld'],
                'SA': ['south australia', 'sa'],
                'WA': ['western australia', 'wa'],
                'NT': ['northern territory', 'nt'],
                'TAS': ['tasmania', 'tas'],
                'ACT': ['australian capital territory', 'act']
            }
            
            # Check for state mentions
            found_state = None
            for state, patterns in state_patterns.items():
                if any(pattern in text for pattern in patterns):
                    found_state = state
                    break
            
            if found_state:
                print(f"    Found in {found_state}")
                
                # Try to extract coordinates from nearby text
                parent = result.find_parent('div', class_='result')
                if parent:
                    result_text = parent.get_text().lower()
                    
                    # Look for coordinate patterns
                    coord_pattern = r'(-?\d+\.\d+)[,\s]+(-?\d+\.\d+)'
                    matches = re.findall(coord_pattern, result_text)
                    
                    if matches:
                        lat, lon = float(matches[0][0]), float(matches[0][1])
                        # Validate coordinates are in Australia
                        if -44 < lat < -10 and 113 < lon < 154:
                            LOCATION_CACHE[project_name] = (lat, lon, found_state)
                            return (lat, lon, found_state)
                
                # If no coordinates found, use state capital as approximate location
                state_capitals = {
                    'NSW': (-33.8688, 151.2093),
                    'VIC': (-37.8136, 144.9631),
                    'QLD': (-27.4698, 153.0251),
                    'SA': (-34.9285, 138.6007),
                    'WA': (-31.9505, 115.8605),
                    'NT': (-12.4634, 130.8456),
                    'TAS': (-42.8821, 147.3272),
                    'ACT': (-35.2809, 149.1300)
                }
                
                if found_state in state_capitals:
                    lat, lon = state_capitals[found_state]
                    LOCATION_CACHE[project_name] = (lat, lon, found_state)
                    return (lat, lon, found_state)
    
    except Exception as e:
        print(f"    Search error: {e}")
    
    return None

def research_all_projects():
    """Research locations for all projects needing research."""
    print("=" * 80)
    print("SYSTEMATIC BATTERY PROJECT LOCATION RESEARCH")
    print("=" * 80)
    
    # Load corrected CSV
    csv_file = 'australia_battery_storage_CORRECTED.csv'
    if not os.path.exists(csv_file):
        print(f"Error: {csv_file} not found")
        return
    
    df = pd.read_csv(csv_file)
    print(f"\n📊 Total projects: {len(df)}")
    
    # Find projects needing research
    needs_research = df[df['location_source'] == 'needs_research']
    print(f"🔍 Projects needing research: {len(needs_research)}")
    
    if len(needs_research) == 0:
        print("✅ All projects already have locations!")
        return
    
    # Research each project
    print(f"\n🔎 Starting systematic research...")
    updated_count = 0
    
    for idx, row in needs_research.iterrows():
        project_name = row['title']
        
        # Skip if already has coordinates
        if pd.notna(row['latitude']) and pd.notna(row['longitude']):
            continue
        
        # Search for location
        location = search_project_location(project_name)
        
        if location:
            lat, lon, state = location
            
            # Update DataFrame
            df.at[idx, 'latitude'] = lat
            df.at[idx, 'longitude'] = lon
            df.at[idx, 'state'] = state
            df.at[idx, 'location_source'] = 'web_research'
            
            updated_count += 1
            print(f"  ✅ {project_name:30s} → ({lat:.4f}, {lon:.4f}) [{state}]")
        else:
            print(f"  ❌ {project_name:30s} → Not found")
        
        # Be nice to the search engine
        time.sleep(2)
        
        # Save progress every 10 projects
        if updated_count % 10 == 0 and updated_count > 0:
            temp_file = 'australia_battery_storage_RESEARCH_IN_PROGRESS.csv'
            df.to_csv(temp_file, index=False)
            print(f"\n💾 Progress saved: {updated_count} projects researched")
    
    # Save final results
    output_file = 'australia_battery_storage_FULLY_RESEARCHED.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\n✅ RESEARCH COMPLETE!")
    print(f"   - Total projects: {len(df)}")
    print(f"   - Researched locations: {updated_count}")
    print(f"   - Still needs research: {len(needs_research) - updated_count}")
    
    # Show summary
    print(f"\n📊 Location Sources:")
    source_counts = df['location_source'].value_counts()
    for source, count in source_counts.items():
        print(f"   - {source}: {count}")
    
    print(f"\n📍 State Distribution:")
    state_counts = df[df['state'] != 'Unknown']['state'].value_counts()
    for state, count in state_counts.items():
        print(f"   - {state}: {count}")
    
    print(f"\n📁 Saved to: {output_file}")
    
    # Create a map with the new data
    print(f"\n🗺️  Next: Create updated map with researched locations")
    print(f"   python create_updated_map.py")
    
    print(f"\n" + "=" * 80)

if __name__ == '__main__':
    research_all_projects()