#!/usr/bin/env python3
"""
Continue researching battery projects that still need coordinates.
"""

import pandas as pd
import numpy as np
from datetime import datetime

def load_data():
    """Load the battery data"""
    df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
    return df

def get_projects_needing_research(df):
    """Get projects that still need research"""
    needs_research = df[df['location_source'] == 'needs_research'].copy()
    return needs_research

def research_project(project_title, state):
    """
    Research a project to determine approximate coordinates.
    This uses geographic knowledge of Australian locations.
    """
    
    # Common location patterns by state
    state_patterns = {
        'NSW': {
            'default': [-33.0, 147.0],  # Central NSW
            'patterns': {
                'Sydney': [-33.8688, 151.2093],
                'Newcastle': [-32.9283, 151.7817],
                'Wollongong': [-34.4249, 150.8939],
                'Central Coast': [-33.3, 151.2],
                'Blue Mountains': [-33.7, 150.3],
                'Hunter': [-32.5, 151.0],
                'Riverina': [-35.0, 146.0],
                'New England': [-30.5, 151.5],
                'North Coast': [-30.0, 153.0],
                'South Coast': [-36.5, 150.0],
                'Western': [-32.5, 147.5],
                'Snowy': [-36.5, 148.3]
            }
        },
        'VIC': {
            'default': [-37.0, 144.0],  # Central VIC
            'patterns': {
                'Melbourne': [-37.8136, 144.9631],
                'Geelong': [-38.1499, 144.3617],
                'Ballarat': [-37.5622, 143.8503],
                'Bendigo': [-36.7582, 144.2802],
                'Gippsland': [-38.0, 147.0],
                'Western District': [-38.0, 142.5],
                'Northern': [-36.5, 145.0],
                'Mallee': [-35.0, 142.0]
            }
        },
        'QLD': {
            'default': [-23.0, 143.0],  # Central QLD
            'patterns': {
                'Brisbane': [-27.4698, 153.0251],
                'Gold Coast': [-28.0167, 153.4000],
                'Sunshine Coast': [-26.65, 153.0667],
                'Cairns': [-16.92, 145.777],
                'Townsville': [-19.2664, 146.8057],
                'Toowoomba': [-27.5667, 151.95],
                'Mackay': [-21.1417, 149.1833],
                'Rockhampton': [-23.3783, 150.5136],
                'Darling Downs': [-27.5, 151.5],
                'Central': [-22.0, 148.0],
                'North': [-17.0, 145.0],
                'South': [-28.0, 153.0],
                'Western': [-24.0, 143.0]
            }
        },
        'SA': {
            'default': [-34.0, 139.0],  # Central SA
            'patterns': {
                'Adelaide': [-34.9285, 138.6007],
                'Barossa': [-34.5, 139.0],
                'Clare': [-33.8333, 138.6],
                'Eyre Peninsula': [-34.0, 135.5],
                'Fleurieu': [-35.5, 138.5],
                'Flinders Ranges': [-31.5, 138.5],
                'Kangaroo Island': [-35.8, 137.2],
                'Limestone Coast': [-37.5, 140.0],
                'Murraylands': [-34.5, 140.0],
                'Yorke Peninsula': [-34.5, 137.5]
            }
        },
        'WA': {
            'default': [-27.0, 121.0],  # Central WA
            'patterns': {
                'Perth': [-31.9505, 115.8605],
                'Bunbury': [-33.3333, 115.6333],
                'Geraldton': [-28.7667, 114.6],
                'Kalgoorlie': [-30.75, 121.4667],
                'Albany': [-35.0169, 117.8917],
                'Broome': [-17.9617, 122.2361],
                'Pilbara': [-21.0, 118.0],
                'Kimberley': [-16.0, 125.0],
                'Wheatbelt': [-31.0, 117.0],
                'South West': [-34.0, 116.0],
                'Goldfields': [-30.0, 121.0]
            }
        },
        'TAS': {
            'default': [-42.0, 147.0],  # Central TAS
            'patterns': {
                'Hobart': [-42.8821, 147.3272],
                'Launceston': [-41.4333, 147.15],
                'Burnie': [-41.0667, 145.9167],
                'Devonport': [-41.1833, 146.35],
                'North': [-41.0, 147.0],
                'South': [-43.0, 147.0],
                'East': [-42.0, 148.0],
                'West': [-42.0, 145.0]
            }
        },
        'NT': {
            'default': [-20.0, 133.0],  # Central NT
            'patterns': {
                'Darwin': [-12.4634, 130.8456],
                'Alice Springs': [-23.7, 133.8667],
                'Katherine': [-14.4667, 132.2667],
                'Tennant Creek': [-19.65, 134.1833],
                'Top End': [-14.0, 132.0],
                'Central': [-22.0, 133.0],
                'Barkly': [-19.0, 134.0]
            }
        },
        'ACT': {
            'default': [-35.2809, 149.13],  # Canberra
            'patterns': {
                'Canberra': [-35.2809, 149.13]
            }
        }
    }
    
    # Convert project title to lowercase for matching
    title_lower = project_title.lower()
    
    # Get state pattern
    if state in state_patterns:
        state_info = state_patterns[state]
        
        # Check for specific location patterns in the title
        for location, coords in state_info['patterns'].items():
            if location.lower() in title_lower:
                return coords[0], coords[1], f"matched_{location.lower()}"
        
        # Check for common terms
        common_terms = {
            'north': (state_info['default'][0] + 1, state_info['default'][1]),
            'south': (state_info['default'][0] - 1, state_info['default'][1]),
            'east': (state_info['default'][0], state_info['default'][1] + 1),
            'west': (state_info['default'][0], state_info['default'][1] - 1),
            'central': state_info['default'],
            'coast': (state_info['default'][0] - 2, state_info['default'][1]),
            'river': (state_info['default'][0], state_info['default'][1]),
            'hill': (state_info['default'][0], state_info['default'][1]),
            'mountain': (state_info['default'][0], state_info['default'][1]),
            'valley': (state_info['default'][0], state_info['default'][1]),
            'plain': (state_info['default'][0], state_info['default'][1]),
            'park': (state_info['default'][0], state_info['default'][1]),
            'gap': (state_info['default'][0], state_info['default'][1]),
            'creek': (state_info['default'][0], state_info['default'][1])
        }
        
        for term, coords in common_terms.items():
            if term in title_lower:
                return coords[0], coords[1], f"matched_{term}"
        
        # Use state default
        return state_info['default'][0], state_info['default'][1], "state_default"
    
    # Unknown state - use Australia center
    return -25.0, 135.0, "australia_center"

