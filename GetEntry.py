from kiteconnect import KiteConnect
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pandas as pd
import json, os, time
from pytz import timezone
import logging

# Import Telegram notifications
from telegram_notifications import (
    send_trade_notification,
    send_error_notification,
    send_system_status
)

tz = timezone("Asia/Kolkata")

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_logs.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

def log_trade_activity(action, stock_symbol, details=None):
    """Log all trade activities"""
    timestamp = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {action}: {stock_symbol}"
    if details:
        log_message += f" - {details}"
    logger.info(log_message)

def is_market_time_allowed():
    """Check if current time is before 2 PM for new trades"""
    now = datetime.now(tz)
    cutoff_time = now.replace(hour=14, minute=0, second=0, microsecond=0)
    
    if now >= cutoff_time:
        logger.warning(f"⏰ Trade cutoff time reached (2 PM). Current time: {now.strftime('%H:%M:%S')}")
        return False
    return True

def remove_stock_from_shortlist(stock_symbol: str):
    """Remove a stock from ShortListedStocks.json after successful trade"""
    try:
        if os.path.exists("ShortListedStocks.json"):
            with open("ShortListedStocks.json", "r") as f:
                shortlisted = json.load(f)
            
            # Remove the stock from all categories
            for category in ["best_buy", "buy", "best_sell", "sell"]:
                if stock_symbol in shortlisted.get(category, []):
                    shortlisted[category].remove(stock_symbol)
                    log_trade_activity("REMOVED_FROM_SHORTLIST", stock_symbol, f"Category: {category}")
            
            # Save the updated data back to file
            with open("ShortListedStocks.json", "w") as f:
                json.dump(shortlisted, f, indent=4)
            
            logger.info(f"Successfully removed {stock_symbol} from ShortListedStocks.json")
        else:
            logger.warning("ShortListedStocks.json not found")
    except Exception as e:
        logger.error(f"Error removing {stock_symbol} from shortlist: {e}")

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
                            logger.info("Using existing Kite session")
                            return kite
                    # If it's the old format without date, treat it as expired
                    else:
                        logger.info("Found old token format, creating new session")
                else:
                    logger.info("Invalid token format, creating new session")
        except Exception as e:
            logger.error(f"Error reading token file: {e}, creating new session")
    
    # If no valid token exists, create new session
    logger.info("Creating new Kite session...")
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
    logger.info("New Kite Session Created")
    return kite

# Get Kite session
kite = get_kite_session()

def load_existing_trades():
    """Load existing trades from trades.json"""
    try:
        if os.path.exists("trades.json"):
            with open("trades.json", "r") as f:
                return json.load(f)
        else:
            return {}
    except Exception as e:
        logger.error(f"Error loading trades: {e}")
        return {}

def save_trades_to_file():
    """Save current trades to trades.json"""
    try:
        with open("trades.json", "w") as f:
            json.dump(trades, f, indent=4)
        logger.info("✅ Trades saved to trades.json")
    except Exception as e:
        logger.error(f"❌ Error saving trades: {e}")

# Load existing trades at startup
trades = load_existing_trades()
trade_count = len(trades)
logger.info(f"Loaded {trade_count} existing trades from trades.json")

# Function to refresh kite session if needed
def refresh_kite_session():
    global kite
    try:
        # Test if current session is still valid by making a simple API call
        kite.instruments("NSE")
        logger.info("✅ Kite session is still valid")
    except Exception as e:
        logger.error(f"❌ Kite session expired: {e}")
        logger.info("🔄 Refreshing Kite session...")
        kite = get_kite_session()
        logger.info("✅ Kite session refreshed successfully")

#calculate the trade quantity:
def trade_quantity(current_price, stop_loss, trade_type):
    max_loss = 100
    if trade_type == "buy":
        loss = current_price - stop_loss
    else:
        loss = stop_loss - current_price
    
    if loss > max_loss:
        logger.warning(f"Can't take trade, loss is more then {max_loss}")
        return 0
    else:
        quantity = int(max_loss / loss)
        logger.info(f"Trade quantity calculated: {quantity}")
        return quantity

