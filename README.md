# Australian Battery Storage & Terminal Stations Map

Interactive map visualization of Australian battery storage projects and terminal stations.

## Quick Start

```bash
pip install pandas
python create_final_map.py
```

Then open `FINAL_COMPLETE_MAP.html` in your browser.

## Features

- **278 battery storage projects** color-coded by status
  - 🟢 Green: Operating | 🟠 Orange: Construction | 🔵 Blue: Announced | 🟣 Purple: Proposed | ⚫ Gray: Unknown
- **46 terminal stations** with ⚡ red triangle markers
- **Light/dark mode toggle**
- Layer control to show/hide battery and terminal markers
- Interactive popups with project details
- Statistics panel with coverage summary

## Requirements

- Python 3.6+
- `pandas` (`pip install pandas`)
- Web browser with internet (Leaflet.js loads from CDN)

## File Structure

```
├── create_final_map.py                         # Map creation script
├── australia_battery_storage_with_coords.csv    # Battery project data (278 entries)
├── all_australian_terminals.csv                 # Terminal station data (46 entries)
├── victoria_terminals_aemo.csv                  # Additional Victoria terminal data
├── Australia_terminals.csv                      # Processed terminals
├── archive/                                     # Development history
└── clean_workspace/                             # Clean workspace copy
```

## Note

**Coordinate accuracy:** Many battery storage projects (191 of 278) list locations that are difficult to verify from public sources. Project documentation often references general regions rather than precise coordinates, and official databases (AEMO, Geoscience Australia) have limited coverage for proposed or early-stage projects. Where exact locations couldn't be confirmed, the map uses approximate regional coordinates based on available project documentation. Terminal station coordinates are verified against Geoscience Australia data.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `ModuleNotFoundError: pandas` | `pip install pandas` |
| Map blank | Ensure internet connection (CDN) |
| Browser errors | Check console (F12) |
