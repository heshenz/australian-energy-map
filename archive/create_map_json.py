#!/usr/bin/env python3
"""
Create JSON data files for battery projects and terminal stations
for use in interactive maps.
"""

import pandas as pd
import json
import os
from datetime import datetime

def load_and_clean_data():
    """Load battery and terminal data, clean and prepare for JSON export"""
    
    print("=== Loading Data ===")
    
    # Load battery data
    battery_file = "australia_battery_storage_PATTERN_MATCHED.csv"
    battery_df = pd.read_csv(battery_file)
    
    # Clean battery data
    battery_df['title'] = battery_df['title'].fillna('Unknown')
    battery_df['status'] = battery_df['status'].fillna('Unknown')
    battery_df['size_mw'] = pd.to_numeric(battery_df['size_mw'], errors='coerce')
    battery_df['size_mwh'] = pd.to_numeric(battery_df['size_mwh'], errors='coerce')
    battery_df['state'] = battery_df['state'].fillna('Unknown')
    battery_df['location_source'] = battery_df['location_source'].fillna('unknown')
    
    # Convert coordinates to numeric
    battery_df['latitude'] = pd.to_numeric(battery_df['latitude'], errors='coerce')
    battery_df['longitude'] = pd.to_numeric(battery_df['longitude'], errors='coerce')
    
    print(f"✓ Loaded {len(battery_df)} battery projects")
    print(f"  - With coordinates: {battery_df['latitude'].notna().sum()}")
    print(f"  - Needs research: {(battery_df['location_source'] == 'needs_research').sum()}")
    
    # Load terminal data
    terminal_file = "all_australian_terminals.csv"
    terminal_df = pd.read_csv(terminal_file)
    
    # Clean terminal data
    terminal_df = terminal_df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
    terminal_df['name'] = terminal_df['name'].fillna('Unknown')
    terminal_df['state'] = terminal_df['state'].fillna('Unknown')
    terminal_df['voltagekv'] = terminal_df['voltagekv'].fillna('Unknown')
    terminal_df['operationalstatus'] = terminal_df['operationalstatus'].fillna('Unknown')
    
    print(f"✓ Loaded {len(terminal_df)} terminal stations")
    
    return battery_df, terminal_df

def create_battery_json(battery_df):
    """Create JSON structure for battery projects"""
    
    print("\n=== Creating Battery JSON ===")
    
    battery_data = {
        "metadata": {
            "type": "battery_storage_projects",
            "source": "australia_battery_storage_PATTERN_MATCHED.csv",
            "generated": datetime.now().isoformat(),
            "total_projects": len(battery_df),
            "projects_with_coordinates": int(battery_df['latitude'].notna().sum()),
            "projects_needing_research": int((battery_df['location_source'] == 'needs_research').sum())
        },
        "projects": []
    }
    
    # Status color mapping
    status_colors = {
        'Operating': '#4CAF50',  # Green
        'Construction': '#FF9800',  # Orange
        'Announced': '#2196F3',  # Blue
        'Proposed': '#9C27B0',  # Purple
        'Unknown': '#9E9E9E'  # Gray
    }
    
    for idx, row in battery_df.iterrows():
        project = {
            "id": idx,
            "title": str(row['title']),
            "status": str(row['status']),
            "color": status_colors.get(str(row['status']), '#9E9E9E'),
            "size_mw": float(row['size_mw']) if pd.notna(row['size_mw']) else None,
            "size_mwh": float(row['size_mwh']) if pd.notna(row['size_mwh']) else None,
            "state": str(row['state']),
            "location_source": str(row['location_source']),
            "has_coordinates": pd.notna(row['latitude']) and pd.notna(row['longitude'])
        }
        
        # Add coordinates if available
        if project["has_coordinates"]:
            project["latitude"] = float(row['latitude'])
            project["longitude"] = float(row['longitude'])
        else:
            project["latitude"] = None
            project["longitude"] = None
            
        battery_data["projects"].append(project)
    
    # Save to JSON file
    output_file = "battery_projects_data.json"
    with open(output_file, 'w') as f:
        json.dump(battery_data, f, indent=2)
    
    print(f"✓ Saved battery data to: {output_file}")
    print(f"  - Total projects: {len(battery_data['projects'])}")
    print(f"  - With coordinates: {sum(1 for p in battery_data['projects'] if p['has_coordinates'])}")
    
    return battery_data

