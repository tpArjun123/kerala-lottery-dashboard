import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import os

URL = "https://www.keralalotteryresultstoday.in/"
CSV_FILE = "kerala_lottery_data.csv"

def fetch_latest_result():
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(URL, headers=headers, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    # Note: Inspect the exact HTML classes/tags on keralalotteryresultstoday.in 
    # and adjust selectors below if the site layout updates.
    title_el = soup.find("h1") or soup.find("h2")
    title_text = title_el.get_text(strip=True) if title_el else "Unknown Draw"
    
    # Example structured extraction placeholder
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    # Map extracted lottery name cleanly for slicers
    lottery_types = [
        "Bhagyathara", "Sthree Sakthi", "Dhanalekshmi", 
        "Karunya Plus", "Suvarna Keralam", "Karunya", "Samrudhi", "Bumper"
    ]
    matched_type = next((lt for lt in lottery_types if lt.lower() in title_text.lower()), "Other")

    # Parse prize tables
    rows = []
    for tr in soup.select("table tr"):
        cols = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
        if len(cols) >= 2:
            rows.append({
                "Draw_Date": today_str,
                "Lottery_Type": matched_type,
                "Draw_Title": title_text,
                "Prize_Tier": cols[0],
                "Winning_Numbers": cols[1]
            })
    return pd.DataFrame(rows)

def update_dataset():
    new_df = fetch_latest_result()
    if new_df.empty:
        print("No new data parsed.")
        return

    if os.path.exists(CSV_FILE):
        existing_df = pd.read_csv(CSV_FILE)
        # Avoid duplicate entries for the same date & draw
        combined_df = pd.concat([existing_df, new_df]).drop_duplicates(
            subset=["Draw_Date", "Lottery_Type", "Prize_Tier"]
        )
    else:
        combined_df = new_df

    combined_df.to_csv(CSV_FILE, index=False)
    print(f"Updated {CSV_FILE} with {len(new_df)} rows.")

if __name__ == "__main__":
    update_dataset()
