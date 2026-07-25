# Australian Battery Storage & Terminals Project

## Overview
This project contains data and tools for analyzing Australian battery storage projects and terminal locations.

## Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation

#### Windows:
```cmd
# 1. Install Python (if not already installed)
# Download from https://www.python.org/downloads/

# 2. Install required packages
pip install pandas folium

# 3. Run the project
python update_coords_FINAL.py
python create_final_map.py
```

#### Linux/macOS:
```bash
# 1. Install Python and pip (if not already installed)
sudo apt-get update
sudo apt-get install python3 python3-pip  # Ubuntu/Debian
# or
brew install python3  # macOS

# 2. Install required packages
pip3 install pandas folium

# 3. Run the project
python3 update_coords_FINAL.py
python3 create_final_map.py
```

## Files in This Folder

### Data Files:
1. **`all_australian_terminals.csv`** - Australian terminal locations
2. **`australia_battery_storage_with_coords.csv`** - Battery storage projects with coordinates
3. **`victoria_terminals_aemo.csv`** - Victoria terminals from AEMO

### Scripts:
1. **`update_coords_FINAL.py`** - Main script to update coordinates
2. **`create_final_map.py`** - Creates interactive map visualization

### Output Files:
1. **`FINAL_MAP.html`** - Interactive map of all locations
2. **`Australia_terminals.csv`** - Processed terminals data

## Step-by-Step Instructions

### Step 1: Update Coordinates
Run the coordinate update script to process the data:

```bash
# Windows
python update_coords_FINAL.py

# Linux/macOS
python3 update_coords_FINAL.py
```

This will:
- Read the battery storage data
- Update any missing coordinates
- Create updated CSV files

### Step 2: Create Interactive Map
Generate the interactive map visualization:

```bash
# Windows
python create_final_map.py

# Linux/macOS
python3 create_final_map.py
```

This will create `FINAL_MAP.html` which you can open in any web browser.

### Step 3: View Results
Open the generated HTML file in your browser:

```bash
# Windows
start FINAL_MAP.html

# Linux
xdg-open FINAL_MAP.html

# macOS
open FINAL_MAP.html
```

## Project Structure

```
clean_workspace/
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── update_coords_FINAL.py       # Main coordinate update script
├── create_final_map.py          # Map creation script
├── all_australian_terminals.csv # Terminal locations
├── australia_battery_storage_with_coords.csv # Battery projects
├── victoria_terminals_aemo.csv  # Victoria terminals
├── FINAL_MAP.html              # Interactive map (generated)
├── Australia_terminals.csv     # Processed terminals (generated)
└── Australia_terminals_map.html # Terminals map (generated)
```

## Data Sources

1. **Battery Storage Projects**: Australian battery storage project database
2. **Terminal Locations**: Geoscience Australia energy infrastructure database
3. **Victoria Terminals**: AEMO (Australian Energy Market Operator)

## Troubleshooting

### Common Issues:

1. **"ModuleNotFoundError: No module named 'pandas'"**
   ```bash
   pip install pandas folium
   ```

2. **"Python not found"**
   - Windows: Add Python to PATH during installation
   - Linux: Install python3 package
   - macOS: Install via Homebrew or download from python.org

3. **Map doesn't display properly**
   - Ensure you have internet connection (Leaflet loads from CDN)
   - Try opening in Chrome/Firefox instead of Edge/Safari

### Getting Help:
- Check Python version: `python --version` or `python3 --version`
- Check installed packages: `pip list` or `pip3 list`
- Run scripts with verbose output: `python update_coords_FINAL.py --verbose`

## Advanced Usage

### Customizing the Map:
Edit `create_final_map.py` to:
- Change map center: `location=[latitude, longitude]`
- Change zoom level: `zoom_start=number`
- Modify marker colors and styles

### Adding More Data:
1. Add new CSV files with latitude/longitude columns
2. Update scripts to read additional files
3. Run the map creation script again

## License
This project is for educational and research purposes. Data sources are publicly available.

## Contact
For questions or issues, please check the original project documentation.