def place_trade(stock_symbol: str, side: str, at_price: float, stop_loss: float, quantity: int):
    global trade_count, trades
    
    # Check if it's before 2 PM
    if not is_market_time_allowed():
        log_trade_activity("TRADE_REJECTED", stock_symbol, "After 2 PM cutoff time")
        return "Trade rejected - after 2 PM cutoff time"
    
    logger.info(f"Current trade count: {trade_count}")
    
    if trade_count >= 5:
        logger.warning("We have enough trades for today!!!! ")
        log_trade_activity("TRADE_REJECTED", stock_symbol, "Maximum 5 trades reached")
        return "We have enough trades for today!!!!"
    
    # Check if this stock is already being traded
    if stock_symbol in trades:
        logger.warning(f"⚠️ {stock_symbol} is already being traded. Skipping...")
        log_trade_activity("TRADE_REJECTED", stock_symbol, "Already in trades")
        return f"Stock {stock_symbol} already in trades"
    
    instruments = kite.instruments("NSE")
    token = next((i["instrument_token"] for i in instruments if i["tradingsymbol"] == stock_symbol), None)
    if not token:
        logger.error(f"Symbol {stock_symbol} not found in NSE instruments.")
        log_trade_activity("TRADE_REJECTED", stock_symbol, "Symbol not found")
        raise ValueError(f"Symbol {stock_symbol} not found in NSE instruments.")

    transaction_type = kite.TRANSACTION_TYPE_BUY if side.lower() == "buy" else kite.TRANSACTION_TYPE_SELL
    try:
        # ✅ Step 1: Entry Order
        order_id = kite.place_order(
            variety=kite.VARIETY_REGULAR,
            exchange=kite.EXCHANGE_NSE,
            tradingsymbol=stock_symbol,
            transaction_type=transaction_type,
            quantity=quantity,
            product=kite.PRODUCT_MIS,
            order_type=kite.ORDER_TYPE_LIMIT,
            price=at_price,
            validity=kite.VALIDITY_DAY
        )
        logger.info(f"✅ Entry order placed: {order_id}")
        log_trade_activity("ENTRY_ORDER_PLACED", stock_symbol, f"Order ID: {order_id}, Price: {at_price}, Qty: {quantity}")

        # 🔄 OPTIONAL: Wait till entry order is filled (poll order status here)
        # Simplified: Just placing SL immediately assuming fill (can be improved)

        # ✅ Step 2: Stop Loss Order
        sl_transaction_type = kite.TRANSACTION_TYPE_SELL if transaction_type == kite.TRANSACTION_TYPE_BUY else kite.TRANSACTION_TYPE_BUY

        sl_order_id = kite.place_order(
            variety=kite.VARIETY_REGULAR,
            exchange=kite.EXCHANGE_NSE,
            tradingsymbol=stock_symbol,
            transaction_type=sl_transaction_type,
            quantity=quantity,
            product=kite.PRODUCT_MIS,
            order_type=kite.ORDER_TYPE_SL,
            price=stop_loss,           # Executed when triggered
            trigger_price=stop_loss,   # Triggers this stop loss
            validity=kite.VALIDITY_DAY
        )
        logger.info(f"✅ Stop Loss order placed: {sl_order_id}")
        log_trade_activity("STOPLOSS_ORDER_PLACED", stock_symbol, f"Order ID: {sl_order_id}, Price: {stop_loss}")

        trade_count += 1
        
        # Calculate multiple profit targets (1x, 2x, 3x, 4x, 5x)
        profit_targets = {}
        profit_targets_hit = {}
        
        if side.lower() == "buy":
            risk = at_price - stop_loss
            for i in range(1, 6):  # 1x to 5x
                target_price = at_price + (risk * i)
                profit_targets[f"profit_target_{i}x"] = round(target_price, 2)
                profit_targets_hit[f"profit_target_{i}x_hit"] = False
        else:  # sell
            risk = stop_loss - at_price
            for i in range(1, 6):  # 1x to 5x
                target_price = at_price - (risk * i)
                profit_targets[f"profit_target_{i}x"] = round(target_price, 2)
                profit_targets_hit[f"profit_target_{i}x_hit"] = False
        
        # Add new trade to existing trades (not overwrite)
        trades[stock_symbol] = {
            "order_id": order_id,
            "sl_order_id": sl_order_id,
            "quantity": quantity,
            "at_price": at_price,
            "stop_loss": stop_loss,
            "trade_type": side,
            "entry_time": datetime.now(tz).isoformat(),
            "instrument_token": token,
            **profit_targets,
            **profit_targets_hit
        }
        
        # Save trades to file
        save_trades_to_file()
        
        # Log trade details
        log_trade_activity("TRADE_PLACED", stock_symbol, 
                          f"Type: {side.upper()}, Entry: {at_price}, SL: {stop_loss}, Qty: {quantity}")
        
        # Send Telegram notification for new trade
        try:
            send_trade_notification(stock_symbol, side, quantity, at_price, stop_loss, order_id)
        except Exception as e:
            logger.error(f"Failed to send Telegram notification: {e}")
        
        remove_stock_from_shortlist(stock_symbol)
        return order_id

    except Exception as e:
        logger.error(f"❌ Error placing order for {stock_symbol}: {e}")
        log_trade_activity("TRADE_ERROR", stock_symbol, f"Error: {str(e)}")
        
        # Send Telegram error notification
        try:
            send_error_notification(str(e), f"Trade placement for {stock_symbol}")
        except Exception as telegram_error:
            logger.error(f"Failed to send Telegram error notification: {telegram_error}")
        
        return None

