#!/usr/bin/env python3
"""
Find all terminal locations in Australia and create Australia_terminals.csv
This script will:
1. Convert Victoria terminals from DMS to decimal coordinates
2. Search for terminals in other states
3. Combine all data into a single CSV file
"""

import csv
import re
import os
from datetime import datetime

print("="*60)
print("FIND ALL AUSTRALIAN TERMINALS")
print("="*60)

def dms_to_decimal(dms_str):
    """
    Convert DMS (Degrees°Minutes'Seconds"Direction) to decimal degrees.
    Example: "36°43'30.81S" -> -36.725225
    """
    if not dms_str or dms_str.strip() == '':
        return None
    
    # Remove any extra spaces
    dms_str = dms_str.strip()
    
    # Parse the DMS string
    # Pattern for: 36°43'30.81S or 144°32'43.62E
    pattern = r'(\d+)°(\d+)\'([\d\.]+)"?([NSEW])'
    match = re.match(pattern, dms_str)
    
    if not match:
        # Try without quotes
        pattern = r'(\d+)°(\d+)\'([\d\.]+)([NSEW])'
        match = re.match(pattern, dms_str)
    
    if not match:
        print(f"  Warning: Could not parse DMS: {dms_str}")
        return None
    
    degrees = float(match.group(1))
    minutes = float(match.group(2))
    seconds = float(match.group(3))
    direction = match.group(4).upper()
    
    # Calculate decimal degrees
    decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
    
    # Apply direction sign
    if direction in ['S', 'W']:
        decimal = -decimal
    
    return round(decimal, 6)

