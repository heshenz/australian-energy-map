#!/usr/bin/env python3
"""
Generate JSON files with error handling for data issues.
"""

import pandas as pd
import json
from datetime import datetime

print("="*60)
print("GENERATING JSON FILES FOR BATTERY STORAGE MAP")
print("="*60)

def safe_float(value):
    """Safely convert value to float, return None if conversion fails."""
    if pd.isna(value):
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None

def safe_str(value):
    """Safely convert value to string."""
    if pd.isna(value):
        return 'Unknown'
    return str(value)

# Read the CSV files
print("\n1. Reading battery data CSV...")
battery_df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
print(f"   ✓ Loaded {len(battery_df)} battery projects")

# Check for data issues
print("\n   Checking data quality...")
print(f"   - Missing latitude: {battery_df['latitude'].isna().sum()}")
print(f"   - Missing longitude: {battery_df['longitude'].isna().sum()}")

# Check for non-numeric values in coordinate columns
non_numeric_lat = 0
non_numeric_lon = 0
for idx, row in battery_df.iterrows():
    if pd.notna(row['latitude']):
        try:
            float(row['latitude'])
        except (ValueError, TypeError):
            non_numeric_lat += 1
            print(f"   WARNING: Row {idx} has non-numeric latitude: {row['latitude']}")
    
    if pd.notna(row['longitude']):
        try:
            float(row['longitude'])
        except (ValueError, TypeError):
            non_numeric_lon += 1
            print(f"   WARNING: Row {idx} has non-numeric longitude: {row['longitude']}")

print(f"   - Non-numeric latitude values: {non_numeric_lat}")
print(f"   - Non-numeric longitude values: {non_numeric_lon}")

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
        "projects_with_coordinates": 0,  # Will count below
        "projects_needing_research": int((battery_df['location_source'] == 'needs_research').sum()),
        "data_issues": {
            "non_numeric_latitude": non_numeric_lat,
            "non_numeric_longitude": non_numeric_lon
        }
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

projects_with_coords = 0
for idx, row in battery_df.iterrows():
    status = safe_str(row['status'])
    lat = safe_float(row['latitude'])
    lon = safe_float(row['longitude'])
    
    has_coordinates = lat is not None and lon is not None
    
    project = {
        "id": idx,
        "title": safe_str(row['title']),
        "status": status,
        "color": status_colors.get(status, '#9E9E9E'),
        "size_mw": safe_float(row['size_mw']),
        "size_mwh": safe_float(row['size_mwh']),
        "state": safe_str(row['state']),
        "location_source": safe_str(row['location_source']),
        "has_coordinates": has_coordinates,
        "latitude": lat,
        "longitude": lon
    }
    
    if has_coordinates:
        projects_with_coords += 1
        
    battery_data["projects"].append(project)

# Update metadata
battery_data["metadata"]["projects_with_coordinates"] = projects_with_coords

with open("battery_projects_data.json", "w") as f:
    json.dump(battery_data, f, indent=2)
print(f"   ✓ Saved {len(battery_data['projects'])} projects")
print(f"   ✓ {projects_with_coords} have valid coordinates")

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

terminal_with_coords = 0
for idx, row in terminal_df.iterrows():
    lat = safe_float(row['latitude'])
    lon = safe_float(row['longitude'])
    
    has_coordinates = lat is not None and lon is not None
    
    station = {
        "id": idx,
        "name": safe_str(row['name']),
        "state": safe_str(row['state']),
        "voltagekv": safe_str(row['voltagekv']),
        "operationalstatus": safe_str(row['operationalstatus']),
        "latitude": lat,
        "longitude": lon,
        "has_coordinates": has_coordinates
    }
    
    if has_coordinates:
        terminal_with_coords += 1
        
    terminal_data["stations"].append(station)

# Update metadata
terminal_data["metadata"]["stations_with_coordinates"] = terminal_with_coords

with open("terminal_stations_data.json", "w") as f:
    json.dump(terminal_data, f, indent=2)
print(f"   ✓ Saved {len(terminal_data['stations'])} stations")
print(f"   ✓ {terminal_with_coords} have valid coordinates")

# Create summary
print("\n5. Creating map_data_summary.json...")
summary = {
    "generated": datetime.now().isoformat(),
    "battery_projects": {
        "total": len(battery_df),
        "with_valid_coordinates": projects_with_coords,
        "needs_research": int((battery_df['location_source'] == 'needs_research').sum()),
        "by_status": battery_df['status'].value_counts().to_dict(),
        "by_state": battery_df['state'].value_counts().to_dict(),
        "data_issues": {
            "non_numeric_latitude": non_numeric_lat,
            "non_numeric_longitude": non_numeric_lon
        }
    },
    "terminal_stations": {
        "total": len(terminal_df),
        "with_valid_coordinates": terminal_with_coords,
        "by_state": terminal_df['state'].value_counts().to_dict()
    }
}

with open("map_data_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print("   ✓ Saved summary statistics")

# Create a simple text report
print("\n6. Creating data quality report...")
report = f"""=== DATA QUALITY REPORT ===
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

BATTERY PROJECTS:
Total: {summary['battery_projects']['total']}
With valid coordinates: {summary['battery_projects']['with_valid_coordinates']}
Need research: {summary['battery_projects']['needs_research']}

DATA ISSUES:
Non-numeric latitude values: {non_numeric_lat}
Non-numeric longitude values: {non_numeric_lon}

TERMINAL STATIONS:
Total: {summary['terminal_stations']['total']}
With valid coordinates: {summary['terminal_stations']['with_valid_coordinates']}

RECOMMENDATIONS:
1. Check rows with non-numeric coordinates in the CSV file
2. These projects won't appear on the map until coordinates are fixed
3. Consider cleaning the data or marking these as 'needs_research'
"""

with open("data_quality_report.txt", "w") as f:
    f.write(report)
print("   ✓ Saved data quality report")

print("\n" + "="*60)
print("JSON FILES GENERATED SUCCESSFULLY!")
print("="*60)
print("\nFiles created:")
print("1. battery_projects_data.json")
print("2. terminal_stations_data.json")
print("3. map_data_summary.json")
print("4. data_quality_report.txt")
print("\nIMPORTANT: Some battery projects have data issues.")
print(f"  - {non_numeric_lat} projects have non-numeric latitude")
print(f"  - {non_numeric_lon} projects have non-numeric longitude")
print("\nThese projects won't appear on the map.")
print("\nNow you can open:")
print("  - simple_json_map.html (simple version)")
print("  - json_based_map.html (advanced version)")
print("\nThe map will only show projects with valid coordinates.")