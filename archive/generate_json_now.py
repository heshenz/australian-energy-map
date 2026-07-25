#!/usr/bin/env python3
"""
Generate JSON files NOW from existing CSV data.
Run this script first, then open the HTML map.
"""

import pandas as pd
import json
from datetime import datetime

print("="*60)
print("GENERATING JSON FILES FOR BATTERY STORAGE MAP")
print("="*60)

# Read the CSV files
print("\n1. Reading battery data CSV...")
battery_df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
print(f"   ✓ Loaded {len(battery_df)} battery projects")

print("\n2. Reading terminal data CSV...")
terminal_df = pd.read_csv("all_australian_terminals.csv")
# Rename columns to match expected format
terminal_df = terminal_df.rename(columns={'X': 'longitude', 'Y': 'latitude'})
print(f"   ✓ Loaded {len(terminal_df)} terminal stations")

# Create battery JSON
print("\n3. Creating battery_projects_data.json...")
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

# Status colors
status_colors = {
    'Operating': '#4CAF50',
    'Construction': '#FF9800',
    'Announced': '#2196F3',
    'Proposed': '#9C27B0',
    'Unknown': '#9E9E9E'
}

for idx, row in battery_df.iterrows():
    status = str(row['status']) if pd.notna(row['status']) else 'Unknown'
    project = {
        "id": idx,
        "title": str(row['title']),
        "status": status,
        "color": status_colors.get(status, '#9E9E9E'),
        "size_mw": float(row['size_mw']) if pd.notna(row['size_mw']) else None,
        "size_mwh": float(row['size_mwh']) if pd.notna(row['size_mwh']) else None,
        "state": str(row['state']) if pd.notna(row['state']) else 'Unknown',
        "location_source": str(row['location_source']) if pd.notna(row['location_source']) else 'unknown',
        "has_coordinates": pd.notna(row['latitude']) and pd.notna(row['longitude'])
    }
    
    if project["has_coordinates"]:
        project["latitude"] = float(row['latitude'])
        project["longitude"] = float(row['longitude'])
    else:
        project["latitude"] = None
        project["longitude"] = None
        
    battery_data["projects"].append(project)

with open("battery_projects_data.json", "w") as f:
    json.dump(battery_data, f, indent=2)
print(f"   ✓ Saved {len(battery_data['projects'])} projects")
print(f"   ✓ {sum(1 for p in battery_data['projects'] if p['has_coordinates'])} have coordinates")

# Create terminal JSON
print("\n4. Creating terminal_stations_data.json...")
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
        "name": str(row['name']) if pd.notna(row['name']) else 'Unknown',
        "state": str(row['state']) if pd.notna(row['state']) else 'Unknown',
        "voltagekv": str(row['voltagekv']) if pd.notna(row['voltagekv']) else 'Unknown',
        "operationalstatus": str(row['operationalstatus']) if pd.notna(row['operationalstatus']) else 'Unknown',
        "latitude": float(row['latitude']) if pd.notna(row['latitude']) else None,
        "longitude": float(row['longitude']) if pd.notna(row['longitude']) else None,
        "has_coordinates": pd.notna(row['latitude']) and pd.notna(row['longitude'])
    }
    
    terminal_data["stations"].append(station)

with open("terminal_stations_data.json", "w") as f:
    json.dump(terminal_data, f, indent=2)
print(f"   ✓ Saved {len(terminal_data['stations'])} stations")
print(f"   ✓ {sum(1 for s in terminal_data['stations'] if s['has_coordinates'])} have coordinates")

# Create summary
print("\n5. Creating map_data_summary.json...")
summary = {
    "generated": datetime.now().isoformat(),
    "battery_projects": {
        "total": len(battery_df),
        "with_coordinates": int(battery_df['latitude'].notna().sum()),
        "needs_research": int((battery_df['location_source'] == 'needs_research').sum()),
        "by_status": battery_df['status'].value_counts().to_dict(),
        "by_state": battery_df['state'].value_counts().to_dict()
    },
    "terminal_stations": {
        "total": len(terminal_df),
        "with_coordinates": int(terminal_df['latitude'].notna().sum()),
        "by_state": terminal_df['state'].value_counts().to_dict()
    }
}

with open("map_data_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print("   ✓ Saved summary statistics")

print("\n" + "="*60)
print("JSON FILES GENERATED SUCCESSFULLY!")
print("="*60)
print("\nFiles created:")
print("1. battery_projects_data.json")
print("2. terminal_stations_data.json")
print("3. map_data_summary.json")
print("\nNow you can open:")
print("  - simple_json_map.html (simple version)")
print("  - json_based_map.html (advanced version)")
print("\nThe map will load data from these JSON files.")
print("\nStatistics:")
print(f"  Battery projects: {summary['battery_projects']['total']} total")
print(f"    With coordinates: {summary['battery_projects']['with_coordinates']}")
print(f"    Need research: {summary['battery_projects']['needs_research']}")
print(f"  Terminal stations: {summary['terminal_stations']['total']} total")
print(f"    With coordinates: {summary['terminal_stations']['with_coordinates']}")