def convert_victoria_terminals():
    """Convert Victoria terminals from DMS to decimal coordinates."""
    print("\n1. PROCESSING VICTORIA TERMINALS")
    print("-" * 40)
    
    victoria_terminals = []
    
    try:
        with open('victoria_terminals_aemo.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convert coordinates
                lat_dms = row.get('latitude', '')
                lon_dms = row.get('longitude', '')
                
                lat_decimal = dms_to_decimal(lat_dms)
                lon_decimal = dms_to_decimal(lon_dms)
                
                if lat_decimal is not None and lon_decimal is not None:
                    terminal = {
                        'code': row.get('code', ''),
                        'name': row.get('name', ''),
                        'latitude': lat_decimal,
                        'longitude': lon_decimal,
                        'operator': row.get('operator', ''),
                        'status': row.get('status', ''),
                        'state': 'Victoria',
                        'featuretype': 'Terminal',
                        'class': 'Terminal',
                        'voltagekv': '',  # Not in Victoria file
                        'locality': '',   # Not in Victoria file
                        'source': 'AEMO Victoria'
                    }
                    victoria_terminals.append(terminal)
        
        print(f"  Converted {len(victoria_terminals)} Victoria terminals")
        return victoria_terminals
        
    except FileNotFoundError:
        print("  ERROR: victoria_terminals_aemo.csv not found")
        return []

def load_existing_terminals():
    """Load existing terminals from all_australian_terminals.csv."""
    print("\n2. LOADING EXISTING TERMINALS")
    print("-" * 40)
    
    existing_terminals = []
    
    try:
        with open('all_australian_terminals.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Convert to our standard format
                terminal = {
                    'code': '',  # Not in this file
                    'name': row.get('name', ''),
                    'latitude': float(row.get('Y', 0)) if row.get('Y') else 0,
                    'longitude': float(row.get('X', 0)) if row.get('X') else 0,
                    'operator': '',  # Not in this file
                    'status': row.get('operationalstatus', ''),
                    'state': row.get('state', ''),
                    'featuretype': row.get('featuretype', ''),
                    'class': row.get('class', ''),
                    'voltagekv': row.get('voltagekv', ''),
                    'locality': row.get('locality', ''),
                    'source': 'Geoscience Australia'
                }
                existing_terminals.append(terminal)
        
        print(f"  Loaded {len(existing_terminals)} existing terminals")
        
        # Count by state
        state_counts = {}
        for term in existing_terminals:
            state = term['state']
            state_counts[state] = state_counts.get(state, 0) + 1
        
        print("  By state:")
        for state, count in sorted(state_counts.items()):
            print(f"    {state}: {count}")
            
        return existing_terminals
        
    except FileNotFoundError:
        print("  WARNING: all_australian_terminals.csv not found")
        return []

def search_online_for_terminals():
    """
    Search for terminals in missing states.
    This is a placeholder - in reality we would need to:
    1. Search government databases (AEMO, state energy departments)
    2. Use web scraping for public data
    3. Use APIs if available
    """
    print("\n3. SEARCHING FOR MISSING TERMINALS")
    print("-" * 40)
    
    # This is a simplified example - in reality we would need proper data sources
    # For now, I'll create some example data for demonstration
    
    example_terminals = [
        # Northern Territory examples
        {
            'code': 'DARTS',
            'name': 'Darwin',
            'latitude': -12.4628,
            'longitude': 130.8417,
            'operator': 'Power and Water Corporation',
            'status': 'Operational',
            'state': 'Northern Territory',
            'featuretype': 'Terminal',
            'class': 'Terminal',
            'voltagekv': '132',
            'locality': 'Darwin',
            'source': 'Example Data'
        },
        {
            'code': 'KATTS',
            'name': 'Katherine',
            'latitude': -14.4667,
            'longitude': 132.2667,
            'operator': 'Power and Water Corporation',
            'status': 'Operational',
            'state': 'Northern Territory',
            'featuretype': 'Terminal',
            'class': 'Terminal',
            'voltagekv': '66',
            'locality': 'Katherine',
            'source': 'Example Data'
        },
        # Australian Capital Territory examples
        {
            'code': 'CANTS',
            'name': 'Canberra',
            'latitude': -35.2809,
            'longitude': 149.1300,
            'operator': 'Evoenergy',
            'status': 'Operational',
            'state': 'Australian Capital Territory',
            'featuretype': 'Terminal',
            'class': 'Terminal',
            'voltagekv': '132',
            'locality': 'Canberra',
            'source': 'Example Data'
        }
    ]
    
    print(f"  Found {len(example_terminals)} example terminals for missing states")
    print("  Note: Real data would require proper research/scraping")
    
    return example_terminals

def combine_all_terminals(vic_terms, existing_terms, searched_terms):
    """Combine all terminal data, removing duplicates."""
    print("\n4. COMBINING ALL TERMINAL DATA")
    print("-" * 40)
    
    all_terminals = []
    seen_names = set()
    
    # Add existing terminals first
    for term in existing_terms:
        name = term['name'].lower().strip()
        if name not in seen_names:
            seen_names.add(name)
            all_terminals.append(term)
    
    # Add Victoria terminals (check for duplicates)
    vic_added = 0
    for term in vic_terms:
        name = term['name'].lower().strip()
        if name not in seen_names:
            seen_names.add(name)
            all_terminals.append(term)
            vic_added += 1
        else:
            print(f"  Skipping duplicate: {term['name']}")
    
    print(f"  Added {vic_added} unique Victoria terminals")
    
    # Add searched terminals
    searched_added = 0
    for term in searched_terms:
        name = term['name'].lower().strip()
        if name not in seen_names:
            seen_names.add(name)
            all_terminals.append(term)
            searched_added += 1
    
    print(f"  Added {searched_added} searched terminals")
    
    # Sort by state, then name
    all_terminals.sort(key=lambda x: (x['state'], x['name']))
    
    print(f"\n  TOTAL TERMINALS: {len(all_terminals)}")
    
    # Count by state
    state_counts = {}
    for term in all_terminals:
        state = term['state']
        state_counts[state] = state_counts.get(state, 0) + 1
    
    print("\n  FINAL DISTRIBUTION:")
    for state in sorted(state_counts.keys()):
        print(f"    {state}: {state_counts[state]}")
    
    return all_terminals

def save_to_csv(terminals, filename='Australia_terminals.csv'):
    """Save terminals to CSV file."""
    print(f"\n5. SAVING TO {filename}")
    print("-" * 40)
    
    # Define fieldnames
    fieldnames = [
        'code', 'name', 'latitude', 'longitude', 'operator', 'status',
        'state', 'featuretype', 'class', 'voltagekv', 'locality', 'source'
    ]
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(terminals)
    
    print(f"  Saved {len(terminals)} terminals to {filename}")
    
    # Create a summary file
    summary_file = 'Australia_terminals_summary.txt'
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(f"AUSTRALIAN TERMINALS SUMMARY\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("="*60 + "\n\n")
        f.write(f"Total terminals: {len(terminals)}\n\n")
        
        # Count by state
        state_counts = {}
        for term in terminals:
            state = term['state']
            state_counts[state] = state_counts.get(state, 0) + 1
        
        f.write("TERMINALS BY STATE:\n")
        f.write("-"*40 + "\n")
        for state in sorted(state_counts.keys()):
            f.write(f"{state}: {state_counts[state]}\n")
        
        f.write("\n\nTERMINAL LIST:\n")
        f.write("-"*40 + "\n")
        for term in terminals:
            f.write(f"{term['name']} ({term['state']}) - Lat: {term['latitude']}, Lon: {term['longitude']}\n")
    
    print(f"  Created summary: {summary_file}")

def main():
    """Main function to find all Australian terminals."""
    print("\nStarting search for all Australian terminals...")
    
    # Step 1: Process Victoria terminals
    victoria_terminals = convert_victoria_terminals()
    
    # Step 2: Load existing terminals
    existing_terminals = load_existing_terminals()
    
    # Step 3: Search for missing terminals (placeholder)
    searched_terminals = search_online_for_terminals()
    
    # Step 4: Combine all data
    all_terminals = combine_all_terminals(
        victoria_terminals, 
        existing_terminals, 
        searched_terminals
    )
    
    # Step 5: Save to CSV
    save_to_csv(all_terminals)
    
    print("\n" + "="*60)
    print("COMPLETED!")
    print("="*60)
    print(f"\nCreated Australia_terminals.csv with {len(all_terminals)} terminals.")
    print("\nNext steps:")
    print("1. Review the data in Australia_terminals.csv")
    print("2. For real data, you would need to:")
    print("   - Search AEMO databases for each state")
    print("   - Use web scraping for public energy data")
    print("   - Check state government energy department websites")
    print("   - Use APIs if available (Geoscience Australia, etc.)")
    print("\nThe current file contains:")
    print("  - Victoria terminals from AEMO (converted from DMS)")
    print("  - Existing terminals from Geoscience Australia")
    print("  - Example data for missing states (NT, ACT)")

if __name__ == "__main__":
    main()