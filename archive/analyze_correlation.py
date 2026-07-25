#!/usr/bin/env python3
"""
Analyze correlation between battery storage projects and terminal stations.
"""

import csv
import json
from pathlib import Path

def load_battery_projects():
    """Load battery storage projects from CSV."""
    battery_file = 'australia_battery_storage_simple_FINAL.csv'
    
    if not Path(battery_file).exists():
        print(f"Error: Battery file '{battery_file}' not found.")
        return []
    
    projects = []
    with open(battery_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            projects.append(row)
    
    print(f"Loaded {len(projects)} battery storage projects")
    return projects

def load_terminal_stations():
    """Load terminal stations from CSV."""
    terminal_file = 'all_australian_terminals.csv'
    
    if not Path(terminal_file).exists():
        print(f"Error: Terminal file '{terminal_file}' not found.")
        return []
    
    terminals = []
    with open(terminal_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            terminals.append(row)
    
    print(f"Loaded {len(terminals)} terminal stations")
    return terminals

def analyze_by_state(battery_projects, terminal_stations):
    """Analyze distribution by state."""
    print("\n=== ANALYSIS BY STATE ===")
    
    # Battery projects by state - note: battery CSV doesn't have state column
    # We'll extract state from location or title if possible
    battery_by_state = {'Unknown': 0}
    
    # Try to extract state from title or other fields
    for project in battery_projects:
        title = project.get('title', '').lower()
        state = 'Unknown'
        
        # Simple state detection from project names
        state_keywords = {
            'nsw': 'New South Wales',
            'queensland': 'Queensland',
            'victoria': 'Victoria',
            'tasmania': 'Tasmania',
            'south australia': 'South Australia',
            'western australia': 'Western Australia',
            'wa': 'Western Australia',
            'sa': 'South Australia',
            'vic': 'Victoria',
            'qld': 'Queensland',
            'tas': 'Tasmania',
            'act': 'Australian Capital Territory',
            'nt': 'Northern Territory'
        }
        
        for keyword, state_name in state_keywords.items():
            if keyword in title:
                state = state_name
                break
        
        battery_by_state[state] = battery_by_state.get(state, 0) + 1
    
    # Terminal stations by state
    terminal_by_state = {}
    for terminal in terminal_stations:
        state = terminal.get('state', 'Unknown')
        terminal_by_state[state] = terminal_by_state.get(state, 0) + 1
    
    # Print comparison
    print("\nState | Battery Projects | Terminal Stations | Ratio (Battery/Terminal)")
    print("-" * 70)
    
    all_states = set(list(battery_by_state.keys()) + list(terminal_by_state.keys()))
    for state in sorted(all_states):
        battery_count = battery_by_state.get(state, 0)
        terminal_count = terminal_by_state.get(state, 0)
        ratio = battery_count / terminal_count if terminal_count > 0 else float('inf')
        print(f"{state:15s} | {battery_count:15d} | {terminal_count:17d} | {ratio:10.2f}")

def analyze_by_status(battery_projects, terminal_stations):
    """Analyze by operational status."""
    print("\n=== ANALYSIS BY STATUS ===")
    
    # Battery projects by status
    battery_by_status = {}
    for project in battery_projects:
        status = project.get('status', 'Unknown')
        battery_by_status[status] = battery_by_status.get(status, 0) + 1
    
    # Terminal stations by status
    terminal_by_status = {}
    for terminal in terminal_stations:
        status = terminal.get('operationalstatus', 'Unknown')
        terminal_by_status[status] = terminal_by_status.get(status, 0) + 1
    
    print("\nBattery Projects Status Distribution:")
    for status, count in sorted(battery_by_status.items(), key=lambda x: x[1], reverse=True):
        print(f"  {status}: {count}")
    
    print("\nTerminal Stations Status Distribution:")
    for status, count in sorted(terminal_by_status.items(), key=lambda x: x[1], reverse=True):
        print(f"  {status}: {count}")

def analyze_capacity(battery_projects):
    """Analyze battery capacity distribution."""
    print("\n=== BATTERY CAPACITY ANALYSIS ===")
    
    # Group by capacity ranges
    capacity_ranges = {
        '0-10 MW': 0,
        '10-50 MW': 0,
        '50-100 MW': 0,
        '100-200 MW': 0,
        '200+ MW': 0,
        'Unknown': 0
    }
    
    total_capacity = 0
    for project in battery_projects:
        capacity_str = project.get('size_mw', '')
        try:
            if capacity_str:
                capacity = float(capacity_str)
                total_capacity += capacity
                
                if capacity <= 10:
                    capacity_ranges['0-10 MW'] += 1
                elif capacity <= 50:
                    capacity_ranges['10-50 MW'] += 1
                elif capacity <= 100:
                    capacity_ranges['50-100 MW'] += 1
                elif capacity <= 200:
                    capacity_ranges['100-200 MW'] += 1
                else:
                    capacity_ranges['200+ MW'] += 1
            else:
                capacity_ranges['Unknown'] += 1
        except ValueError:
            capacity_ranges['Unknown'] += 1
    
    print(f"\nTotal Battery Capacity: {total_capacity:.1f} MW")
    print("\nCapacity Distribution:")
    for range_name, count in capacity_ranges.items():
        if count > 0:
            percentage = (count / len(battery_projects)) * 100
            print(f"  {range_name:10s}: {count:3d} projects ({percentage:.1f}%)")

def analyze_voltage(terminal_stations):
    """Analyze terminal station voltage distribution."""
    print("\n=== TERMINAL VOLTAGE ANALYSIS ===")
    
    voltage_counts = {}
    for terminal in terminal_stations:
        voltage = terminal.get('voltagekv', 'Unknown')
        if not voltage:
            voltage = 'Unknown'
        voltage_counts[voltage] = voltage_counts.get(voltage, 0) + 1
    
    print("\nVoltage Distribution (kV):")
    for voltage, count in sorted(voltage_counts.items(), key=lambda x: (x[0] == 'Unknown', x[0])):
        percentage = (count / len(terminal_stations)) * 100
        print(f"  {voltage:6s} kV: {count:2d} terminals ({percentage:.1f}%)")

def create_summary_report(battery_projects, terminal_stations):
    """Create a comprehensive summary report."""
    print("\n=== COMPREHENSIVE SUMMARY ===")
    
    summary = {
        'battery_projects': {
            'total': len(battery_projects),
            'by_state': {},
            'by_status': {},
            'total_capacity_mw': 0
        },
        'terminal_stations': {
            'total': len(terminal_stations),
            'by_state': {},
            'by_status': {},
            'by_voltage': {}
        }
    }
    
    # Calculate battery statistics
    total_capacity = 0
    for project in battery_projects:
        # Extract state from title
        title = project.get('title', '').lower()
        state = 'Unknown'
        
        # Simple state detection
        state_keywords = {
            'nsw': 'New South Wales',
            'queensland': 'Queensland',
            'victoria': 'Victoria',
            'tasmania': 'Tasmania',
            'south australia': 'South Australia',
            'western australia': 'Western Australia',
            'wa': 'Western Australia',
            'sa': 'South Australia',
            'vic': 'Victoria',
            'qld': 'Queensland',
            'tas': 'Tasmania'
        }
        
        for keyword, state_name in state_keywords.items():
            if keyword in title:
                state = state_name
                break
        
        status = project.get('status', 'Unknown')
        capacity_str = project.get('size_mw', '')
        
        # Update state count
        summary['battery_projects']['by_state'][state] = summary['battery_projects']['by_state'].get(state, 0) + 1
        
        # Update status count
        summary['battery_projects']['by_status'][status] = summary['battery_projects']['by_status'].get(status, 0) + 1
        
        # Add capacity
        try:
            if capacity_str:
                total_capacity += float(capacity_str)
        except ValueError:
            pass
    
    summary['battery_projects']['total_capacity_mw'] = total_capacity
    
    # Calculate terminal statistics
    for terminal in terminal_stations:
        state = terminal.get('state', 'Unknown')
        status = terminal.get('operationalstatus', 'Unknown')
        voltage = terminal.get('voltagekv', 'Unknown') or 'Unknown'
        
        # Update state count
        summary['terminal_stations']['by_state'][state] = summary['terminal_stations']['by_state'].get(state, 0) + 1
        
        # Update status count
        summary['terminal_stations']['by_status'][status] = summary['terminal_stations']['by_status'].get(status, 0) + 1
        
        # Update voltage count
        summary['terminal_stations']['by_voltage'][voltage] = summary['terminal_stations']['by_voltage'].get(voltage, 0) + 1
    
    # Save summary to JSON
    with open('correlation_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\nSummary saved to 'correlation_summary.json'")
    
    # Print key findings
    print("\n=== KEY FINDINGS ===")
    print(f"1. Total battery projects: {summary['battery_projects']['total']}")
    print(f"2. Total terminal stations: {summary['terminal_stations']['total']}")
    print(f"3. Total battery capacity: {summary['battery_projects']['total_capacity_mw']:.1f} MW")
    
    # Find state with most battery projects
    if summary['battery_projects']['by_state']:
        top_state = max(summary['battery_projects']['by_state'].items(), key=lambda x: x[1])
        print(f"4. State with most battery projects: {top_state[0]} ({top_state[1]} projects)")
    
    # Find most common terminal voltage
    if summary['terminal_stations']['by_voltage']:
        top_voltage = max(summary['terminal_stations']['by_voltage'].items(), key=lambda x: x[1])
        print(f"5. Most common terminal voltage: {top_voltage[0]} kV ({top_voltage[1]} terminals)")

def main():
    print("BATTERY STORAGE - TERMINAL STATION CORRELATION ANALYSIS")
    print("=" * 60)
    
    # Load data
    battery_projects = load_battery_projects()
    terminal_stations = load_terminal_stations()
    
    if not battery_projects or not terminal_stations:
        print("Error: Could not load data files.")
        return
    
    # Run analyses
    analyze_by_state(battery_projects, terminal_stations)
    analyze_by_status(battery_projects, terminal_stations)
    analyze_capacity(battery_projects)
    analyze_voltage(terminal_stations)
    create_summary_report(battery_projects, terminal_stations)
    
    print("\n=== ANALYSIS COMPLETE ===")
    print("\nNext steps:")
    print("1. Use geospatial tools to map battery projects and terminals")
    print("2. Calculate distances between batteries and nearest terminals")
    print("3. Analyze correlation between battery capacity and terminal voltage")
    print("4. Identify potential grid connection opportunities")

if __name__ == '__main__':
    main()