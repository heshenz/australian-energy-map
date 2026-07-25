# Interactive Australia Battery & Terminal Map

## 🗺️ **Map Created: `australia_battery_terminal_map.html`**

## ✅ **Features:**

### **Interactive Elements:**
1. **Clickable Markers** - Click any battery or terminal to see detailed information
2. **Multiple Map Layers** - Switch between Light/Dark/Terrain maps
3. **Layer Control** - Toggle battery/terminal visibility
4. **Marker Clustering** - Groups markers when zoomed out for better performance
5. **Fullscreen Mode** - Fullscreen button in top-right
6. **MiniMap** - Navigation aid in bottom-right
7. **Interactive Legend** - Color-coded legend in bottom-left

### **Battery Projects (278 total):**
- **Green** = Operating
- **Orange** = Construction  
- **Blue** = Announced
- **Purple** = Proposed
- **Marker size** indicates project capacity (MW)

### **Terminal Stations (46 total):**
- **Red bolt icons** = Terminal stations
- Shows: Name, State, Voltage, Status

## 🚀 **How to Use:**

### **1. View the Map:**
```bash
# Open in default browser
xdg-open australia_battery_terminal_map.html

# Or manually open the HTML file in any web browser
```

### **2. Map Controls:**
- **Click** any marker for detailed information
- **Drag** to pan around Australia
- **Scroll** to zoom in/out
- **Top-right** layer control to switch map styles
- **Top-right** buttons to toggle battery/terminal layers
- **Bottom-right** minimap for navigation
- **Bottom-left** legend for color codes

### **3. Data Files:**
- `australia_battery_storage_with_coords.csv` - Battery data with coordinates
- `all_australian_terminals.csv` - Terminal station data
- `map_data.json` - Complete dataset

## 🔧 **Technical Details:**

### **Created with:**
- **Folium** (Python mapping library)
- **CartoDB Positron** tiles (default, works without referrer restrictions)
- **OpenStreetMap**, **Stamen Terrain** alternative tiles
- **Marker clustering** for performance with 324 total points

### **Virtual Environment:**
```bash
# Activate environment
source folium_env/bin/activate

# Deactivate when done
deactivate

# Remove environment (optional)
rm -rf folium_env
```

## 📊 **Data Summary:**
- **Total Points:** 324 (278 batteries + 46 terminals)
- **Battery Status:** Operating (150+), Construction (50+), Announced (50+), Proposed (20+)
- **Coverage:** All Australian states and territories
- **Major Projects:** Hornsdale, Victoria Big Battery, Kwinana, Eraring, Waratah Super Battery

## 🎯 **Purpose:**
Visualize the relationship between battery energy storage projects and electrical terminal stations across Australia for investment and infrastructure planning.

---

**Note:** The map uses reliable tile providers that don't have referrer restrictions, so it will work when opened directly from the filesystem.