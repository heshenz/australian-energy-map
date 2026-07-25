#!/usr/bin/env python3
"""
Analyze the original 279-project battery storage dataset.
Check what location information we have and identify projects.
"""

import pandas as pd
import csv
import os

def analyze_original_data():
    """Analyze the original battery storage dataset."""
    print("=" * 70)
    print("ANALYZING ORIGINAL 279-PROJECT BATTERY DATASET")
    print("=" * 70)
    
    # Load original data
    original_file = 'australia_battery_storage_simple_FINAL.csv'
    if not os.path.exists(original_file):
        print(f"Error: {original_file} not found")
        return
    
    # Load data
    df = pd.read_csv(original_file)
    print(f"\n📊 Dataset Overview:")
    print(f"   - Total projects: {len(df)}")
    print(f"   - Columns: {list(df.columns)}")
    
    # Check for location-related columns
    location_columns = [col for col in df.columns if any(word in col.lower() for word in ['location', 'state', 'region', 'area', 'city', 'town'])]
    print(f"   - Location-related columns: {location_columns}")
    
    # Check if 'state' column exists
    if 'state' in df.columns:
        print(f"\n📍 State Distribution:")
        state_counts = df['state'].value_counts()
        for state, count in state_counts.items():
            print(f"   - {state}: {count}")
    else:
        print("\n⚠️  No 'state' column found in original data")
    
    # Check categories column (might indicate location)
    if 'categories' in df.columns:
        print(f"\n📈 Categories Distribution:")
        cat_counts = df['categories'].value_counts().sort_index()
        for cat, count in cat_counts.items():
            print(f"   - Category {cat}: {count} projects")
    
    # Show sample projects
    print(f"\n🔍 Sample Projects (first 20):")
    for idx, row in df.head(20).iterrows():
        location_info = []
        if 'state' in df.columns and pd.notna(row.get('state')):
            location_info.append(f"State: {row['state']}")
        
        print(f"   {idx+1:3d}. {row['title']:30s} - {row['status']:12s} {row['size_mw']:5.1f}MW")
        if location_info:
            print(f"        {' | '.join(location_info)}")
    
    # Check for projects that might be in central Australia
    print(f"\n🔎 Projects that MIGHT be in Central Australia:")
    central_keywords = ['newman', 'alice', 'tennant', 'katherine', 'darwin', 'nt', 'northern territory', 'central', 'outback']
    central_projects = []
    
    for idx, row in df.iterrows():
        title_lower = str(row['title']).lower()
        if any(keyword in title_lower for keyword in central_keywords):
            central_projects.append(row['title'])
    
    if central_projects:
        print(f"   Found {len(central_projects)} projects with central Australia keywords:")
        for i, project in enumerate(central_projects[:15], 1):
            print(f"   {i:2d}. {project}")
        if len(central_projects) > 15:
            print(f"   ... and {len(central_projects) - 15} more")
    else:
        print("   No projects with obvious central Australia keywords found")
    
    # Check the web-searched coordinates file for comparison
    print(f"\n🔬 Comparing with Web-Searched Coordinates:")
    coords_file = 'australia_battery_storage_with_coords.csv'
    if os.path.exists(coords_file):
        coords_df = pd.read_csv(coords_file)
        print(f"   - Web-searched file has {len(coords_df)} projects")
        
        # Check how many have suspicious central coordinates
        if 'latitude' in coords_df.columns and 'longitude' in coords_df.columns:
            central_mask = (coords_df['latitude'].between(-30, -20)) & (coords_df['longitude'].between(130, 140))
            central_count = central_mask.sum()
            print(f"   - {central_count} projects have central Australia coordinates (-30 to -20°, 130-140°)")
            
            # Show some examples
            if central_count > 0:
                print(f"   - Sample suspicious coordinates:")
                central_samples = coords_df[central_mask].head(5)
                for idx, row in central_samples.iterrows():
                    print(f"     • {row['title']}: ({row['latitude']:.2f}, {row['longitude']:.2f})")
    
    # Recommendations
    print(f"\n🎯 RECOMMENDATIONS:")
    print(f"   1. The original dataset has NO coordinates - only project names")
    print(f"   2. Web search gave bad default coordinates for many projects")
    print(f"   3. Need to find REAL locations for each project")
    print(f"   4. Start with major known projects (Hornsdale, Victoria Big Battery, etc.)")
    print(f"   5. Use proper geocoding or manual research for each project")
    
    print(f"\n📋 NEXT STEPS:")
    print(f"   A. Create a proper geocoding script")
    print(f"   B. Research locations for top 50 projects")
    print(f"   C. Verify against known battery locations")
    print(f"   D. Create corrected dataset")
    
    print(f"\n" + "=" * 70)

if __name__ == '__main__':
    analyze_original_data()