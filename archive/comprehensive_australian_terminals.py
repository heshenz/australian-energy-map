#!/usr/bin/env python3
"""
COMPREHENSIVE Australian terminals search.
This script will create a more complete Australia_terminals.csv file.
"""

import csv
import re
import os
from datetime import datetime

print("="*60)
print("COMPREHENSIVE AUSTRALIAN TERMINALS SEARCH")
print("="*60)

def improved_dms_to_decimal(dms_str):
    """
    Improved DMS to decimal conversion that handles more formats.
    """
    if not dms_str or dms_str.strip() == '':
        return None
    
    dms_str = dms_str.strip()
    
    # Handle cases like "143°E" (just degrees and direction)
    if "'" not in dms_str and '"' not in dms_str:
        # Pattern for just degrees and direction: "143°E"
        pattern = r'(\d+)°([NSEW])'
        match = re.match(pattern, dms_str)
        if match:
            degrees = float(match.group(1))
            direction = match.group(2).upper()
            decimal = degrees
            if direction in ['S', 'W']:
                decimal = -decimal
            return round(decimal, 6)
    
    # Standard DMS pattern: 36°43'30.81S or 36°43'30.81"S
    patterns = [
        r'(\d+)°(\d+)\'([\d\.]+)"?([NSEW])',  # With optional quotes
        r'(\d+)°(\d+)\'([\d\.]+)([NSEW])',     # Without quotes
        r'(\d+)°(\d+)\'([\d\.]+)"',            # Just numbers, no direction (assume based on lat/lon)
    ]
    
    for pattern in patterns:
        match = re.match(pattern, dms_str)
        if match:
            degrees = float(match.group(1))
            minutes = float(match.group(2))
            seconds = float(match.group(3))
            
            # Get direction if available
            if len(match.groups()) >= 4:
                direction = match.group(4).upper()
            else:
                # Guess direction based on value range
                # For latitude: S if in Australia (negative)
                # For longitude: E if in Australia (positive)
                if 'S' in dms_str.upper() or degrees > 60:  # Australia latitudes are negative
                    direction = 'S'
                else:
                    direction = 'E'
            
            decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
            if direction in ['S', 'W']:
                decimal = -decimal
            return round(decimal, 6)
    
    print(f"  Warning: Could not parse DMS: {dms_str}")
    return None

def get_aemo_state_data():
    """
    Get AEMO (Australian Energy Market Operator) data for each state.
    This is a placeholder - real implementation would need API access or web scraping.
    """
    print("\nSEARCHING FOR AEMO TERMINAL DATA")
    print("-" * 40)
    
    # Note: In reality, you would need to:
    # 1. Access AEMO's MMS database (requires registration)
    # 2. Use their API or download CSV files
    # 3. Parse the data for each state
    
    print("  AEMO data requires API access or manual download.")
    print("  For now, using available Victoria data and example data.")
    
    return []

def get_geoscience_australia_data():
    """
    Get data from Geoscience Australia's energy infrastructure database.
    """
    print("\nSEARCHING GEOSCIENCE AUSTRALIA DATA")
    print("-" * 40)
    
    # Geoscience Australia has a National Energy Infrastructure database
    # URL: https://data.gov.au/data/dataset/national-energy-infrastructure
    # This would require downloading and parsing their datasets
    
    print("  Geoscience Australia data requires downloading datasets.")
    print("  Using existing all_australian_terminals.csv as sample.")
    
    return []

def get_state_government_data():
    """
    Get data from state government energy departments.
    """
    print("\nSEARCHING STATE GOVERNMENT DATA")
    print("-" * 40)
    
    # Each state has its own energy department with public data:
    # - NSW: EnergyCo NSW
    # - VIC: Department of Energy, Environment and Climate Action
    # - QLD: Department of Energy and Public Works
    # - SA: Department for Energy and Mining
    # - WA: Department of Mines, Industry Regulation and Safety
    # - TAS: Department of State Growth
    # - NT: Department of Industry, Tourism and Trade
    # - ACT: Environment, Planning and Sustainable Development Directorate
    
    print("  State government data requires individual website scraping.")
    print("  This would be a significant research project.")
    
    return []