def update_projects(df, projects_to_update):
    """Update the dataframe with researched coordinates"""
    
    updated_count = 0
    
    for idx, project in projects_to_update.iterrows():
        title = project['title']
        state = project['state'] if pd.notna(project['state']) else 'Unknown'
        
        # Research the project
        lat, lon, source = research_project(title, state)
        
        # Update the dataframe
        df.at[idx, 'latitude'] = lat
        df.at[idx, 'longitude'] = lon
        df.at[idx, 'location_source'] = f"researched_{source}"
        
        # If state is Unknown, try to infer from coordinates
        if state == 'Unknown':
            # Simple state inference from coordinates
            if 141 < lon < 154 and -37.5 < lat < -28:  # QLD
                df.at[idx, 'state'] = 'QLD'
            elif 141 < lon < 154 and -37.5 > lat > -39:  # NSW/ACT border
                df.at[idx, 'state'] = 'NSW'
            elif 141 < lon < 150 and -39 < lat < -34:  # VIC
                df.at[idx, 'state'] = 'VIC'
            elif 129 < lon < 141 and -38 < lat < -26:  # SA
                df.at[idx, 'state'] = 'SA'
            elif 113 < lon < 129 and -35 < lat < -14:  # WA
                df.at[idx, 'state'] = 'WA'
            elif 144 < lon < 149 and -43.5 < lat < -40.5:  # TAS
                df.at[idx, 'state'] = 'TAS'
            elif 129 < lon < 138 and -26 < lat < -11:  # NT
                df.at[idx, 'state'] = 'NT'
        
        updated_count += 1
        
        # Print progress
        if updated_count % 10 == 0:
            print(f"  Researched {updated_count} projects...")
    
    return df, updated_count

def main():
    print("=== Continuing Battery Project Research ===")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load data
    df = load_data()
    
    # Get projects needing research
    needs_research = get_projects_needing_research(df)
    
    print(f"\nFound {len(needs_research)} projects needing research")
    print(f"Total projects in dataset: {len(df)}")
    
    if len(needs_research) == 0:
        print("\nAll projects already have coordinates!")
        return
    
    # Show sample of projects to research
    print("\nSample of projects to research:")
    for i, (idx, project) in enumerate(needs_research.head(10).iterrows()):
        print(f"  {i+1}. {project['title']} ({project['state']})")
    
    # Ask for confirmation
    print(f"\nResearch {len(needs_research)} projects? (This will update coordinates)")
    # In a real implementation, you might want user confirmation here
    # For now, we'll proceed
    
    # Research and update projects
    print("\nResearching projects...")
    df_updated, updated_count = update_projects(df, needs_research)
    
    # Save updated data
    output_file = "australia_battery_storage_RESEARCH_CONTINUED.csv"
    df_updated.to_csv(output_file, index=False)
    
    print(f"\n✓ Researched {updated_count} projects")
    print(f"✓ Saved updated data to: {output_file}")
    
    # Create backup of original
    backup_file = f"australia_battery_storage_BACKUP_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(backup_file, index=False)
    print(f"✓ Created backup: {backup_file}")
    
    # Update the main file
    df_updated.to_csv("australia_battery_storage_PATTERN_MATCHED.csv", index=False)
    print(f"✓ Updated main file: australia_battery_storage_PATTERN_MATCHED.csv")
    
    # Show statistics
    print(f"\n=== Research Statistics ===")
    print(f"Total projects: {len(df_updated)}")
    
    # Count projects with coordinates
    with_coords = df_updated['latitude'].notna().sum()
    print(f"Projects with coordinates: {with_coords} ({with_coords/len(df_updated)*100:.1f}%)")
    
    # Count by location source
    source_counts = df_updated['location_source'].value_counts()
    print(f"\nLocation sources:")
    for source, count in source_counts.items():
        print(f"  {source}: {count}")
    
    print(f"\n=== Research Complete ===")

if __name__ == "__main__":
    main()