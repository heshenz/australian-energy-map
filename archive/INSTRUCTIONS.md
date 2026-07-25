# Instructions for Creating JSON-Based Map

## Step 1: Create JSON Files
Run the Python script to create JSON files from your CSV data:

```bash
cd /home/MiniTun/Documents/MAI capital/bot_space/battery_storage_project
python create_json_files_simple.py
```

This will create:
- `battery_projects_data.json` - Battery project data
- `terminal_stations_data.json` - Terminal station data  
- `map_data_summary.json` - Summary statistics
- `DATA_SUMMARY.txt` - Text summary

## Step 2: View the Map
Open the HTML file in a web browser:

```bash
# You can open it directly or use a command like:
xdg-open simple_json_map.html
```

Or open `json_based_map.html` for the more advanced version.

## Step 3: How the System Works

### JSON Data Structure
The map loads data from JSON files instead of hardcoding it. This makes it easy to:
- Update data by modifying the CSV files
- Troubleshoot issues by examining the JSON
- Add new features to the map

### Files Created
1. **JSON Data Files** (created by the Python script):
   - `battery_projects_data.json` - All battery projects with coordinates
   - `terminal_stations_data.json` - All terminal stations with coordinates
   - `map_data_summary.json` - Statistics about the data

2. **HTML Map Files** (ready to use):
   - `simple_json_map.html` - Simple version that loads JSON data
   - `json_based_map.html` - Advanced version with more features

## Step 4: Troubleshooting

### If the map doesn't load:
1. Check browser console for errors (F12 → Console)
2. Verify JSON files exist in the same directory
3. Check JSON files are valid:
   ```bash
   python -m json.tool battery_projects_data.json
   ```

### If you want to update data:
1. Edit the CSV files (`australia_battery_storage_PATTERN_MATCHED.csv`)
2. Run the Python script again:
   ```bash
   python create_json_files_simple.py
   ```
3. Refresh the map in your browser

## Step 5: Research Status

From the CSV file, I can see:
- Many projects already have coordinates (marked as "web_research", "researched", etc.)
- Some projects still need research (marked as "needs_research")
- The JSON-based system will work with whatever data is available

## Step 6: Next Steps After Creating JSON Files

Once you run the Python script, you'll have:
1. A complete JSON-based data system
2. Interactive maps that load data from JSON
3. Easy troubleshooting and updates
4. Statistics about your research progress

The system is designed to be:
- **Maintainable**: Update data by editing CSV/JSON files
- **Debuggable**: Check JSON files if something goes wrong
- **Extensible**: Add new features to the HTML/JavaScript

## Quick Start Commands

```bash
# 1. Navigate to the directory
cd /home/MiniTun/Documents/MAI capital/bot_space/battery_storage_project

# 2. Create JSON files
python create_json_files_simple.py

# 3. Open the map (choose one)
xdg-open simple_json_map.html
# or
xdg-open json_based_map.html
```

The map will automatically load data from the JSON files and display all battery projects and terminal stations with coordinates.