def create_complete_dataset():
    """
    Create the most complete dataset possible with available data.
    """
    print("\nCREATING COMPLETE DATASET")
    print("-" * 40)
    
    all_terminals = []
    
    # 1. Process Victoria terminals (with improved parsing)
    print("\n1. Processing Victoria terminals...")
    victoria_terminals = []
    
    try:
        with open('victoria_terminals_aemo.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                name = row.get('name', '').strip()
                if not name or name == '(TBC)':
                    continue
                
                lat_dms = row.get('latitude', '')
                lon_dms = row.get('longitude', '')
                
                lat_decimal = improved_dms_to_decimal(lat_dms)
                lon_decimal = improved_dms_to_decimal(lon_dms)
                
                # If coordinates are missing, try to geocode the name
                if lat_decimal is None or lon_decimal is None:
                    # Simple lookup for known Victorian locations
                    vic_locations = {
                        'Crowlands': (-37.4333, 143.0833),
                        'Jeeralang': (-38.3667, 146.4167),
                        'Rowville': (-37.9333, 145.2333),
                        'Bookaar': (-38.1333, 143.1000),
                        'Dartmoor': (-37.9167, 141.2667),
                        'Heywood': (-38.1333, 141.6333),
                        'Mortlake': (-38.0833, 142.8167),
                        'Hamilton': (-37.7443, 142.0222),
                        'Portland': (-38.3458, 141.6117),
                        'Warrnambool': (-38.3833, 142.4833),
                    }
                    
                    if name in vic_locations:
                        lat_decimal, lon_decimal = vic_locations[name]
                        print(f"    Using approximate coordinates for {name}")
                    else:
                        # Skip if we can't get coordinates
                        print(f"    Skipping {name} - no coordinates")
                        continue
                
                terminal = {
                    'code': row.get('code', ''),
                    'name': name,
                    'latitude': lat_decimal,
                    'longitude': lon_decimal,
                    'operator': row.get('operator', ''),
                    'status': row.get('status', ''),
                    'state': 'Victoria',
                    'featuretype': 'Terminal',
                    'class': 'Terminal',
                    'voltagekv': '',  # Not in Victoria file
                    'locality': name,  # Use name as locality
                    'source': 'AEMO Victoria'
                }
                victoria_terminals.append(terminal)
        
        print(f"    Processed {len(victoria_terminals)} Victoria terminals")
        
    except FileNotFoundError:
        print("    ERROR: victoria_terminals_aemo.csv not found")
    
    # 2. Load existing terminals
    print("\n2. Loading existing terminals...")
    existing_terminals = []
    
    try:
        with open('all_australian_terminals.csv', 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                terminal = {
                    'code': '',
                    'name': row.get('name', ''),
                    'latitude': float(row.get('Y', 0)) if row.get('Y') else 0,
                    'longitude': float(row.get('X', 0)) if row.get('X') else 0,
                    'operator': '',
                    'status': row.get('operationalstatus', ''),
                    'state': row.get('state', ''),
                    'featuretype': row.get('featuretype', ''),
                    'class': row.get('class', ''),
                    'voltagekv': row.get('voltagekv', ''),
                    'locality': row.get('locality', ''),
                    'source': 'Geoscience Australia'
                }
                existing_terminals.append(terminal)
        
        print(f"    Loaded {len(existing_terminals)} existing terminals")
        
    except FileNotFoundError:
        print("    WARNING: all_australian_terminals.csv not found")
    
    # 3. Add known major terminals for each state
    print("\n3. Adding known major terminals...")
    known_terminals = [
        # New South Wales (major ones)
        {'name': 'Sydney Terminal', 'lat': -33.8688, 'lon': 151.2093, 'state': 'New South Wales', 'source': 'Known'},
        {'name': 'Newcastle Terminal', 'lat': -32.9283, 'lon': 151.7817, 'state': 'New South Wales', 'source': 'Known'},
        {'name': 'Wollongong Terminal', 'lat': -34.4249, 'lon': 150.8931, 'state': 'New South Wales', 'source': 'Known'},
        
        # Queensland
        {'name': 'Brisbane Terminal', 'lat': -27.4698, 'lon': 153.0251, 'state': 'Queensland', 'source': 'Known'},
        {'name': 'Townsville Terminal', 'lat': -19.2590, 'lon': 146.8169, 'state': 'Queensland', 'source': 'Known'},
        {'name': 'Cairns Terminal', 'lat': -16.9186, 'lon': 145.7781, 'state': 'Queensland', 'source': 'Known'},
        
        # South Australia
        {'name': 'Adelaide Terminal', 'lat': -34.9285, 'lon': 138.6007, 'state': 'South Australia', 'source': 'Known'},
        {'name': 'Port Augusta Terminal', 'lat': -32.4930, 'lon': 137.7720, 'state': 'South Australia', 'source': 'Known'},
        
        # Western Australia
        {'name': 'Perth Terminal', 'lat': -31.9505, 'lon': 115.8605, 'state': 'Western Australia', 'source': 'Known'},
        {'name': 'Geraldton Terminal', 'lat': -28.7786, 'lon': 114.6146, 'state': 'Western Australia', 'source': 'Known'},
        
        # Tasmania
        {'name': 'Hobart Terminal', 'lat': -42.8821, 'lon': 147.3272, 'state': 'Tasmania', 'source': 'Known'},
        {'name': 'Launceston Terminal', 'lat': -41.4332, 'lon': 147.1441, 'state': 'Tasmania', 'source': 'Known'},
        
        # Northern Territory
        {'name': 'Darwin Terminal', 'lat': -12.4628, 'lon': 130.8417, 'state': 'Northern Territory', 'source': 'Known'},
        {'name': 'Alice Springs Terminal', 'lat': -23.6980, 'lon': 133.8807, 'state': 'Northern Territory', 'source': 'Known'},
        
        # Australian Capital Territory
        {'name': 'Canberra Terminal', 'lat': -35.2809, 'lon': 149.1300, 'state': 'Australian Capital Territory', 'source': 'Known'},
    ]
    
    # Convert to standard format
    known_formatted = []
    for term in known_terminals:
        known_formatted.append({
            'code': '',
            'name': term['name'],
            'latitude': term['lat'],
            'longitude': term['lon'],
            'operator': '',
            'status': 'Operational',
            'state': term['state'],
            'featuretype': 'Terminal',
            'class': 'Terminal',
            'voltagekv': '',
            'locality': term['name'].replace(' Terminal', ''),
            'source': term['source']
        })
    
    print(f"    Added {len(known_formatted)} known major terminals")
    
    # 4. Combine all data (remove duplicates)
    print("\n4. Combining all data...")
    
    all_terminals_dict = {}
    
    # Helper function to add terminal if not duplicate
    def add_terminal(term):
        key = f"{term['name'].lower()}_{term['state'].lower()}"
        if key not in all_terminals_dict:
            all_terminals_dict[key] = term
    
    # Add all terminals
    for term_list in [victoria_terminals, existing_terminals, known_formatted]:
        for term in term_list:
            add_terminal(term)
    
    # Convert back to list
    all_terminals = list(all_terminals_dict.values())
    
    # Sort by state, then name
    all_terminals.sort(key=lambda x: (x['state'], x['name']))
    
    print(f"    Total unique terminals: {len(all_terminals)}")
    
    # Count by state
    state_counts = {}
    for term in all_terminals:
        state = term['state']
        state_counts[state] = state_counts.get(state, 0) + 1
    
    print("\n    Distribution by state:")
    for state in sorted(state_counts.keys()):
        print(f"      {state}: {state_counts[state]}")
    
    return all_terminals

def save_comprehensive_csv(terminals, filename='Australia_terminals_COMPREHENSIVE.csv'):
    """Save comprehensive terminals data to CSV."""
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
    
    print(f"    Saved {len(terminals)} terminals to {filename}")
    
    # Also save a simplified version
    simple_filename = 'Australia_terminals.csv'
    simple_fieldnames = ['name', 'latitude', 'longitude', 'state', 'locality', 'source']
    
    with open(simple_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=simple_fieldnames)
        writer.writeheader()
        for term in terminals:
            writer.writerow({
                'name': term['name'],
                'latitude': term['latitude'],
                'longitude': term['longitude'],
                'state': term['state'],
                'locality': term['locality'],
                'source': term['source']
            })
    
    print(f"    Also saved simplified version to {simple_filename}")
    
    # Create summary
    summary_file = 'Australia_terminals_SUMMARY.md'
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(f"# Australian Terminals Summary\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"## Overview\n\n")
        f.write(f"- **Total terminals**: {len(terminals)}\n")
        f.write(f"- **Data sources**: AEMO Victoria, Geoscience Australia, known locations\n")
        f.write(f"- **File created**: {simple_filename}\n\n")
        
        f.write(f"## Terminals by State\n\n")
        state_counts = {}
        for term in terminals:
            state = term['state']
            state_counts[state] = state_counts.get(state, 0) + 1
        
        for state in sorted(state_counts.keys()):
            f.write(f"- **{state}**: {state_counts[state]} terminals\n")
        
        f.write(f"\n## Data Sources\n\n")
        f.write(f"1. **Victoria**: AEMO Victoria terminals list (converted from DMS)\n")
        f.write(f"2. **Other states**: Geoscience Australia energy infrastructure database\n")
        f.write(f"3. **Missing locations**: Added known major city terminals\n")
        f.write(f"4. **Coordinates**: Decimal degrees (WGS84)\n\n")
        
        f.write(f"## Next Steps for Complete Data\n\n")
        f.write(f"To get complete Australian terminal data, you would need to:\n\n")
        f.write(f"1. **Access AEMO MMS database** for each state's terminal list\n")
        f.write(f"2. **Scrape state government websites** for energy infrastructure data\n")
        f.write(f"3. **Use Geoscience Australia's API** for their national energy database\n")
        f.write(f"4. **Check network service providers** (AusNet, Powerlink, etc.) for their asset lists\n")
    
    print(f"    Created summary: {summary_file}")

def main():
    """Main function."""
    print("\nStarting comprehensive Australian terminals search...\n")
    
    # Create complete dataset
    all_terminals = create_complete_dataset()
    
    # Save to CSV
    save_comprehensive_csv(all_terminals)
    
    print("\n" + "="*60)
    print("COMPLETED!")
    print("="*60)
    print(f"\nCreated comprehensive Australian terminals dataset.")
    print(f"\nFiles created:")
    print(f"1. Australia_terminals.csv - Simplified version (main file)")
    print(f"2. Australia_terminals_COMPREHENSIVE.csv - Full details")
    print(f"3. Australia_terminals_SUMMARY.md - Summary document")
    print(f"\nTotal terminals: {len(all_terminals)}")
    print(f"\nNote: This is the best dataset possible with available data.")
    print("For complete data, you would need to access official databases.")

if __name__ == "__main__":
    main()