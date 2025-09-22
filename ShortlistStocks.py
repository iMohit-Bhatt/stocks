from kiteconnect import KiteConnect
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pandas as pd
import json, os, time
from pytz import timezone
import glob

tz = timezone("Asia/Kolkata")

load_dotenv()

def get_latest_stocks_data():
    # Get today's date in the required format
    today = datetime.now().strftime("%d_%b_%Y")
    
    # Find the latest time directory for today
    today_dir = os.path.join("StocksData", today)
    if not os.path.exists(today_dir):
        print(f"No data directory found for today ({today})")
        return []
    
    # Get all time directories and sort them
    time_dirs = sorted([d for d in os.listdir(today_dir) if os.path.isdir(os.path.join(today_dir, d))])
    if not time_dirs:
        print("No time directories found for today")
        return []
    
    latest_time = time_dirs[-1]
    latest_dir = os.path.join(today_dir, latest_time)
    
    # Read both gainers and losers files
    symbols = set()
    for file_name in ["gainers.json", "losers.json"]:
        file_path = os.path.join(latest_dir, file_name)
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                data = json.load(f)
                for stock in data:
                    # Check if %change is >= 1 or <= -1 and symbol exists
                    if (abs(stock.get("%change", 0)) >= 1 and 
                        stock.get("symbol") is not None):
                        symbols.add(stock["symbol"])
    
    return list(symbols)

def get_kite_session():
    # Initialize Kite
    kite = KiteConnect(api_key=os.getenv("API_KEY"))
    
    # Configure longer timeout for better reliability
    kite.reqsession.timeout = 30  # 30 seconds timeout
    
    # Check if token file exists and is not expired
    token_file = "kite_token.json"
    if os.path.exists(token_file):
        try:
            with open(token_file, "r") as f:
                token_data = json.load(f)
                # Handle both old and new token formats
                if isinstance(token_data, dict) and "access_token" in token_data:
                    # If it's the new format with date
                    if "date" in token_data:
                        token_date = datetime.fromisoformat(token_data["date"])
                        if token_date.date() == datetime.now().date():
                            kite.set_access_token(token_data["access_token"])
                            print("Using existing Kite session")
                            return kite
                    # If it's the old format without date, treat it as expired
                    else:
                        print("Found old token format, creating new session")
                else:
                    print("Invalid token format, creating new session")
        except Exception as e:
            print(f"Error reading token file: {e}, creating new session")
    
    # If no valid token exists, create new session
    print(kite.login_url())
    print("Open the link in the browser and get the request token from the redirected url")
    token = input("Enter the request token: ")
    data = kite.generate_session(token, api_secret=os.getenv("API_SECRET"))
    
    # Save token with current date
    token_data = {
        "access_token": data["access_token"],
        "date": datetime.now().isoformat()
    }
    with open(token_file, "w") as f:
        json.dump(token_data, f)
    
    kite.set_access_token(data["access_token"])
    print("New Kite Session Created")
    return kite

# Get Kite session
kite = get_kite_session()

# Function to refresh kite session if needed
def refresh_kite_session():
    global kite
    try:
        # Ensure timeout is set
        kite.reqsession.timeout = 30
        # Test if current session is still valid by making a simple API call
        kite.instruments("NSE")
        print("✅ Kite session is still valid")
    except Exception as e:
        print(f"❌ Kite session expired: {e}")
        print("🔄 Refreshing Kite session...")
        kite = get_kite_session()
        print("✅ Kite session refreshed successfully")

