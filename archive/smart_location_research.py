#!/usr/bin/env python3
"""
Smart location research using project name patterns and known locations.
"""

import pandas as pd
import os

# Location patterns based on project names
LOCATION_PATTERNS = {
    # === BY STATE ===
    'SA': ['adelaide', 'torrens', 'playford', 'port augusta', 'port pirie', 'whyalla', 
           'mount gambier', 'riverland', 'eyre peninsula', 'yorke peninsula', 'flinders'],
    'VIC': ['melbourne', 'geelong', 'ballarat', 'bendigo', 'latrobe', 'gippsland', 
            'morwell', 'traralgon', 'mildura', 'shepparton', 'wodonga', 'wangaratta'],
    'NSW': ['sydney', 'newcastle', 'wollongong', 'central coast', 'blue mountains',
            'hunter valley', 'illawarra', 'canberra', 'queanbeyan', 'wagga wagga',
            'albury', 'tamworth', 'orange', 'dubbo', 'lismore', 'coffs harbour'],
    'QLD': ['brisbane', 'gold coast', 'sunshine coast', 'cairns', 'townsville',
            'toowoomba', 'mackay', 'rockhampton', 'bundaberg', 'hervey bay'],
    'WA': ['perth', 'fremantle', 'mandurah', 'bunbury', 'geraldton', 'kalgoorlie',
           'albany', 'broome', 'port hedland', 'karratha', 'esperance'],
    'NT': ['darwin', 'alice springs', 'katherine', 'tennant creek', 'palmerston'],
    'TAS': ['hobart', 'launceston', 'devonport', 'burnie', 'ulverstone'],
    
    # === BY REGION/AREA ===
    'riverina': 'NSW',
    'murray': 'NSW',
    'new england': 'NSW',
    'central west': 'NSW',
    'north coast': 'NSW',
    'south coast': 'NSW',
    'western australia': 'WA',
    'northern territory': 'NT',
    'south australia': 'SA',
    'victoria': 'VIC',
    'queensland': 'QLD',
    'tasmania': 'TAS',
    
    # === SPECIFIC PROJECT PATTERNS ===
    'lake bonney': 'SA',
    'lincoln gap': 'SA',
    'wooreen': 'VIC',
    'sunraysia': 'VIC',
    'liddell': 'NSW',
    'eraring': 'NSW',
    'wagerup': 'WA',
    'kurri kurri': 'NSW',
    'sun cable': 'NT',
    'broken hill': 'NSW',
    'western downs': 'QLD',
    'wallerawang': 'NSW',
    'crystal brook': 'SA',
    'goyder': 'SA',
    'yoorndoo': 'WA',
    'robertstown': 'SA',
    'steel river': 'NSW',
    'chichester': 'NSW',
    'darlington point': 'NSW',
    'banana range': 'QLD',
    'frasers': 'ACT',
    'wattle point': 'SA',
    'kaban': 'QLD',
    'tarong': 'QLD',
    'bouldercombe': 'QLD',
    'great western': 'VIC',
    'moranbah': 'QLD',
    'collie': 'WA',
    'cedar grove': 'QLD',
    'ceduna': 'SA',
    'clare': 'SA',
    'coober pedy': 'SA',
    'denmark': 'WA',
    'dubbo': 'NSW',
    'edenhope': 'VIC',
    'forrest': 'WA',
    'gladstone': 'QLD',
    'goulburn': 'NSW',
    'gympie': 'QLD',
    'hamilton': 'VIC',
    'hay': 'NSW',
    'horsham': 'VIC',
    'inyonga': 'WA',
    'jandakot': 'WA',
    'kempsey': 'NSW',
    'kingaroy': 'QLD',
    'kyogle': 'NSW',
    'lake macquarie': 'NSW',
    'lakes entrance': 'VIC',
    'lismore': 'NSW',
    'maitland': 'NSW',
    'manjimup': 'WA',
    'maryborough': 'QLD',
    'merredin': 'WA',
    'middleton': 'SA',
    'mildura': 'VIC',
    'mooroopna': 'VIC',
    'moree': 'NSW',
    'mornington': 'VIC',
    'mount barker': 'SA',
    'mount gambier': 'SA',
    'mount isa': 'QLD',
    'murray bridge': 'SA',
    'narrabri': 'NSW',
    'narrogin': 'WA',
    'newcastle': 'NSW',
    'norseman': 'WA',
    'nowra': 'NSW',
    'orange': 'NSW',
    'parkes': 'NSW',
    'penola': 'SA',
    'perth': 'WA',
    'port augusta': 'SA',
    'port hedland': 'WA',
    'port lincoln': 'SA',
    'port macquarie': 'NSW',
    'port pirie': 'SA',
    'queanbeyan': 'NSW',
    'queensland': 'QLD',
    'renmark': 'SA',
    'rockhampton': 'QLD',
    'roebourne': 'WA',
    'sale': 'VIC',
    'scone': 'NSW',
    'shepparton': 'VIC',
    'singleton': 'NSW',
    'south australia': 'SA',
    'st george': 'QLD',
    'stirling': 'WA',
    'stony point': 'VIC',
    'strahan': 'TAS',
    'sunbury': 'VIC',
    'sunshine coast': 'QLD',
    'swan hill': 'VIC',
    'sydney': 'NSW',
    'tamworth': 'NSW',
    'taree': 'NSW',
    'tasmania': 'TAS',
    'tennant creek': 'NT',
    'toowoomba': 'QLD',
    'townsville': 'QLD',
    'traralgon': 'VIC',
    'tumut': 'NSW',
    'ulverstone': 'TAS',
    'victoria': 'VIC',
    'wagga wagga': 'NSW',
    'wallaroo': 'SA',
    'wanbi': 'SA',
    'warragul': 'VIC',
    'warwick': 'QLD',
    'weipa': 'QLD',
    'wellingtons': 'NSW',
    'wentworth': 'NSW',
    'werris creek': 'NSW',
    'western australia': 'WA',
    'whyalia': 'NSW',
    'whyalla': 'SA',
    'wilsons promontory': 'VIC',
    'winton': 'QLD',
    'wodonga': 'VIC',
    'wollongong': 'NSW',
    'wonthaggi': 'VIC',
    'woodside': 'SA',
    'woomera': 'SA',
    'wyndham': 'WA',
    'yamba': 'NSW',
    'yass': 'NSW',
    'yeelirrie': 'WA',
    'york': 'WA',
    'yorke peninsula': 'SA',
    'young': 'NSW',
    'yulara': 'NT',
}

