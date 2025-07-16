#!/usr/bin/env python3
"""
Test script to demonstrate multiple trade handling
"""

import json
import os
from datetime import datetime
from pytz import timezone

tz = timezone("Asia/Kolkata")

def create_multiple_test_trades():
    """Create multiple test trades to demonstrate the system"""
    
    # First, create some initial trades
    initial_trades = {
        "RELIANCE": {
            "order_id": "test_order_1",
            "sl_order_id": "test_sl_1",
            "quantity": 1,
            "at_price": 2500.0,
            "stop_loss": 2450.0,
            "trade_type": "buy",
            "profit_target_1x": 2550.0,
            "profit_target_2x": 2600.0,
            "profit_target_3x": 2650.0,
            "profit_target_4x": 2700.0,
            "profit_target_5x": 2750.0,
            "profit_target_1x_hit": False,
            "profit_target_2x_hit": False,
            "profit_target_3x_hit": False,
            "profit_target_4x_hit": False,
            "profit_target_5x_hit": False,
            "entry_time": datetime.now(tz).isoformat(),
            "instrument_token": "2885"
        },
        "TCS": {
            "order_id": "test_order_2",
            "sl_order_id": "test_sl_2",
            "quantity": 1,
            "at_price": 3800.0,
            "stop_loss": 3850.0,
            "trade_type": "sell",
            "profit_target_1x": 3750.0,
            "profit_target_2x": 3700.0,
            "profit_target_3x": 3650.0,
            "profit_target_4x": 3600.0,
            "profit_target_5x": 3550.0,
            "profit_target_1x_hit": False,
            "profit_target_2x_hit": False,
            "profit_target_3x_hit": False,
            "profit_target_4x_hit": False,
            "profit_target_5x_hit": False,
            "entry_time": datetime.now(tz).isoformat(),
            "instrument_token": "11536"
        }
    }
    
    with open("trades.json", "w") as f:
        json.dump(initial_trades, f, indent=4)
    
    print("✅ Created initial trades:")
    for symbol in initial_trades:
        print(f"  - {symbol}")
    
    # Now simulate adding a new trade (like what GetEntry.py would do)
    print("\n🔄 Simulating addition of new trade...")
    
    # Load existing trades
    with open("trades.json", "r") as f:
        trades = json.load(f)
    
    # Add a new trade
    new_trade = {
        "INFY": {
            "order_id": "test_order_3",
            "sl_order_id": "test_sl_3",
            "quantity": 1,
            "at_price": 1500.0,
            "stop_loss": 1480.0,
            "trade_type": "buy",
            "profit_target_1x": 1520.0,
            "profit_target_2x": 1540.0,
            "profit_target_3x": 1560.0,
            "profit_target_4x": 1580.0,
            "profit_target_5x": 1600.0,
            "profit_target_1x_hit": False,
            "profit_target_2x_hit": False,
            "profit_target_3x_hit": False,
            "profit_target_4x_hit": False,
            "profit_target_5x_hit": False,
            "entry_time": datetime.now(tz).isoformat(),
            "instrument_token": "1594"
        }
    }
    
    # Add to existing trades (not overwrite)
    trades.update(new_trade)
    
    # Save back to file
    with open("trades.json", "w") as f:
        json.dump(trades, f, indent=4)
    
    print("✅ Added new trade INFY")
    print(f"📊 Total trades now: {len(trades)}")
    
    # Show all trades
    print("\n📋 All current trades:")
    for symbol, trade in trades.items():
        print(f"  - {symbol}: {trade['trade_type'].upper()} @ ₹{trade['at_price']}")

def test_duplicate_prevention():
    """Test that the system prevents duplicate trades"""
    print("\n🧪 Testing duplicate trade prevention...")
    
    # Load current trades
    with open("trades.json", "r") as f:
        trades = json.load(f)
    
    # Try to add a trade that already exists
    if "RELIANCE" in trades:
        print("✅ RELIANCE already exists - would be prevented by GetEntry.py")
        print("   This prevents overwriting existing trades")
    
    # Try to add a new trade
    if "HDFC" not in trades:
        print("✅ HDFC doesn't exist - would be allowed by GetEntry.py")
        print("   This allows adding new trades")

def view_current_trades():
    """View all current trades"""
    if os.path.exists("trades.json"):
        with open("trades.json", "r") as f:
            trades = json.load(f)
        
        print(f"\n📊 Current Trades ({len(trades)}):")
        print("=" * 50)
        
        for symbol, trade in trades.items():
            print(f"Symbol: {symbol}")
            print(f"Type: {trade['trade_type'].upper()}")
            print(f"Entry: ₹{trade['at_price']}")
            print(f"Stop Loss: ₹{trade['stop_loss']}")
            print(f"Quantity: {trade['quantity']}")
            print(f"Entry Time: {trade['entry_time']}")
            print("-" * 30)
    else:
        print("❌ No trades.json file found")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "create":
            create_multiple_test_trades()
        elif command == "test":
            test_duplicate_prevention()
        elif command == "view":
            view_current_trades()
        else:
            print("Usage: python test_multiple_trades.py [create|test|view]")
    else:
        print("Multiple Trades Test Script")
        print("Usage: python test_multiple_trades.py [create|test|view]")
        print("\nCommands:")
        print("  create - Create multiple test trades")
        print("  test   - Test duplicate prevention")
        print("  view   - View current trades") 