def job():
    # 🔄 Refresh Kite session before starting
    refresh_kite_session()
    
    # Get symbols dynamically from gainers and losers
    symbols = get_latest_stocks_data()
    # symbols = ['TORNTPHARM', 'BEL', 'SHRIRAMFIN', 'ENRIN']
    if not symbols:
        print("No stocks found matching the criteria")
        return
    
    print(f"Found {len(symbols)} stocks to analyze: {symbols}")

    # 🔍 Get instrument dump and map symbols to tokens with retry
    print("📡 Fetching NSE instruments...")
    max_retries = 3
    instrument_df = None
    
    for attempt in range(1, max_retries + 1):
        try:
            print(f"Attempt {attempt}/{max_retries} to get instruments...")
            instruments = kite.instruments("NSE")
            instrument_df = pd.DataFrame(instruments)
            print(f"✅ Successfully got {len(instrument_df)} instruments")
            break
        except Exception as e:
            print(f"❌ Attempt {attempt} failed: {e}")
            if attempt < max_retries:
                print(f"⏳ Waiting 5 seconds before retry...")
                time.sleep(5)
            else:
                print("❌ All attempts failed. Exiting...")
                return
    
    if instrument_df is None:
        print("❌ Failed to get instruments after all retries")
        return
    
    symbol_token_map = {
        row['tradingsymbol']: row['instrument_token']
        for _, row in instrument_df.iterrows()
        if row['tradingsymbol'] in symbols
    }

    # 🕒 Time setup
    interval = "15minute"
    bollinger_window = 20
    
    # Use current time with timezone awareness
    now = datetime.now(tz).replace(second=0, microsecond=0)
    # now = datetime(2025, 7, 2, 9, 45, tzinfo=tz)  # Mock date and time for testing
    
    # Ensure we're within market hours (9:15 AM to 3:30 PM IST)
    market_start = now.replace(hour=9, minute=15, second=0, microsecond=0)
    market_end = now.replace(hour=15, minute=30, second=0, microsecond=0)
    
    # If current time is outside market hours, use the last market close time
    if now < market_start or now > market_end:
        print(f"Current time {now.strftime('%Y-%m-%d %H:%M:%S %Z')} is outside market hours")
        if now < market_start:
            # If before market opens, use yesterday's market close
            now = (now - timedelta(days=1)).replace(hour=15, minute=30, second=0, microsecond=0)
        else:
            # If after market closes, use today's market close
            now = now.replace(hour=15, minute=30, second=0, microsecond=0)
        print(f"Using market close time: {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    
    current_candle_start = now.replace(minute=(now.minute // 15) * 15)
    previous_candle_end = current_candle_start
    previous_candle_start = previous_candle_end - timedelta(minutes=30)
    bollinger_start = previous_candle_end - timedelta(days=5, minutes=15 * (bollinger_window + 1))

    # All datetime objects are already timezone-aware
    print(f"Analysis time range:")
    print(f"  Current time: {now}")
    print(f"  Current candle start: {current_candle_start}")
    print(f"  Previous candle end: {previous_candle_end}")
    print(f"  Previous candle start: {previous_candle_start}")
    print(f"  Bollinger start: {bollinger_start}")

    # 📦 Final output
    result = {}
    final_signals = {
        "best_buy": [],
        "buy": [],
        "best_sell": [],
        "sell": []
    }

    # 🔁 Loop through all your stocks
    for symbol, token in symbol_token_map.items():
        try:
            data = kite.historical_data(
                token,
                from_date=bollinger_start,
                to_date=now,
                interval=interval
            )

            df = pd.DataFrame(data)
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)

            print(f"\n=== Analyzing {symbol} ===")
            print(f"Data range: {df.index.min()} to {df.index.max()}")
            print(f"Total candles: {len(df)}")

            # Bollinger Bands
            df['MA20'] = df['close'].rolling(window=bollinger_window).mean()
            df['STD20'] = df['close'].rolling(window=bollinger_window).std()
            df['Upper'] = df['MA20'] + 2 * df['STD20']
            df['Lower'] = df['MA20'] - 2 * df['STD20']
            # Slice candles
            previous_two = df.loc[previous_candle_start:previous_candle_end - timedelta(minutes=15)]
            
            print(f"Previous two candles found: {len(previous_two)}")
            if len(previous_two) > 0:
                print(f"Time range for previous_two: {previous_two.index.min()} to {previous_two.index.max()}")
            
            # Fallback: if we don't have exactly 2 candles, get the last 2 available candles
            if len(previous_two) != 2:
                print(f"Warning: Expected 2 candles, found {len(previous_two)}. Using last 2 available candles.")
                previous_two = df.tail(2)
                print(f"Using candles from: {previous_two.index.min()} to {previous_two.index.max()}")

            stock_data = {
                "previous_candles": [],
                "signal": None
            }

            for idx, row in previous_two.iterrows():
                print("working")
                stock_data["previous_candles"].append({
                    "time": str(idx),
                    "open": round(float(row["open"]), 2),
                    "high": round(float(row["high"]), 2),
                    "low": round(float(row["low"]), 2),
                    "close": round(float(row["close"]), 2),
                    "upper_band": round(float(row["Upper"]), 2),
                    "lower_band": round(float(row["Lower"]), 2)
                })
            print("this is stock data")
            print(stock_data)
            # Ensure we have exactly 2 previous candles
            if len(previous_two) == 2:
                candle_1 = previous_two.iloc[-1]
                candle_2 = previous_two.iloc[-2]

                # Check Best Sell Signal
                best_sell_signal = (
                    (candle_1["close"] > candle_1["Upper"] and candle_1["open"] > candle_1["Upper"]) and
                    (candle_2["close"] > candle_2["Upper"] and candle_2["open"] > candle_2["Upper"])
                )
                # Check Sell Signal
                sell_signal = (
                    candle_1["close"] > candle_1["Upper"] and candle_2["close"] > candle_2["Upper"]
                )

                # Check Best Buy Signal
                best_buy_signal = (
                    (candle_1["close"] < candle_1["Lower"] and candle_1["open"] < candle_1["Lower"]) and
                    (candle_2["close"] < candle_2["Lower"] and candle_2["open"] < candle_2["Lower"])
                )

                # Check Buy Signal
                buy_signal = (
                    candle_1["close"] < candle_1["Lower"] and candle_2["close"] < candle_2["Lower"]
                )

                if best_sell_signal:
                    print(f"🔻 Best Sell Signal found in {symbol}")
                    stock_data["signal"] = "Best sell"
                    final_signals["best_sell"].append(symbol)

                elif not best_sell_signal and sell_signal:
                    print(f"🔻 Sell Signal found in {symbol}")
                    stock_data["signal"] = "sell"
                    final_signals["sell"].append(symbol)

                elif best_buy_signal:
                    print(f"🟢 Best Buy Signal found in {symbol}")
                    stock_data["signal"] = "Best buy"
                    final_signals["best_buy"].append(symbol)
                
                elif not best_buy_signal and buy_signal:
                    print(f"🟢 Buy Signal found in {symbol}")
                    stock_data["signal"] = "buy"
                    final_signals["buy"].append(symbol)

                else:
                    print(f"No Entry Found in {symbol}")
            print("See Ruslt")
            result[symbol] = stock_data
            print("result:", json.dumps(result, indent=4, default=str))

        except Exception as e:
            result[symbol] = {"error": str(e)}
    
    # Load existing data if file exists
    existing_data = {
        "best_buy": [],
        "buy": [],
        "best_sell": [],
        "sell": []
    }
    
    if os.path.exists("ShortListedStocks.json"):
        try:
            with open("ShortListedStocks.json", "r") as f:
                existing_data = json.load(f)
                print("Loaded existing data from ShortListedStocks.json")
        except Exception as e:
            print(f"Error reading existing file: {e}, starting fresh")
    
    # Append new signals to existing data (avoid duplicates)
    for signal_type in final_signals:
        for symbol in final_signals[signal_type]:
            if symbol not in existing_data[signal_type]:
                existing_data[signal_type].append(symbol)
                print(f"Added {symbol} to {signal_type}")
            else:
                print(f"{symbol} already exists in {signal_type}")
    
    # Save the combined data
    with open("ShortListedStocks.json", "w") as f:
        json.dump(existing_data, f, indent=4)

    print("Final shortlisted signals (including existing):")
    print(json.dumps(existing_data, indent=4))


if __name__ == "__main__":
    job()
    # while True:
    #     job()
    #     time.sleep(15 * 60)  # 15 minutes