# State capital coordinates
STATE_CAPITALS = {
    'SA': (-34.9285, 138.6007),  # Adelaide
    'VIC': (-37.8136, 144.9631),  # Melbourne
    'NSW': (-33.8688, 151.2093),  # Sydney
    'QLD': (-27.4698, 153.0251),  # Brisbane
    'WA': (-31.9505, 115.8605),  # Perth
    'NT': (-12.4634, 130.8456),  # Darwin
    'TAS': (-42.8821, 147.3272),  # Hobart
    'ACT': (-35.2809, 149.1300),  # Canberra
}

def guess_state_from_project_name(project_name):
    """Guess state from project name patterns."""
    project_lower = project_name.lower()
    
    # Check specific patterns first
    for pattern, state in LOCATION_PATTERNS.items():
        if pattern in project_lower:
            if isinstance(state, str) and len(state) == 2:  # State code
                return state
            elif isinstance(state, str):  # Region mapping to state
                # This is a region name, need to get state code
                region_state_map = {
                    'riverina': 'NSW',
                    'murray': 'NSW',
                    'new england': 'NSW',
                    'central west': 'NSW',
                    'north coast': 'NSW',
                    'south coast': 'NSW',
                    'western australia': 'WA',
                    'northern territory': 'NT',
                    'south australia': 'SA',
                    'victoria': 'VIC',
                    'queensland': 'QLD',
                    'tasmania': 'TAS',
                }
                return region_state_map.get(state, 'Unknown')
    
    # Check state keywords
    for state_code in ['SA', 'VIC', 'NSW', 'QLD', 'WA', 'NT', 'TAS', 'ACT']:
        state_keywords = LOCATION_PATTERNS.get(state_code, [])
        for keyword in state_keywords:
            if keyword in project_lower:
                return state_code
    
    return 'Unknown'

def research_all_projects():
    """Research all projects using smart patterns."""
    print("=" * 80)
    print("SMART LOCATION RESEARCH USING PATTERN MATCHING")
    print("=" * 80)
    
    # Load data
    csv_file = 'australia_battery_storage_RESEARCHED_PARTIAL.csv'
    if not os.path.exists(csv_file):
        csv_file = 'australia_battery_storage_CORRECTED.csv'
    
    df = pd.read_csv(csv_file)
    print(f"\n📊 Total projects: {len(df)}")
    
    # Find projects needing research
    needs_research = df[df['location_source'] == 'needs_research']
    print(f"🔍 Projects needing research: {len(needs_research)}")
    
    if len(needs_research) == 0:
        print("✅ All projects already have locations!")
        return
    
    print(f"\n🔎 Researching projects using pattern matching...")
    updated_count = 0
    
    for idx, row in needs_research.iterrows():
        project_name = row['title']
        
        # Guess state from project name
        state = guess_state_from_project_name(project_name)
        
        if state != 'Unknown':
            # Get coordinates for state capital
            if state in STATE_CAPITALS:
                lat, lon = STATE_CAPITALS[state]
                
                # Update DataFrame
                df.at[idx, 'latitude'] = lat
                df.at[idx, 'longitude'] = lon
                df.at[idx, 'state'] = state
                df.at[idx, 'location_source'] = 'pattern_match'
                
                updated_count += 1
                print(f"  ✅ {project_name:40s} → {state} (capital coordinates)")
            else:
                print(f"  ❓ {project_name:40s} → {state} (no coordinates)")
        else:
            print(f"  ❌ {project_name:40s} → Unknown location")
    
    # Save results
    output_file = 'australia_battery_storage_PATTERN_MATCHED.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\n✅ RESEARCH COMPLETE!")
    print(f"📊 Results:")
    print(f"   - Total projects: {len(df)}")
    print(f"   - Updated via pattern matching: {updated_count}")
    print(f"   - Still unknown: {len(needs_research) - updated_count}")
    
    # Show location sources
    print(f"\n📍 Location Sources:")
    source_counts = df['location_source'].value_counts()
    for source, count in source_counts.items():
        print(f"   - {source}: {count}")
    
    print(f"\n📊 State Distribution:")
    state_counts = df[df['state'] != 'Unknown']['state'].value_counts()
    for state, count in state_counts.items():
        print(f"   - {state}: {count}")
    
    print(f"\n📁 Saved to: {output_file}")
    
    # Show some still unknown
    still_unknown = df[df['location_source'] == 'needs_research']
    if len(still_unknown) > 0:
        print(f"\n⚠️  Projects still needing manual research:")
        for project in still_unknown['title'].head(15):
            print(f"   • {project}")
        if len(still_unknown) > 15:
            print(f"   ... and {len(still_unknown) - 15} more")
    
    print(f"\n" + "=" * 80)

if __name__ == '__main__':
    research_all_projects()