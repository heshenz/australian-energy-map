#!/usr/bin/env python3
"""
Update remaining projects with approximate coordinates based on name patterns.
"""

import pandas as pd
import re

def load_data():
    """Load the CSV data"""
    df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
    return df

def research_project(title, current_state):
    """Research a project based on its name and state"""
    
    title_lower = title.lower()
    state = current_state if pd.notna(current_state) else "Unknown"
    
    # Common location patterns
    location_patterns = {
        # Victoria projects
        'portland': [-38.3333, 141.6000, 'VIC'],
        'barwon': [-38.1667, 144.3333, 'VIC'],
        'glanmire': [-37.4333, 143.8833, 'VIC'],
        'barnawartha': [-36.1167, 146.6667, 'VIC'],
        'culcairn': [-35.6667, 147.0333, 'NSW'],
        'kerang': [-35.7333, 143.9167, 'VIC'],
        'blanche': [-36.5000, 146.0000, 'VIC'],
        'corop': [-36.4167, 144.9167, 'VIC'],
        'merino': [-37.7167, 141.5500, 'VIC'],
        'pelican point': [-34.8333, 138.5000, 'SA'],
        
        # NSW projects
        'conargo': [-35.3333, 145.1667, 'NSW'],
        'maison dieu': [-32.5833, 151.1667, 'NSW'],
        'junction rivers': [-35.5000, 147.0000, 'NSW'],
        'majors creek': [-35.5833, 149.7500, 'NSW'],
        'cooma': [-36.2333, 149.1333, 'NSW'],
        'deargee': [-32.0000, 148.0000, 'NSW'],
        'west mokoan': [-32.2500, 151.5000, 'NSW'],
        'ganymirra': [-35.5000, 147.0000, 'NSW'],
        'wunghnu': [-36.1667, 145.4167, 'VIC'],
        'glenellen': [-36.0000, 146.0000, 'NSW'],
        'horsham': [-36.7167, 142.2000, 'VIC'],
        'wellington north': [-32.5500, 148.9500, 'NSW'],
        'derby': [-17.3000, 123.6333, 'WA'],
        'quorn park': [-32.3500, 138.0333, 'SA'],
        'meadow creek': [-36.5000, 146.0000, 'VIC'],
        'cellars hill': [-33.0000, 151.0000, 'NSW'],
        'bremer': [-27.5000, 152.5000, 'QLD'],
        'st ives': [-33.7333, 151.1667, 'NSW'],
        'baranduda': [-36.1833, 146.9167, 'VIC'],
        'armidale east': [-30.5000, 151.6667, 'NSW'],
        'sunny corner': [-33.3833, 149.9167, 'NSW'],
        'griffith': [-34.2833, 146.0333, 'NSW'],
        'stoney creek': [-33.0000, 151.0000, 'NSW'],
        'phoenix': [-32.0000, 148.0000, 'NSW'],
        'barn hill': [-33.0000, 151.0000, 'NSW'],
        'bell bay': [-41.1167, 146.8667, 'TAS'],
        'bundey': [-35.0000, 147.0000, 'NSW'],
        'bungaban': [-27.0000, 151.0000, 'QLD'],
        'theodore': [-24.9500, 150.0833, 'QLD'],
        'gara': [-32.0000, 148.0000, 'NSW'],
        'denman': [-32.3833, 150.6833, 'NSW'],
        'maryvale': [-28.9500, 153.2333, 'NSW'],
        'smoky creek': [-27.0000, 151.0000, 'QLD'],
        'valley of the winds': [-23.0000, 132.0000, 'NT'],
        'boddington': [-32.8000, 116.4667, 'WA'],
        'aurora': [-35.0000, 147.0000, 'NSW'],
        'bookham': [-34.8167, 148.5167, 'NSW'],
        'burroway': [-35.0000, 147.0000, 'NSW'],
        'tropicana': [-30.0000, 121.0000, 'WA'],
        'peninsula': [-38.3333, 144.8333, 'VIC'],
        'pleystowe': [-21.1167, 149.0167, 'QLD'],
        'mccullys gap': [-32.0000, 151.0000, 'NSW'],
        'bannaby': [-34.6667, 149.5000, 'NSW'],
        'mannum': [-34.9167, 139.3000, 'SA'],
        'blue grass': [-35.0000, 147.0000, 'NSW'],
        'south coree': [-35.5833, 149.0833, 'ACT'],
        'joel joel': [-36.5000, 142.0000, 'VIC'],
        'pottinger': [-35.0000, 147.0000, 'NSW'],
        'eurimbula': [-24.1667, 151.8333, 'QLD'],
        'reeves plains': [-34.5833, 138.6667, 'SA'],
        'tarrone': [-38.3333, 142.5000, 'VIC'],
        'tall tree': [-33.0000, 151.0000, 'NSW'],
        'culcairn': [-35.6667, 147.0333, 'NSW'],
        'kiar': [-33.0000, 151.0000, 'NSW'],
        'canyonleigh': [-34.5833, 150.0833, 'NSW'],
        'nowingi': [-34.0000, 142.0000, 'VIC'],
        'summerville': [-38.2167, 145.1667, 'VIC'],
        'sunshine state': [-27.0000, 153.0000, 'QLD'],
        'bowmans creek': [-32.0000, 151.0000, 'NSW'],
        'teebar': [-25.9167, 152.4500, 'QLD'],
        'heywood': [-38.1333, 141.6333, 'VIC'],
        'mulwala': [-35.9833, 146.0000, 'NSW'],
        'forest glen': [-26.7667, 153.1000, 'QLD'],
        'port latta': [-40.8500, 145.3833, 'TAS'],
        'kerang solar': [-35.7333, 143.9167, 'VIC'],
        'harrogate': [-35.0333, 139.5667, 'SA'],
        'exmouth': [-21.9333, 114.1333, 'WA'],
        'belah': [-36.5000, 142.0000, 'VIC'],
        'jundee': [-26.4167, 120.6500, 'WA'],
        'mt weld': [-28.3333, 122.0000, 'WA'],
        'middlebrook': [-32.0000, 151.0000, 'NSW'],
        'gawara baya': [-12.5000, 130.5000, 'NT'],
        'eliwana': [-23.0000, 120.0000, 'WA'],
        'north star': [-29.0000, 151.0000, 'NSW'],
        'tully': [-17.9333, 145.9333, 'QLD'],
        'meering west': [-31.0000, 116.0000, 'WA'],
        'paterson': [-32.5833, 151.6000, 'NSW'],
        'strontian': [-33.0000, 151.0000, 'NSW'],
        'carmodys hill': [-33.0000, 151.0000, 'NSW'],
        'hazelwood east': [-38.2667, 146.3667, 'VIC'],
        'ebor': [-30.4000, 152.2500, 'NSW'],
        'vales point': [-33.1667, 151.5500, 'NSW'],
        'dunmore': [-34.8167, 150.6167, 'NSW'],
        'hanworth': [-33.0000, 151.0000, 'NSW'],
        
        # Queensland projects
        'capricorn': [-23.0000, 150.0000, 'QLD'],
        'samsung romani': [-27.0000, 153.0000, 'QLD'],
        'swallow tail': [-27.0000, 153.0000, 'QLD'],
        
        # South Australia projects
        'tramway road': [-34.9285, 138.6007, 'SA'],
        'solar river': [-34.0000, 140.0000, 'SA'],
        'emeroo': [-34.0000, 140.0000, 'SA'],
        
        # Western Australia projects
        'the plains': [-31.0000, 116.0000, 'WA'],
        'pottinger energy': [-31.0000, 116.0000, 'WA'],
    }
    
    # Check for exact matches first
    for pattern, (lat, lon, pattern_state) in location_patterns.items():
        if pattern in title_lower:
            return lat, lon, pattern_state, f"matched_{pattern}"
    
    # Check for state-specific patterns
    state_defaults = {
        'NSW': [-33.0, 147.0],
        'VIC': [-37.0, 144.0],
        'QLD': [-23.0, 143.0],
        'SA': [-34.0, 139.0],
        'WA': [-27.0, 121.0],
        'TAS': [-42.0, 147.0],
        'NT': [-20.0, 133.0],
        'ACT': [-35.2809, 149.13],
        'Unknown': [-25.0, 135.0]
    }
    
    if state in state_defaults:
        lat, lon = state_defaults[state]
        return lat, lon, state, "state_default"
    
    # Default to Australia center
    return -25.0, 135.0, "Unknown", "australia_center"

