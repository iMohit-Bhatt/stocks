import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook, load_workbook
from datetime import datetime
import json, os, time, csv
from difflib import get_close_matches

EXCEL_FILE = "stock_hourly_data.xlsx"

def get_price_header():
    now = datetime.now()
    hour_str = now.strftime('%H:00')
    return f"Price at {hour_str}"

def build_symbol_mapping():
    print("I am getting called")
    mapping = {}
    with open("nifty100.csv", newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            company_name = row["Company Name"].strip()
            symbol = row["Symbol"].strip()
            mapping[company_name] = symbol
    return mapping

symbol_mapping = build_symbol_mapping()

def enrich_with_symbol(data):
    for item in data:
        name = item["stock"].strip()
        
        # Try exact match first
        symbol = symbol_mapping.get(name)
        
        # If not found, try to find a close match
        if not symbol:
            closest_match = get_close_matches(name, symbol_mapping.keys(), n=1, cutoff=0.6)
            if closest_match:
                symbol = symbol_mapping[closest_match[0]]
        
        item["symbol"] = symbol
    return data


def fetch_data(url, reverse):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    table = soup.find('table')
    data = []
    if table:
        rows = table.find_all('tr')[1:]  # Skip header
        for row in rows:  
            cols = row.find_all('td')
            if len(cols) >= 3:
                stock_name = cols[0].get_text(strip=True)
                try:
                    price_change = float(cols[1].get_text(strip=True).replace(',', ''))
                    old_price = float(cols[2].get_text(strip=True).replace(',', ''))
                    percentage = ((price_change - old_price) / old_price) * 100
                    data.append({"stock": stock_name, "new_price": price_change, "old_price": old_price, "%change": round(percentage, 2)})
                except ValueError:
                    print("getting valueerror")
                    continue
        
    data = sorted(data, key=lambda x: x["%change"], reverse=reverse)
    data =  enrich_with_symbol(data[:10]) #top 10 only
    return data

def save_to_json(gainers, losers):
    now = datetime.now()
    date_folder = now.strftime('%d_%b_%Y')  # e.g., 17_May_2025
    time_folder = now.strftime('%H%M')       # e.g., 0915

    base_dir = os.path.join("StocksData", date_folder, time_folder)
    os.makedirs(base_dir, exist_ok=True)

    with open(os.path.join(base_dir, "gainers.json"), "w") as f:
        json.dump(gainers, f, indent=2)

    with open(os.path.join(base_dir, "losers.json"), "w") as f:
        json.dump(losers, f, indent=2)

    print(f"[{now.strftime('%Y-%m-%d %H:%M')}] Data saved to {base_dir}")


def job():
    print(f"Fetching data at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    gainers_url = 'https://economictimes.indiatimes.com/stocks/marketstats?type=hourly-gainers&filter=2510'
    losers_url = 'https://economictimes.indiatimes.com/stocks/marketstats?type=hourly-losers&filter=2510'

    gainers = fetch_data(gainers_url, True)
    losers = fetch_data(losers_url, False)

    save_to_json(gainers, losers)

# if __name__ == "__main__":
#     while True:
#         job()
#         time.sleep(15 * 60)  # 15 minutes