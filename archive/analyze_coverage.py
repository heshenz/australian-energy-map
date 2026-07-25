#!/usr/bin/env python3
"""
Analyze how many projects actually have coordinates.
"""

import pandas as pd

print("="*60)
print("ANALYZING COORDINATE COVERAGE")
print("="*60)

# Read the main CSV file
df = pd.read_csv("australia_battery_storage_with_coords.csv")

print(f"\nTotal projects: {len(df)}")

# Count projects with coordinates
has_coords = df['latitude'].notna() & df['longitude'].notna()
coord_count = has_coords.sum()
print(f"Projects with coordinates: {coord_count} ({coord_count/len(df)*100:.1f}%)")

# Count projects without coordinates
no_coords = len(df) - coord_count
print(f"Projects without coordinates: {no_coords} ({no_coords/len(df)*100:.1f}%)")

# Check state distribution
print(f"\nState distribution:")
state_counts = df['state'].value_counts()
for state, count in state_counts.head(10).items():
    print(f"  {state}: {count}")

# Check Unknown states
unknown_state = (df['state'] == 'Unknown').sum()
print(f"\nProjects with 'Unknown' state: {unknown_state} ({unknown_state/len(df)*100:.1f}%)")

# Sample some projects with coordinates
print(f"\nSample projects WITH coordinates:")
with_coords = df[has_coords].head(5)
for idx, row in with_coords.iterrows():
    print(f"  - {row['title']}: ({row['latitude']:.4f}, {row['longitude']:.4f}), {row['state']}")

# Sample some projects without coordinates
print(f"\nSample projects WITHOUT coordinates:")
without_coords = df[~has_coords].head(5)
for idx, row in without_coords.iterrows():
    print(f"  - {row['title']}: State: {row['state']}")

print(f"\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"Out of {len(df)} total battery projects:")
print(f"  ✓ {coord_count} have coordinates (will appear on map)")
print(f"  ✗ {no_coords} lack coordinates (won't appear on map)")
print(f"\nFor the map to be useful, we need to research coordinates for the missing {no_coords} projects.")