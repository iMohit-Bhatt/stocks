#!/usr/bin/env python3
"""
Standalone script for market close cleanup
Can be run manually to exit all positions and cancel all orders
"""

from datetime import datetime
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

def show_positions_summary():
    """
    Show summary of current positions
    """
    print("📊 CURRENT POSITIONS SUMMARY")
    print("=" * 50)
    
    kite = load_kite_session()
    if not kite:
        print("❌ Could not load Kite session")
        return
    
    try:
        positions = kite.positions()
        
        if not positions or not positions.get("net"):
            print("✅ No open positions found")
            return
        
        net_positions = positions["net"]
        total_positions = 0
        
        print("📋 Open Positions:")
        for position in net_positions:
            if position["quantity"] != 0:
                symbol = position["tradingsymbol"]
                quantity = position["quantity"]
                side = "LONG" if quantity > 0 else "SHORT"
                total_positions += 1
                
                print(f"   {symbol}: {abs(quantity)} shares ({side})")
        
        print(f"\n📊 Total open positions: {total_positions}")
        
    except Exception as e:
        print(f"❌ Error getting positions: {e}")

def show_orders_summary():
    """
    Show summary of current orders
    """
    print("📋 CURRENT ORDERS SUMMARY")
    print("=" * 50)
    
    kite = load_kite_session()
    if not kite:
        print("❌ Could not load Kite session")
        return
    
    try:
        orders = kite.orders()
        
        if not orders:
            print("✅ No orders found")
            return
        
        pending_orders = [order for order in orders if order["status"] in ["PENDING", "TRANSIT"]]
        
        if not pending_orders:
            print("✅ No pending orders found")
            return
        
        print("📋 Pending Orders:")
        for order in pending_orders:
            symbol = order["tradingsymbol"]
            order_id = order["order_id"]
            status = order["status"]
            
            print(f"   {symbol}: Order ID {order_id} ({status})")
        
        print(f"\n📊 Total pending orders: {len(pending_orders)}")
        
    except Exception as e:
        print(f"❌ Error getting orders: {e}")

def market_close_cleanup():
    """
    Perform market close cleanup
    """
    print("🏁 MARKET CLOSE CLEANUP")
    print("=" * 50)
    
    ist_now = get_ist_time()
    print(f"⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Show current positions and orders
    show_positions_summary()
    print()
    show_orders_summary()
    print()
    
    # Ask for confirmation
    print("⚠️ This will:")
    print("   - Exit all open positions at market price")
    print("   - Cancel all pending orders")
    print("   - Backup and clear trades.json file")
    
    confirm = input("\n❓ Do you want to proceed? (y/N): ").strip().lower()
    
    if confirm != 'y':
        print("❌ Operation cancelled")
        return
    
    print("\n" + "=" * 50)
    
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

def main():
    """
    Main function
    """
    print("🚀 Market Close Cleanup Tool")
    print("=" * 50)
    print("This tool will:")
    print("✅ Exit all open positions at market price")
    print("✅ Cancel all pending orders (including stop-loss)")
    print("✅ Backup and clear trades.json file")
    print("=" * 50)
    
    market_close_cleanup()

if __name__ == "__main__":
    main() 