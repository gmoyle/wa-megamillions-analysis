import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import re

BASE_URL = "https://www.walottery.com/WinningNumbers/PastDrawings.aspx"
GAME_NAME = "megamillions"

def get_year_data(year):
    params = {
        "gamename": GAME_NAME,
        "unittype": "year",
        "unitcount": year
    }
    print(f"  Making request for year {year}...")
    r = requests.get(BASE_URL, params=params)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    
    # Look for drawing data in the HTML
    year_results = []
    
    # The structure seems to be tables with dates followed by number combinations
    tables = soup.find_all("table")
    
    for table in tables:
        rows = table.find_all("tr")
        
        current_date = None
        for row in rows:
            cols = [c.get_text(strip=True) for c in row.find_all(["td", "th"])]
            
            if not cols:
                continue
                
            # Check if this row contains a date
            first_col = cols[0]
            
            # Look for date patterns like "Tue, Dec 31, 2024"
            date_match = re.search(r'(\w{3}),\s+(\w{3})\s+(\d{1,2}),\s+(\d{4})', first_col)
            if date_match:
                try:
                    # Parse the date
                    date_str = f"{date_match.group(2)} {date_match.group(3)}, {date_match.group(4)}"
                    current_date = datetime.strptime(date_str, "%b %d, %Y").strftime("%Y-%m-%d")
                    continue
                except:
                    continue
            
            # Look for number combinations
            # Pattern like "132227293501Megaplierx02" where first part has the numbers
            if current_date and len(first_col) > 10 and first_col[0].isdigit():
                # Extract the number part (before "Megaplier" or other text)
                number_part = re.sub(r'[a-zA-Z].*$', '', first_col)
                
                if len(number_part) >= 12:  # Should be at least 12 digits (6 numbers of 2 digits each)
                    try:
                        # Split into 2-digit numbers
                        numbers = []
                        for i in range(0, len(number_part), 2):
                            if i + 1 < len(number_part):
                                num = int(number_part[i:i+2])
                                if 1 <= num <= 70:  # Valid range for main numbers
                                    numbers.append(num)
                        
                        if len(numbers) >= 6:
                            # Last number is typically the Mega Ball
                            mega_ball = numbers[-1]
                            main_numbers = numbers[:-1][:5]  # Take first 5 as main numbers
                            
                            # Validate mega ball range
                            if 1 <= mega_ball <= 25 and len(main_numbers) == 5:
                                year_results.append({
                                    "draw_date": current_date,
                                    "numbers": sorted(main_numbers),
                                    "mega_ball": mega_ball
                                })
                                current_date = None  # Reset for next drawing
                    except:
                        continue

    print(f"  Parsed {len(year_results)} valid draws for {year}")
    return year_results

def main():
    current_year = 2024
    all_results = []
    consecutive_empty_years = 0
    
    while consecutive_empty_years < 3:
        print(f"Fetching {current_year}...")
        data = get_year_data(current_year)
        if not data:
            consecutive_empty_years += 1
            print(f"  No data found for {current_year}")
        else:
            consecutive_empty_years = 0
            all_results.extend(data)
        current_year -= 1
        
        if current_year < 1990:
            break

    # Sort oldest → newest
    all_results.sort(key=lambda x: x["draw_date"])
    
    filename = "wa_megamillions_all_years.json"
    with open(filename, "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"Saved {len(all_results)} draws to {filename}")
    
    # Show sample of results
    if all_results:
        print(f"\\nFirst drawing: {all_results[0]}")
        print(f"Last drawing: {all_results[-1]}")

if __name__ == "__main__":
    main()
