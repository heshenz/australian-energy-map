#!/usr/bin/env python3
"""
Simple analysis without pandas.
"""

import csv
from collections import Counter

print("="*60)
print("SIMPLE DATA ANALYSIS")
print("="*60)

# Read the battery CSV
battery_file = "australia_battery_storage_with_coords.csv"
terminal_file = "all_australian_terminals.csv"

print(f"\n1. Analyzing {battery_file}...")

battery_data = []
with open(battery_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        battery_data.append(row)

print(f"   Total battery projects: {len(battery_data)}")

# Count projects with coordinates
has_coords = 0
no_coords = 0
suspicious_coords = 0
state_counter = Counter()

for row in battery_data:
    lat = row.get('latitude', '').strip()
    lon = row.get('longitude', '').strip()
    state = row.get('state', 'Unknown').strip()
    
    state_counter[state] += 1
    
    if lat and lon:
        try:
            lat_val = float(lat)
            lon_val = float(lon)
            # Check if suspicious (middle of Australia placeholder)
            if (-26 < lat_val < -24) and (134 < lon_val < 136):
                suspicious_coords += 1
            else:
                has_coords += 1
        except:
            no_coords += 1
    else:
        no_coords += 1

print(f"\n   Battery projects WITH coordinates: {has_coords} ({has_coords/len(battery_data)*100:.1f}%)")
print(f"   Battery projects WITHOUT coordinates: {no_coords} ({no_coords/len(battery_data)*100:.1f}%)")
print(f"   Battery projects with SUSPICIOUS coordinates: {suspicious_coords} ({suspicious_coords/len(battery_data)*100:.1f}%)")

print(f"\n   Projects needing research: {no_coords + suspicious_coords} ({(no_coords + suspicious_coords)/len(battery_data)*100:.1f}%)")

print(f"\n   State distribution (top 10):")
for state, count in state_counter.most_common(10):
    print(f"     {state}: {count}")

# Read terminal CSV
print(f"\n2. Analyzing {terminal_file}...")

terminal_data = []
with open(terminal_file, 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        terminal_data.append(row)

print(f"   Total terminal stations: {len(terminal_data)}")

# Count terminals with coordinates
terminal_coords = 0
for row in terminal_data:
    x = row.get('X', '').strip()
    y = row.get('Y', '').strip()
    
    if x and y:
        try:
            float(x)
            float(y)
            terminal_coords += 1
        except:
            pass

print(f"   Terminal stations WITH coordinates: {terminal_coords} ({terminal_coords/len(terminal_data)*100:.1f}%)")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"\nBattery Storage Projects:")
print(f"  Total: {len(battery_data)}")
print(f"  With valid coordinates: {has_coords} ({has_coords/len(battery_data)*100:.1f}%)")
print(f"  Need research: {no_coords + suspicious_coords} ({(no_coords + suspicious_coords)/len(battery_data)*100:.1f}%)")

print(f"\nTerminal Stations:")
print(f"  Total: {len(terminal_data)}")
print(f"  With coordinates: {terminal_coords} ({terminal_coords/len(terminal_data)*100:.1f}%)")

print(f"\nTotal markers for map: {has_coords + terminal_coords}")
print(f"\nTo complete research, we need to find coordinates for {no_coords + suspicious_coords} battery projects.")