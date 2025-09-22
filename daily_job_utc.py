from datetime import datetime, timedelta
from FindStocksET import job as find_stocks_et
from ShortlistStocks import job as shortlist_stocks
from GetEntry import job as get_entry
import time
import traceback
from pytz import timezone, utc
import json
import os
from kiteconnect import KiteConnect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Use UTC for calculations, then convert to IST for display
utc_tz = utc
ist_tz = timezone("Asia/Kolkata")

def get_ist_time():
    """
    Get current IST time using UTC as base
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    return ist_now

def load_kite_session():
    """
    Load Kite session from token file
    """
    try:
        with open("kite_token.json", "r") as f:
            token_data = json.load(f)
        
        kite = KiteConnect(api_key=os.getenv("API_KEY"))
        kite.set_access_token(token_data["access_token"])
        return kite
    except Exception as e:
        print(f"❌ Error loading Kite session: {e}")
        return None

def exit_all_positions():
    """
    Exit all open positions at market price
    """
    print("🔄 Exiting all open positions...")
    
    kite = load_kite_session()
    if not kite:
        print("❌ Could not load Kite session")
        return False
    
    try:
        # Get current positions
        positions = kite.positions()
        
        if not positions or not positions.get("net"):
            print("✅ No open positions found")
            return True
        
        net_positions = positions["net"]
        exit_orders = []
        
        for position in net_positions:
            if position["quantity"] != 0:  # Only positions with quantity
                symbol = position["tradingsymbol"]
                quantity = abs(position["quantity"])
                side = "SELL" if position["quantity"] > 0 else "BUY"
                
                print(f"📊 Exiting {symbol}: {quantity} shares ({side})")
                
                try:
                    # Place market order to exit position
                    order_id = kite.place_order(
                        variety=kite.VARIETY_REGULAR,
                        exchange=kite.EXCHANGE_NSE,
                        tradingsymbol=symbol,
                        transaction_type=side,
                        quantity=quantity,
                        product=kite.PRODUCT_MIS,
                        order_type=kite.ORDER_TYPE_MARKET
                    )
                    
                    exit_orders.append({
                        "symbol": symbol,
                        "quantity": quantity,
                        "side": side,
                        "order_id": order_id
                    })
                    
                    print(f"✅ Exit order placed for {symbol}: Order ID {order_id}")
                    
                except Exception as e:
                    print(f"❌ Error exiting {symbol}: {e}")
        
        print(f"📋 Total exit orders placed: {len(exit_orders)}")
        return True
        
    except Exception as e:
        print(f"❌ Error getting positions: {e}")
        return False

def cancel_all_orders():
    """
    Cancel all pending orders (including stop-loss orders)
    """
    print("🔄 Cancelling all pending orders...")
    
    kite = load_kite_session()
    if not kite:
        print("❌ Could not load Kite session")
        return False
    
    try:
        # Get all orders
        orders = kite.orders()
        
        if not orders:
            print("✅ No pending orders found")
            return True
        
        cancelled_count = 0
        
        for order in orders:
            # Cancel only pending orders (not completed/cancelled)
            if order["status"] in ["PENDING", "TRANSIT"]:
                symbol = order["tradingsymbol"]
                order_id = order["order_id"]
                
                print(f"📊 Cancelling order for {symbol}: Order ID {order_id}")
                
                try:
                    kite.cancel_order(
                        variety=kite.VARIETY_REGULAR,
                        order_id=order_id
                    )
                    
                    cancelled_count += 1
                    print(f"✅ Order cancelled for {symbol}")
                    
                except Exception as e:
                    print(f"❌ Error cancelling order for {symbol}: {e}")
        
        print(f"📋 Total orders cancelled: {cancelled_count}")
        return True
        
    except Exception as e:
        print(f"❌ Error getting orders: {e}")
        return False

def cleanup_trades_file():
    """
    Clean up trades.json file after market close
    """
    print("🧹 Cleaning up trades file...")
    
    try:
        if os.path.exists("trades.json"):
            # Backup current trades
            backup_file = f"trades_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open("trades.json", "r") as f:
                trades_data = json.load(f)
            
            with open(backup_file, "w") as f:
                json.dump(trades_data, f, indent=4)
            
            print(f"✅ Trades backed up to {backup_file}")
            
            # Clear trades.json for next day
            with open("trades.json", "w") as f:
                json.dump({}, f)
            
            print("✅ Trades file cleared for next day")
        else:
            print("✅ No trades file found")
            
    except Exception as e:
        print(f"❌ Error cleaning up trades file: {e}")

def market_close_cleanup():
    """
    Perform market close cleanup at 3:14 PM
    """
    print("🏁 MARKET CLOSE CLEANUP")
    print("=" * 50)
    
    ist_now = get_ist_time()
    print(f"⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Exit all positions
    exit_success = exit_all_positions()
    
    # Cancel all orders
    cancel_success = cancel_all_orders()
    
    # Clean up trades file
    cleanup_trades_file()
    
    if exit_success and cancel_success:
        print("✅ Market close cleanup completed successfully")
    else:
        print("⚠️ Some cleanup operations failed")
    
    print("=" * 50)

def wait_until_target_time(target_hour=9, target_minute=45):
    """
    Wait until the target time (9:45 AM IST by default)
    Uses UTC for calculations to be timezone-independent
    """
    # Get current UTC time
    utc_now = datetime.now(utc_tz)
    
    # Convert target time to UTC
    ist_target = utc_now.astimezone(ist_tz).replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
    utc_target = ist_target.astimezone(utc_tz)
    
    # If target time has already passed today, wait until tomorrow
    if utc_now >= utc_target:
        utc_target = utc_target + timedelta(days=1)
    
    wait_seconds = (utc_target - utc_now).total_seconds()
    
    # Display in IST for user
    ist_now = utc_now.astimezone(ist_tz)
    ist_target_display = utc_target.astimezone(ist_tz)
    
    print(f"⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target time (IST): {ist_target_display.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏳ Waiting {wait_seconds:.0f} seconds ({wait_seconds/60:.1f} minutes) until target time...")
    
    # Wait in smaller intervals to allow for graceful interruption
    while wait_seconds > 0:
        sleep_interval = min(60, wait_seconds)  # Check every minute or remaining time
        time.sleep(sleep_interval)
        wait_seconds -= sleep_interval
        
        # Show progress every 5 minutes
        if wait_seconds > 0 and int(wait_seconds) % 300 < 60:
            remaining_minutes = wait_seconds / 60
            print(f"⏳ Still waiting... {remaining_minutes:.1f} minutes remaining")
    
    final_ist_time = datetime.now(utc_tz).astimezone(ist_tz)
    print(f"✅ Reached target time: {final_ist_time.strftime('%Y-%m-%d %H:%M:%S')}")
    return True

def is_before_cutoff_time():
    """
    Check if current time is before 3:14 PM IST cutoff
    Uses UTC for calculations
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    ist_cutoff = ist_now.replace(hour=15, minute=14, second=0, microsecond=0)
    utc_cutoff = ist_cutoff.astimezone(utc_tz)
    
    return utc_now < utc_cutoff

