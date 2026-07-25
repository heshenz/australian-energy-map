#!/usr/bin/env python3
"""
Fix CSV data issues:
1. Remove "QLD" from longitude column
2. Clean up coordinate data
3. Mark projects with invalid coordinates as needing research
"""

import pandas as pd
import numpy as np
from datetime import datetime

print("="*60)
print("FIXING CSV DATA ISSUES")
print("="*60)

# Read the CSV file
print("\n1. Reading CSV file...")
df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
print(f"   ✓ Loaded {len(df)} rows")

# Check for data issues
print("\n2. Checking for data issues...")

# Count issues
issues_found = 0
fixed_rows = 0
needs_research_rows = 0

# Check each row for coordinate issues
for idx, row in df.iterrows():
    lat = row['latitude']
    lon = row['longitude']
    state = row['state']
    location_source = row['location_source']
    
    has_issue = False
    
    # Check if latitude is a string that looks like a state abbreviation
    if isinstance(lat, str):
        lat_upper = lat.upper()
        if lat_upper in ['QLD', 'NSW', 'VIC', 'SA', 'WA', 'TAS', 'NT', 'ACT']:
            print(f"   Row {idx}: Latitude contains state abbreviation '{lat}'")
            df.at[idx, 'latitude'] = np.nan
            has_issue = True
            issues_found += 1
    
    # Check if longitude is a string that looks like a state abbreviation
    if isinstance(lon, str):
        lon_upper = lon.upper()
        if lon_upper in ['QLD', 'NSW', 'VIC', 'SA', 'WA', 'TAS', 'NT', 'ACT']:
            print(f"   Row {idx}: Longitude contains state abbreviation '{lon}'")
            df.at[idx, 'longitude'] = np.nan
            has_issue = True
            issues_found += 1
    
    # Try to convert coordinates to float
    try:
        if pd.notna(lat):
            float(lat)
    except (ValueError, TypeError):
        print(f"   Row {idx}: Invalid latitude value '{lat}'")
        df.at[idx, 'latitude'] = np.nan
        has_issue = True
        issues_found += 1
    
    try:
        if pd.notna(lon):
            float(lon)
    except (ValueError, TypeError):
        print(f"   Row {idx}: Invalid longitude value '{lon}'")
        df.at[idx, 'longitude'] = np.nan
        has_issue = True
        issues_found += 1
    
    # If we fixed an issue and the location source wasn't already 'needs_research'
    if has_issue and location_source != 'needs_research':
        df.at[idx, 'location_source'] = 'needs_research'
        needs_research_rows += 1
        fixed_rows += 1

print(f"\n3. Summary of issues found:")
print(f"   - Total issues found: {issues_found}")
print(f"   - Rows marked as 'needs_research': {needs_research_rows}")
print(f"   - Total rows fixed: {fixed_rows}")

# Count projects with valid coordinates
valid_coords = df[df['latitude'].notna() & df['longitude'].notna()]
print(f"   - Projects with valid coordinates: {len(valid_coords)}")

# Save the fixed CSV
output_file = "australia_battery_storage_FIXED.csv"
print(f"\n4. Saving fixed CSV to: {output_file}")
df.to_csv(output_file, index=False)
print("   ✓ CSV file saved")

# Create a backup of the original
backup_file = f"australia_battery_storage_BACKUP_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
print(f"\n5. Creating backup of original: {backup_file}")
original_df = pd.read_csv("australia_battery_storage_PATTERN_MATCHED.csv")
original_df.to_csv(backup_file, index=False)
print("   ✓ Backup created")

# Create a summary report
print("\n6. Creating summary report...")
summary = f"""=== CSV DATA FIX SUMMARY ===
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

ORIGINAL DATA:
Total projects: {len(df)}
Projects with coordinates: {len(valid_coords)}
Projects needing research: {(df['location_source'] == 'needs_research').sum()}

ISSUES FOUND AND FIXED:
Total issues found: {issues_found}
Rows marked as 'needs_research': {needs_research_rows}
Rows fixed: {fixed_rows}

FILES CREATED:
1. {output_file} - Fixed CSV file
2. {backup_file} - Backup of original

NEXT STEPS:
1. Review the fixed CSV file
2. Run generate_json_fixed.py to create JSON files
3. Open simple_json_map.html to view the map

NOTE: Projects with invalid coordinates have been marked as 'needs_research'
and won't appear on the map until coordinates are added.
"""

with open("data_fix_summary.txt", "w") as f:
    f.write(summary)
print("   ✓ Summary saved to: data_fix_summary.txt")

print("\n" + "="*60)
print("CSV DATA FIX COMPLETE!")
print("="*60)
print("\nNext steps:")
print("1. Run: python generate_json_fixed.py")
print("2. Open: simple_json_map.html")
print(f"\nFixed CSV saved as: {output_file}")
print(f"Backup saved as: {backup_file}")