def job():
    global trade_count
    
    # 🔄 Refresh Kite session before starting
    refresh_kite_session()
    
    # 🧾 Your symbol list if you want to hardcode
    # symbols = ["UNITDSPR", "DIVISLAB", "DLF", "JSWENERGY", "EICHERMOT"]

    # 📥 Load shortlisted.json
    with open("ShortListedStocks.json") as f:
        shortlisted = json.load(f)
    symbols = shortlisted.get("best_sell", []) + shortlisted.get("best_buy", []) + shortlisted.get("sell", []) + shortlisted.get("buy", [])
    
    # Remove duplicates while preserving order
    seen = set()
    symbols = [s for s in symbols if not (s in seen or seen.add(s))]

    # 🔍 Get instrument dump and map symbols to tokens
    instrument_df = pd.DataFrame(kite.instruments("NSE"))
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
    # now = datetime(2025, 7, 2, 10, 00, tzinfo=tz)  # Mock date and time for testing
    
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
    previous_candle_start = previous_candle_end - timedelta(minutes=15)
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

    # 🔁 Loop through all your stocks
    for symbol, token in symbol_token_map.items():
        # print(symbol, token)
        try:
            data = kite.historical_data(
                token,
                from_date=bollinger_start,
                to_date=now,
                interval=interval
            )

            df = pd.DataFrame(data)
            # print("Total rows in df:", len(df))
            # print(df.tail())
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)

            print(f"\n=== Analyzing {symbol} for entry ===")
            print(f"Data range: {df.index.min()} to {df.index.max()}")
            print(f"Total candles: {len(df)}")

            # Bollinger Bands
            df['MA20'] = df['close'].rolling(window=bollinger_window).mean()
            df['STD20'] = df['close'].rolling(window=bollinger_window).std()
            df['Upper'] = df['MA20'] + 2 * df['STD20']
            df['Lower'] = df['MA20'] - 2 * df['STD20']
                                              
            # Slice candles
            try:
                row = df.loc[previous_candle_end - timedelta(minutes=15)]
                print(f"Found candle at: {row.name}")
                print(f"Candle data: Open={row['open']}, Close={row['close']}, Upper={row['Upper']}, Lower={row['Lower']}")
            except KeyError:
                print(f"Warning: No candle found at expected time {previous_candle_end - timedelta(minutes=15)}")
                # Fallback: use the last available candle
                if len(df) > 0:
                    row = df.iloc[-1]
                    print(f"Using last available candle at: {row.name}")
                else:
                    print(f"No data available for {symbol}")
                    continue

            stock_data = {
                "previous_candles": [],
                "current_candle": {},
                "is_open_inside_bb": None,
                "signal": None
            }

            stock_data["previous_candles"].append({
                "time": str(row.name),  # assuming index is datetime
                "open": round(float(row["open"]), 2),
                "high": round(float(row["high"]), 2),
                "low": round(float(row["low"]), 2),
                "close": round(float(row["close"]), 2),
                "upper_band": round(float(row["Upper"]), 2),
                "lower_band": round(float(row["Lower"]), 2)
            })
            # print(stock_data)

            # Signal checks
            if row["close"] < row["Upper"] and row["close"] > row["Lower"]:
                if symbol in shortlisted.get("best_buy"):
                    print(f"🟢 Best Buy entry signal found in {symbol}")
                    quantity = trade_quantity(current_price=float(row["close"])+1, stop_loss=float(row["open"])-1, trade_type="buy")
                    if quantity > 0:
                        var = place_trade(symbol, "buy", at_price=float(row["close"])+1, stop_loss=float(row["open"])-1, quantity=quantity)
                        print("I am here")
                        print(var)
                    else:
                        print(f"Skipping trade for {symbol} - invalid quantity")
                    
                elif symbol in shortlisted.get("best_sell"):
                    print(f"🔻 Best Sell entry signal found in {symbol}")
                    quantity = trade_quantity(current_price=float(row["close"])-1, stop_loss=float(row["open"])+1, trade_type="sell")
                    if quantity > 0:
                        place_trade(symbol, "sell", at_price=float(row["close"])-1, stop_loss=float(row["open"])+1, quantity=quantity)
                    else:
                        print(f"Skipping trade for {symbol} - invalid quantity")

                elif symbol in shortlisted.get("buy"):
                    print(f"🟢 Buy entry signal found in {symbol}")
                    quantity = trade_quantity(current_price=float(row["close"])+1, stop_loss=float(row["open"])-1, trade_type="buy")
                    if quantity > 0:
                        place_trade(symbol, "buy", at_price=float(row["close"])+1, stop_loss=float(row["open"])-1, quantity=quantity)
                    else:
                        print(f"Skipping trade for {symbol} - invalid quantity")

                elif symbol in shortlisted.get("sell"):
                    print(f"🔻 Sell entry signal found in {symbol}")
                    quantity = trade_quantity(current_price=float(row["close"])-1, stop_loss=float(row["open"])+1, trade_type="sell")
                    if quantity > 0:
                        place_trade(symbol, "sell", at_price=float(row["close"])-1, stop_loss=float(row["open"])+1, quantity=quantity)
                    else:
                        print(f"Skipping trade for {symbol} - invalid quantity")
            else:
                print(f"No entry signal for {symbol} - price not within Bollinger Bands")

            print(f"Trade count after processing {symbol}: {trade_count}")  # Debug print
        except Exception as e:
            result[symbol] = {"error": str(e)}

if __name__ == "__main__":
    # while True:
    #     job()
        # time.sleep(15 * 60)  # 15 minutes
    job()