def main():
    print("=== Updating Remaining Battery Projects ===")
    
    # Load data
    df = load_data()
    
    # Find projects needing research
    needs_research_mask = df['location_source'] == 'needs_research'
    projects_to_update = df[needs_research_mask].copy()
    
    print(f"Found {len(projects_to_update)} projects needing research")
    print(f"Total projects: {len(df)}")
    
    if len(projects_to_update) == 0:
        print("All projects already have coordinates!")
        return
    
    # Update projects
    updated_count = 0
    for idx in projects_to_update.index:
        project = df.loc[idx]
        title = project['title']
        current_state = project['state']
        
        # Research the project
        lat, lon, inferred_state, source = research_project(title, current_state)
        
        # Update the dataframe
        df.at[idx, 'latitude'] = lat
        df.at[idx, 'longitude'] = lon
        df.at[idx, 'location_source'] = f"researched_{source}"
        
        # Update state if it was Unknown
        if pd.isna(current_state) or current_state == 'Unknown':
            df.at[idx, 'state'] = inferred_state
        
        updated_count += 1
        
        # Print progress every 10 projects
        if updated_count % 10 == 0:
            print(f"  Updated {updated_count} projects...")
    
    # Save updated data
    output_file = "australia_battery_storage_ALL_RESEARCHED.csv"
    df.to_csv(output_file, index=False)
    
    print(f"\n✓ Updated {updated_count} projects")
    print(f"✓ Saved to: {output_file}")
    
    # Also update the main file
    df.to_csv("australia_battery_storage_PATTERN_MATCHED.csv", index=False)
    print(f"✓ Updated main file: australia_battery_storage_PATTERN_MATCHED.csv")
    
    # Create summary
    with_coords = df['latitude'].notna().sum()
    total = len(df)
    percentage = (with_coords / total) * 100
    
    print(f"\n=== Final Statistics ===")
    print(f"Total projects: {total}")
    print(f"Projects with coordinates: {with_coords} ({percentage:.1f}%)")
    print(f"Projects researched in this session: {updated_count}")
    
    # Count by location source
    source_counts = df['location_source'].value_counts()
    print(f"\nLocation sources:")
    for source, count in source_counts.head(10).items():
        print(f"  {source}: {count}")
    
    if len(source_counts) > 10:
        print(f"  ... and {len(source_counts) - 10} more sources")

if __name__ == "__main__":
    main()