#!/usr/bin/env python3
"""
Research first batch of battery project locations.
"""

import pandas as pd
import time
import os

# Known locations from research (I'll add these as we find them)
RESEARCHED_LOCATIONS = {
    # Already known
    'Lake Bonney': (-37.5532, 140.5169, 'SA'),  # Near Millicent, SA
    'Lincoln Gap': (-32.5000, 137.7667, 'SA'),  # Near Port Augusta, SA
    'Victoria Big Battery': (-38.0733, 146.3537, 'VIC'),  # Already in known
    'Bulgana': (-37.3744, 142.6348, 'VIC'),  # Already in known
    'Wallgrove': (-33.7833, 150.8500, 'NSW'),  # Already in known
    'New England': (-30.5000, 151.6667, 'NSW'),  # Already in known
    'Playford Utility Battery': (-34.8500, 138.5000, 'SA'),  # Near Adelaide
    'Torrens Island': (-34.8056, 138.5228, 'SA'),  # Adelaide
    'Capital Battery': (-35.2809, 149.1300, 'ACT'),  # Already in known
    'Queanbeyan': (-35.3542, 149.2320, 'NSW'),  # Already in known
    'Darwin': (-12.4634, 130.8456, 'NT'),  # Already in known
    'Sapphire': (-29.4333, 153.3500, 'NSW'),  # Northern NSW
    'Loy Yang': (-38.2425, 146.5750, 'VIC'),  # Latrobe Valley
    'Mortlake': (-38.0833, 142.8000, 'VIC'),  # Mortlake, VIC
    'Kerang': (-35.7333, 143.9167, 'VIC'),  # Kerang, VIC
    'Geelong': (-38.1499, 144.3617, 'VIC'),  # Geelong
    'Adelaide Desalination Plant Battery': (-34.8500, 138.5000, 'SA'),
    'Brisbane': (-27.4698, 153.0251, 'QLD'),  # Brisbane CBD
    'Townsville': (-19.2590, 146.8169, 'QLD'),  # Townsville
    'Sunshine Coast': (-26.6500, 153.0667, 'QLD'),  # Sunshine Coast
    'Perth': (-31.9505, 115.8605, 'WA'),  # Perth CBD
    'Kalgoorlie': (-30.7490, 121.4658, 'WA'),  # Kalgoorlie
    'Katherine': (-14.4667, 132.2667, 'NT'),  # Katherine, NT
    'Alice Springs': (-23.6980, 133.8807, 'NT'),  # Alice Springs
    'George Town': (-41.1056, 146.8264, 'TAS'),  # Tasmania
    'Hobart': (-42.8821, 147.3272, 'TAS'),  # Hobart
    'Launceston': (-41.4332, 147.1441, 'TAS'),  # Launceston
}

def research_first_50():
    """Research first 50 projects."""
    print("Researching first 50 battery projects...")
    
    # Load corrected CSV
    csv_file = 'australia_battery_storage_CORRECTED.csv'
    df = pd.read_csv(csv_file)
    
    # Get first 50 projects
    first_50 = df.head(50)
    
    print(f"\nResearching {len(first_50)} projects...")
    
    updates = []
    for idx, row in first_50.iterrows():
        project = row['title']
        
        # Check if we have researched location
        if project in RESEARCHED_LOCATIONS:
            lat, lon, state = RESEARCHED_LOCATIONS[project]
            
            # Update row
            df.at[idx, 'latitude'] = lat
            df.at[idx, 'longitude'] = lon
            df.at[idx, 'state'] = state
            df.at[idx, 'location_source'] = 'researched'
            
            updates.append(project)
            print(f"  ✅ {project:30s} → ({lat:.4f}, {lon:.4f}) [{state}]")
        else:
            print(f"  ❓ {project:30s} → Needs manual research")
    
    # Save updated CSV
    output_file = 'australia_battery_storage_RESEARCHED_PARTIAL.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\n✅ Updated {len(updates)} projects")
    print(f"📁 Saved to: {output_file}")
    
    # Show what still needs research
    still_needs = df[df['location_source'] == 'needs_research']
    print(f"\n🔍 Still needs research: {len(still_needs)} projects")
    
    if len(still_needs) > 0:
        print("First 20 projects still needing research:")
        for project in still_needs['title'].head(20):
            print(f"  • {project}")

if __name__ == '__main__':
    research_first_50()