def is_market_close_time():
    """
    Check if current time is exactly 3:14 PM IST
    Uses UTC for calculations
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    ist_close = ist_now.replace(hour=15, minute=14, second=0, microsecond=0)
    utc_close = ist_close.astimezone(utc_tz)
    
    # Check if we're within 1 minute of 3:14 PM
    time_diff = abs((utc_now - utc_close).total_seconds())
    return time_diff <= 60

def get_next_run_time():
    """
    Calculate the next run time (every 15 minutes) in UTC
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    
    # Round down to the nearest 15-minute interval in IST
    minutes = ist_now.minute
    rounded_minutes = (minutes // 15) * 15
    
    ist_next_run = ist_now.replace(minute=rounded_minutes, second=0, microsecond=0)
    
    # If we're already at a 15-minute mark, add 15 minutes
    if ist_next_run <= ist_now:
        ist_next_run = ist_next_run + timedelta(minutes=15)
    
    # Convert back to UTC
    utc_next_run = ist_next_run.astimezone(utc_tz)
    
    return utc_next_run

def wait_until_next_run():
    """
    Wait until the next 15-minute interval
    Uses UTC for calculations
    """
    utc_next_run = get_next_run_time()
    utc_now = datetime.now(utc_tz)
    wait_seconds = (utc_next_run - utc_now).total_seconds()
    
    if wait_seconds > 0:
        ist_now = utc_now.astimezone(ist_tz)
        ist_next_run = utc_next_run.astimezone(ist_tz)
        
        print(f"⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Next run time (IST): {ist_next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏳ Waiting {wait_seconds:.0f} seconds ({wait_seconds/60:.1f} minutes)...")
        
        # Wait in smaller intervals
        while wait_seconds > 0:
            sleep_interval = min(30, wait_seconds)  # Check every 30 seconds
            time.sleep(sleep_interval)
            wait_seconds -= sleep_interval
            
            # Show progress every 5 minutes
            if wait_seconds > 0 and int(wait_seconds) % 300 < 30:
                remaining_minutes = wait_seconds / 60
                print(f"⏳ Still waiting... {remaining_minutes:.1f} minutes remaining")
        
        final_ist_time = datetime.now(utc_tz).astimezone(ist_tz)
        print(f"✅ Reached run time: {final_ist_time.strftime('%Y-%m-%d %H:%M:%S')}")

def job():
    try:
        ist_now = get_ist_time()
        print(f"\n🕐 Starting job at {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
        print("1️⃣ Finding stocks...")
        find_stocks_et()
        
        print("\n2️⃣ Shortlisting stocks...")
        shortlist_stocks()
        
        print("\n3️⃣ Getting entry signals...")
        get_entry()
        
        ist_complete = get_ist_time()
        print(f"\n✅ Job completed successfully at {ist_complete.strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error in job execution: {e}")
        print("📋 Full traceback:")
        traceback.print_exc()
        print("=" * 50)

def run_daily_job():
    """
    Run the daily job at exactly 9:45 AM IST, then every 15 minutes until 3:14 PM IST
    Uses UTC for calculations to be timezone-independent
    """
    print("🚀 Starting Auto-Trader daily job (UTC-based)...")
    print("⏰ Will run at exactly 9:45 AM IST, then every 15 minutes until 3:14 PM IST")
    print("🏁 Will exit all positions and cancel orders at 3:14 PM IST")
    print("🌍 Uses UTC for calculations - independent of machine timezone")
    print("=" * 50)
    
    # Wait until 9:45 AM IST for the first run
    wait_until_target_time(10, 00)
    
    while True:
        try:
            # Check if we're past the cutoff time
            if not is_before_cutoff_time():
                ist_now = get_ist_time()
                print(f"\n⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
                print("🛑 Reached 3:14 PM IST cutoff time. Stopping daily job.")
                print("💡 The job will resume tomorrow at 9:45 AM IST")
                break
            
            # Check if it's market close time (3:14 PM)
            if is_market_close_time():
                print(f"\n🏁 Market close time reached!")
                market_close_cleanup()
                print("🛑 Daily job completed. Will resume tomorrow at 9:45 AM IST")
                break
            
            # Run the job
            job()
            
            # Check if we're still before cutoff time
            if not is_before_cutoff_time():
                print("🛑 Reached 3:14 PM IST cutoff time. Stopping daily job.")
                break
            
            print(f"⏳ Job completed. Waiting for next 15-minute interval...")
            print("💡 Press Ctrl+C to stop the script")
            
            # Wait until next 15-minute interval
            wait_until_next_run()
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping Auto-Trader (Ctrl+C pressed)")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error in main loop: {e}")
            print("📋 Full traceback:")
            traceback.print_exc()
            print("⏳ Waiting 5 minutes before retrying...")
            time.sleep(5 * 60)  # Wait 5 minutes before retrying

if __name__ == "__main__":
    run_daily_job() 