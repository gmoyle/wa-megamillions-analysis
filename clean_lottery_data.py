import json
from collections import defaultdict

def clean_lottery_data():
    # Read the raw data
    with open("wa_megamillions_all_years.json", "r") as f:
        raw_data = json.load(f)
    
    print(f"Raw data contains {len(raw_data)} entries")
    
    # Remove duplicates - use a set to track unique combinations
    seen = set()
    cleaned_data = []
    
    for entry in raw_data:
        # Create a unique key from date and numbers
        key = (entry["draw_date"], tuple(entry["numbers"]), entry["mega_ball"])
        
        if key not in seen:
            seen.add(key)
            cleaned_data.append(entry)
    
    print(f"Cleaned data contains {len(cleaned_data)} unique entries")
    
    # Save cleaned data
    with open("wa_megamillions_cleaned.json", "w") as f:
        json.dump(cleaned_data, f, indent=2)
    
    # Generate basic statistics
    years = defaultdict(int)
    for entry in cleaned_data:
        year = entry["draw_date"][:4]
        years[year] += 1
    
    print(f"\\nDrawings per year:")
    for year in sorted(years.keys()):
        print(f"  {year}: {years[year]} drawings")
    
    print(f"\\nTotal years: {len(years)}")
    print(f"Date range: {cleaned_data[0]['draw_date']} to {cleaned_data[-1]['draw_date']}")
    
    return cleaned_data

if __name__ == "__main__":
    clean_lottery_data()
