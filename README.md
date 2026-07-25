# Australian Energy Map

An interactive map of Australian battery storage projects and terminal stations. Visualizes 278 battery projects and 46 terminal stations across the country.

## Features

- **278 battery projects** color-coded by status (Operating, Construction, Announced, Proposed)
- **46 terminal stations** with distinct markers
- **Light/dark mode toggle**
- **Layer control** — show/hide battery and terminal markers independently
- Interactive popups with project details
- Statistics panel with coverage summary

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Data processing | Python, Pandas |
| Visualization | Folium / Leaflet.js (CDN) |
| Output | Standalone HTML file — no server needed |

## Project Structure

```
├── create_final_map.py                     # Map generation script
├── australia_battery_storage_with_coords.csv  # Battery project data (278 entries)
├── all_australian_terminals.csv             # Terminal station data (46 entries)
├── victoria_terminals_aemo.csv              # Additional terminal data
└── FINAL_COMPLETE_MAP.html                  # Generated interactive map
```

## Dependencies

```bash
pip install pandas
```

## Running

```bash
python3 create_final_map.py
```

Opens `FINAL_COMPLETE_MAP.html` in your browser. No server required — the map is a single HTML file with Leaflet.js loaded from CDN.

## Data Note

Many battery storage projects list locations that are difficult to verify from public sources. Project documentation often references general regions rather than precise coordinates. Where exact locations couldn't be confirmed, the map uses approximate regional coordinates based on available project documentation. Terminal station coordinates are verified against official data.

## License

[CC BY-NC-SA 4.0](LICENSE) — free to learn from and adapt, not for commercial use.