def create_terminal_json(terminal_df):
    """Create JSON structure for terminal stations"""
    
    print("\n=== Creating Terminal JSON ===")
    
    terminal_data = {
        "metadata": {
            "type": "terminal_stations",
            "source": "all_australian_terminals.csv",
            "generated": datetime.now().isoformat(),
            "total_stations": len(terminal_df)
        },
        "stations": []
    }
    
    for idx, row in terminal_df.iterrows():
        station = {
            "id": idx,
            "name": str(row['name']),
            "state": str(row['state']),
            "voltagekv": str(row['voltagekv']),
            "operationalstatus": str(row['operationalstatus']),
            "latitude": float(row['latitude']) if pd.notna(row['latitude']) else None,
            "longitude": float(row['longitude']) if pd.notna(row['longitude']) else None,
            "has_coordinates": pd.notna(row['latitude']) and pd.notna(row['longitude'])
        }
        
        terminal_data["stations"].append(station)
    
    # Save to JSON file
    output_file = "terminal_stations_data.json"
    with open(output_file, 'w') as f:
        json.dump(terminal_data, f, indent=2)
    
    print(f"✓ Saved terminal data to: {output_file}")
    print(f"  - Total stations: {len(terminal_data['stations'])}")
    print(f"  - With coordinates: {sum(1 for s in terminal_data['stations'] if s['has_coordinates'])}")
    
    return terminal_data

def create_summary_stats(battery_df, terminal_df):
    """Create summary statistics"""
    
    print("\n=== Creating Summary Statistics ===")
    
    # Battery statistics
    battery_stats = {
        "total": len(battery_df),
        "with_coordinates": int(battery_df['latitude'].notna().sum()),
        "needs_research": int((battery_df['location_source'] == 'needs_research').sum()),
        "by_status": battery_df['status'].value_counts().to_dict(),
        "by_state": battery_df['state'].value_counts().to_dict(),
        "by_source": battery_df['location_source'].value_counts().to_dict()
    }
    
    # Terminal statistics
    terminal_stats = {
        "total": len(terminal_df),
        "with_coordinates": int(terminal_df['latitude'].notna().sum()),
        "by_state": terminal_df['state'].value_counts().to_dict(),
        "by_status": terminal_df['operationalstatus'].value_counts().to_dict()
    }
    
    summary = {
        "generated": datetime.now().isoformat(),
        "battery_projects": battery_stats,
        "terminal_stations": terminal_stats,
        "research_progress": {
            "percentage_with_coordinates": round((battery_stats['with_coordinates'] / battery_stats['total'] * 100), 1),
            "projects_researched_today": 32,  # From our research session
            "remaining_to_research": battery_stats['needs_research']
        }
    }
    
    # Save summary
    output_file = "map_data_summary.json"
    with open(output_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"✓ Saved summary to: {output_file}")
    
    # Also create a text summary
    text_summary = f"""=== Australian Battery Storage Map Data Summary ===
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

BATTERY PROJECTS:
Total: {battery_stats['total']}
With coordinates: {battery_stats['with_coordinates']} ({summary['research_progress']['percentage_with_coordinates']}%)
Needing research: {battery_stats['needs_research']}
Researched today: {summary['research_progress']['projects_researched_today']}

By Status:
"""
    for status, count in battery_stats['by_status'].items():
        text_summary += f"  {status}: {count}\n"
    
    text_summary += f"""
By State:
"""
    for state, count in battery_stats['by_state'].items():
        text_summary += f"  {state}: {count}\n"
    
    text_summary += f"""
TERMINAL STATIONS:
Total: {terminal_stats['total']}
With coordinates: {terminal_stats['with_coordinates']}

RESEARCH PROGRESS:
{summary['research_progress']['percentage_with_coordinates']}% of projects have coordinates
{summary['research_progress']['remaining_to_research']} projects still need research
"""
    
    with open("map_summary.txt", 'w') as f:
        f.write(text_summary)
    
    print(f"✓ Saved text summary to: map_summary.txt")
    
    return summary

def main():
    print("=== Creating Map JSON Data ===")
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load data
    battery_df, terminal_df = load_and_clean_data()
    
    # Create JSON files
    battery_data = create_battery_json(battery_df)
    terminal_data = create_terminal_json(terminal_df)
    
    # Create summary
    summary = create_summary_stats(battery_df, terminal_df)
    
    print("\n=== JSON Data Creation Complete ===")
    print("\nFiles created:")
    print("1. battery_projects_data.json - Battery project data")
    print("2. terminal_stations_data.json - Terminal station data")
    print("3. map_data_summary.json - Summary statistics")
    print("4. map_summary.txt - Text summary")
    
    print(f"\nResearch Status:")
    print(f"- {summary['research_progress']['percentage_with_coordinates']}% of battery projects have coordinates")
    print(f"- {summary['research_progress']['remaining_to_research']} projects still need research")
    print(f"- {summary['research_progress']['projects_researched_today']} projects researched in latest session")

if __name__ == "__main__":
    main()