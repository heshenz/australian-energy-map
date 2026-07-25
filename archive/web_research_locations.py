#!/usr/bin/env python3
"""
Use web search to find battery project locations.
"""

import pandas as pd
import time
import os
import subprocess
import json

def search_with_duckduckgo(project_name):
    """Search for project location using DuckDuckGo."""
    # Clean project name
    search_term = f"{project_name} battery Australia location site:.au"
    
    # Use curl to search (simpler than Python requests)
    cmd = f"curl -s -A 'Mozilla/5.0' 'https://html.duckduckgo.com/html/?q={search_term}' | grep -i 'south australia\\|victoria\\|queensland\\|new south wales\\|western australia\\|northern territory\\|tasmania' | head -3"
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        output = result.stdout.lower()
        
        # Check for state mentions
        states = {
            'SA': ['south australia', ' sa ', 'adelaide'],
            'VIC': ['victoria', ' vic ', 'melbourne'],
            'NSW': ['new south wales', ' nsw ', 'sydney'],
            'QLD': ['queensland', ' qld ', 'brisbane'],
            'WA': ['western australia', ' wa ', 'perth'],
            'NT': ['northern territory', ' nt ', 'darwin'],
            'TAS': ['tasmania', ' tas ', 'hobart'],
            'ACT': ['australian capital territory', ' act ', 'canberra']
        }
        
        for state_code, keywords in states.items():
            if any(keyword in output for keyword in keywords):
                return state_code
        
    except Exception as e:
        pass
    
    return None

def get_coordinates_for_state(state):
    """Get approximate coordinates for a state."""
    state_coords = {
        'SA': (-34.9285, 138.6007),  # Adelaide
        'VIC': (-37.8136, 144.9631),  # Melbourne
        'NSW': (-33.8688, 151.2093),  # Sydney
        'QLD': (-27.4698, 153.0251),  # Brisbane
        'WA': (-31.9505, 115.8605),  # Perth
        'NT': (-12.4634, 130.8456),  # Darwin
        'TAS': (-42.8821, 147.3272),  # Hobart
        'ACT': (-35.2809, 149.1300),  # Canberra
    }
    return state_coords.get(state, (-25.2744, 133.7751))  # Default: center of Australia

def research_projects_batch(project_list):
    """Research a batch of projects."""
    print(f"\n🔍 Researching {len(project_list)} projects...")
    
    results = {}
    for i, project in enumerate(project_list, 1):
        print(f"  {i:3d}. {project:40s}", end='')
        
        # Search for state
        state = search_with_duckduckgo(project)
        
        if state:
            lat, lon = get_coordinates_for_state(state)
            results[project] = (lat, lon, state)
            print(f" → Found in {state}")
        else:
            results[project] = (None, None, 'Unknown')
            print(f" → Not found")
        
        # Be nice to the search engine
        time.sleep(1)
    
    return results

def main():
    """Main research function."""
    print("=" * 80)
    print("WEB RESEARCH FOR BATTERY PROJECT LOCATIONS")
    print("=" * 80)
    
    # Load data
    csv_file = 'australia_battery_storage_RESEARCHED_PARTIAL.csv'
    if not os.path.exists(csv_file):
        csv_file = 'australia_battery_storage_CORRECTED.csv'
    
    df = pd.read_csv(csv_file)
    print(f"\n📊 Total projects: {len(df)}")
    
    # Find projects still needing research
    needs_research = df[df['location_source'] == 'needs_research']
    print(f"🔍 Projects needing research: {len(needs_research)}")
    
    if len(needs_research) == 0:
        print("✅ All projects already have locations!")
        return
    
    # Get list of projects to research
    projects_to_research = needs_research['title'].tolist()
    
    # Research in batches of 20
    batch_size = 20
    all_results = {}
    
    for i in range(0, len(projects_to_research), batch_size):
        batch = projects_to_research[i:i+batch_size]
        print(f"\n📦 Batch {i//batch_size + 1}: {len(batch)} projects")
        
        batch_results = research_projects_batch(batch)
        all_results.update(batch_results)
        
        # Update DataFrame with batch results
        for project, (lat, lon, state) in batch_results.items():
            if state != 'Unknown' and lat is not None:
                idx = df[df['title'] == project].index[0]
                df.at[idx, 'latitude'] = lat
                df.at[idx, 'longitude'] = lon
                df.at[idx, 'state'] = state
                df.at[idx, 'location_source'] = 'web_research'
        
        # Save progress
        temp_file = f'australia_battery_storage_RESEARCH_BATCH_{i//batch_size + 1}.csv'
        df.to_csv(temp_file, index=False)
        print(f"💾 Progress saved: {temp_file}")
        
        # Take a longer break between batches
        if i + batch_size < len(projects_to_research):
            print(f"\n⏸️  Taking a break...")
            time.sleep(5)
    
    # Save final results
    output_file = 'australia_battery_storage_WEB_RESEARCHED.csv'
    df.to_csv(output_file, index=False)
    
    # Statistics
    researched = df[df['location_source'] == 'web_research']
    known = df[df['location_source'] == 'known_real']
    still_unknown = df[df['location_source'] == 'needs_research']
    
    print(f"\n✅ RESEARCH COMPLETE!")
    print(f"📊 Results:")
    print(f"   - Total projects: {len(df)}")
    print(f"   - Previously known: {len(known)}")
    print(f"   - Newly researched: {len(researched)}")
    print(f"   - Still unknown: {len(still_unknown)}")
    
    print(f"\n📍 State Distribution:")
    state_counts = df[df['state'] != 'Unknown']['state'].value_counts()
    for state, count in state_counts.items():
        print(f"   - {state}: {count}")
    
    print(f"\n📁 Saved to: {output_file}")
    
    if len(still_unknown) > 0:
        print(f"\n⚠️  Projects still needing manual research:")
        for project in still_unknown['title'].head(10):
            print(f"   • {project}")
        if len(still_unknown) > 10:
            print(f"   ... and {len(still_unknown) - 10} more")
    
    print(f"\n" + "=" * 80)

if __name__ == '__main__':
    main()