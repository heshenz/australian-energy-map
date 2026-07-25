#!/usr/bin/env python3
"""
Create a map visualization of battery projects and terminal stations across Australia.
"""

import csv
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

def load_battery_projects():
    """Load battery projects with coordinates."""
    battery_file = '../australia_battery_storage_complete.csv'
    
    batteries = []
    with open(battery_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                lat = float(row.get('latitude', 0))
                lon = float(row.get('longitude', 0))
                if lat != 0 and lon != 0:  # Skip invalid coordinates
                    batteries.append({
                        'title': row.get('title', 'Unknown'),
                        'lat': lat,
                        'lon': lon,
                        'status': row.get('status', 'Unknown'),
                        'size_mw': float(row.get('size_mw', 0) or 0),
                        'state': 'Unknown'  # Will try to extract from address
                    })
            except (ValueError, KeyError):
                continue
    
    print(f"Loaded {len(batteries)} battery projects with coordinates")
    return batteries

def load_terminal_stations():
    """Load terminal stations with coordinates."""
    terminal_file = 'all_australian_terminals.csv'
    
    terminals = []
    with open(terminal_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                # Note: CSV has X (longitude) and Y (latitude) columns
                lon = float(row.get('X', 0))
                lat = float(row.get('Y', 0))
                if lat != 0 and lon != 0:
                    terminals.append({
                        'name': row.get('name', 'Unknown'),
                        'lat': lat,
                        'lon': lon,
                        'state': row.get('state', 'Unknown'),
                        'voltage': row.get('voltagekv', 'Unknown') or 'Unknown',
                        'status': row.get('operationalstatus', 'Unknown')
                    })
            except (ValueError, KeyError):
                continue
    
    print(f"Loaded {len(terminals)} terminal stations with coordinates")
    return terminals

def create_australia_map(batteries, terminals):
    """Create a map visualization of Australia with battery projects and terminals."""
    
    # Set up the figure
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Australia bounding box (approximate)
    aus_lon_min, aus_lon_max = 110, 155
    aus_lat_min, aus_lat_max = -45, -10
    
    # Set map limits
    ax.set_xlim(aus_lon_min, aus_lon_max)
    ax.set_ylim(aus_lat_min, aus_lat_max)
    
    # Add a simple Australia outline (simplified)
    # Mainland outline (very simplified)
    aus_outline_lon = [113, 153, 153, 113, 113]
    aus_outline_lat = [-11, -11, -39, -39, -11]
    ax.plot(aus_outline_lon, aus_outline_lat, 'k-', linewidth=1, alpha=0.3)
    
    # Tasmania outline
    tas_outline_lon = [144, 149, 149, 144, 144]
    tas_outline_lat = [-44, -44, -40.5, -40.5, -44]
    ax.plot(tas_outline_lon, tas_outline_lat, 'k-', linewidth=1, alpha=0.3)
    
    # Plot battery projects
    battery_lons = [b['lon'] for b in batteries]
    battery_lats = [b['lat'] for b in batteries]
    battery_sizes = [min(50, max(10, b['size_mw'] / 10)) for b in batteries]  # Scale marker size
    
    # Color batteries by status
    status_colors = {
        'Operating': 'green',
        'Construction': 'orange',
        'Announced': 'blue',
        'Proposed': 'purple',
        'Unknown': 'gray'
    }
    
    battery_colors = [status_colors.get(b['status'], 'gray') for b in batteries]
    
    battery_scatter = ax.scatter(battery_lons, battery_lats, 
                                 s=battery_sizes, c=battery_colors, 
                                 alpha=0.7, edgecolors='black', linewidth=0.5,
                                 label='Battery Projects', zorder=5)
    
    # Plot terminal stations
    terminal_lons = [t['lon'] for t in terminals]
    terminal_lats = [t['lat'] for t in terminals]
    
    # Color terminals by voltage
    voltage_colors = {
        '132': 'red',
        '330': 'darkred',
        '220': 'brown',
        '110': 'lightcoral',
        '275': 'maroon',
        '500': 'black',
        '400': 'darkgray',
        '66': 'pink',
        'Unknown': 'gray'
    }
    
    terminal_colors = [voltage_colors.get(t['voltage'], 'gray') for t in terminals]
    
    terminal_scatter = ax.scatter(terminal_lons, terminal_lats,
                                  s=100, c=terminal_colors, marker='^',
                                  alpha=0.9, edgecolors='black', linewidth=1.5,
                                  label='Terminal Stations', zorder=6)
    
    # Add labels for major terminals (larger markers or names)
    major_terminals = []
    for t in terminals:
        voltage = t['voltage']
        if voltage in ['330', '500', '400', '275']:  # Higher voltage terminals
            major_terminals.append(t)
    
    # Add labels for major terminals
    for i, terminal in enumerate(major_terminals[:15]):  # Limit to 15 to avoid clutter
        ax.annotate(terminal['name'], 
                   xy=(terminal['lon'], terminal['lat']),
                   xytext=(5, 5), textcoords='offset points',
                   fontsize=8, fontweight='bold',
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7),
                   zorder=7)
    
    # Add some city markers for reference
    cities = {
        'Sydney': (151.2093, -33.8688),
        'Melbourne': (144.9631, -37.8136),
        'Brisbane': (153.0251, -27.4698),
        'Perth': (115.8575, -31.9505),
        'Adelaide': (138.6007, -34.9285),
        'Hobart': (147.3272, -42.8821),
        'Darwin': (130.8456, -12.4634),
        'Canberra': (149.1260, -35.2809)
    }
    
    for city, (lon, lat) in cities.items():
        ax.plot(lon, lat, 'ko', markersize=4, alpha=0.7, zorder=4)
        ax.annotate(city, xy=(lon, lat), xytext=(5, 5), 
                   textcoords='offset points', fontsize=8, alpha=0.7, zorder=4)
    
    # Add grid and labels
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.set_xlabel('Longitude', fontsize=12)
    ax.set_ylabel('Latitude', fontsize=12)
    ax.set_title('Australia: Battery Storage Projects and Terminal Stations', 
                fontsize=16, fontweight='bold', pad=20)
    
    # Create legends
    # Battery status legend
    battery_legend_elements = []
    for status, color in status_colors.items():
        if status in [b['status'] for b in batteries]:  # Only show statuses that exist
            battery_legend_elements.append(mpatches.Patch(color=color, label=f'Battery: {status}'))
    
    # Terminal voltage legend (simplified)
    voltage_legend_elements = []
    voltage_display = {
        '132': '132 kV',
        '330': '330 kV',
        '220': '220 kV',
        '110': '110 kV',
        '275': '275 kV',
        '500': '500 kV',
        '400': '400 kV'
    }
    
    for voltage, color in voltage_colors.items():
        if voltage in voltage_display and voltage in [t['voltage'] for t in terminals]:
            voltage_legend_elements.append(mpatches.Patch(color=color, 
                                                         label=f'Terminal: {voltage_display[voltage]}'))
    
    # Add legends
    legend1 = ax.legend(handles=battery_legend_elements, loc='upper left', 
                       title='Battery Status', fontsize=9, title_fontsize=10)
    ax.add_artist(legend1)
    
    ax.legend(handles=voltage_legend_elements, loc='upper right',
             title='Terminal Voltage', fontsize=9, title_fontsize=10)
    
    # Add statistics text box
    stats_text = f"""Statistics:
Battery Projects: {len(batteries)}
Terminal Stations: {len(terminals)}
Major Terminals Labeled: {len(major_terminals)}"""
    
    ax.text(0.02, 0.02, stats_text, transform=ax.transAxes,
           fontsize=10, verticalalignment='bottom',
           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    # Adjust layout
    plt.tight_layout()
    
    # Save figure
    plt.savefig('australia_battery_terminals_map.png', dpi=300, bbox_inches='tight')
    print("Map saved as 'australia_battery_terminals_map.png'")
    
    # Show plot
    plt.show()
    
    return fig, ax

def create_inset_maps(batteries, terminals):
    """Create inset maps for each state."""
    
    # State bounding boxes (approximate)
    state_bbox = {
        'Western Australia': {'lon': [113, 129], 'lat': [-35, -14]},
        'South Australia': {'lon': [129, 141], 'lat': [-38, -26]},
        'Victoria': {'lon': [141, 150], 'lat': [-39, -34]},
        'New South Wales': {'lon': [141, 154], 'lat': [-37, -28]},
        'Queensland': {'lon': [138, 155], 'lat': [-29, -10]},
        'Tasmania': {'lon': [144, 149], 'lat': [-44, -40.5]}
    }
    
    # Create figure with subplots for each state
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.flatten()
    
    state_names = list(state_bbox.keys())
    
    for idx, state in enumerate(state_names):
        if idx >= len(axes):
            break
            
        ax = axes[idx]
        bbox = state_bbox[state]
        
        # Set limits
        ax.set_xlim(bbox['lon'][0], bbox['lon'][1])
        ax.set_ylim(bbox['lat'][0], bbox['lat'][1])
        
        # Add grid
        ax.grid(True, alpha=0.3, linestyle='--')
        
        # Plot batteries in this state (approximate - based on coordinates)
        state_batteries = []
        for b in batteries:
            if (bbox['lon'][0] <= b['lon'] <= bbox['lon'][1] and 
                bbox['lat'][0] <= b['lat'] <= bbox['lat'][1]):
                state_batteries.append(b)
        
        if state_batteries:
            battery_lons = [b['lon'] for b in state_batteries]
            battery_lats = [b['lat'] for b in state_batteries]
            ax.scatter(battery_lons, battery_lats, s=30, c='blue', 
                      alpha=0.7, edgecolors='black', linewidth=0.5,
                      label=f'Batteries ({len(state_batteries)})')
        
        # Plot terminals in this state
        state_terminals = []
        for t in terminals:
            if t['state'] == state:
                state_terminals.append(t)
            elif (bbox['lon'][0] <= t['lon'] <= bbox['lon'][1] and 
                  bbox['lat'][0] <= t['lat'] <= bbox['lat'][1]):
                state_terminals.append(t)
        
        if state_terminals:
            terminal_lons = [t['lon'] for t in state_terminals]
            terminal_lats = [t['lat'] for t in state_terminals]
            ax.scatter(terminal_lons, terminal_lats, s=80, c='red', marker='^',
                      alpha=0.9, edgecolors='black', linewidth=1.5,
                      label=f'Terminals ({len(state_terminals)})')
            
            # Label major terminals
            for t in state_terminals:
                if t['voltage'] in ['330', '500', '400', '275']:
                    ax.annotate(t['name'][:15],  # Truncate long names
                               xy=(t['lon'], t['lat']),
                               xytext=(3, 3), textcoords='offset points',
                               fontsize=7, fontweight='bold',
                               bbox=dict(boxstyle="round,pad=0.2", facecolor="yellow", alpha=0.7))
        
        ax.set_title(f'{state}\nBatteries: {len(state_batteries)}, Terminals: {len(state_terminals)}',
                    fontsize=10, fontweight='bold')
        ax.legend(fontsize=8, loc='upper right')
    
    # Adjust layout
    plt.suptitle('State-by-State: Battery Projects and Terminal Stations', 
                fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    # Save figure
    plt.savefig('state_inset_maps.png', dpi=300, bbox_inches='tight')
    print("State inset maps saved as 'state_inset_maps.png'")
    
    # Show plot
    plt.show()

def main():
    print("Creating Australia map visualization...")
    
    # Load data
    batteries = load_battery_projects()
    terminals = load_terminal_stations()
    
    if not batteries or not terminals:
        print("Error: Could not load sufficient data for visualization.")
        return
    
    # Create main Australia map
    print("\nCreating main Australia map...")
    create_australia_map(batteries, terminals)
    
    # Create state inset maps
    print("\nCreating state-by-state maps...")
    create_inset_maps(batteries, terminals)
    
    print("\n" + "="*60)
    print("VISUALIZATION COMPLETE")
    print("="*60)
    print("\nFiles created:")
    print("1. australia_battery_terminals_map.png - Main Australia map")
    print("2. state_inset_maps.png - State-by-state detailed maps")
    print("\nFeatures:")
    print("- Battery projects colored by status (green=Operating, orange=Construction, etc.)")
    print("- Terminal stations marked with triangles, colored by voltage")
    print("- Major terminals (330kV+) labeled with names")
    print("- Major cities marked for reference")
    print("- State maps show detailed regional distribution")
    print("="*60)

if __name__ == '__main__':
    main()