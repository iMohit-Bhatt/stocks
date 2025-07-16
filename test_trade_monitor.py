#!/usr/bin/env python3
"""
Test script for trade monitoring functionality
"""

import json
import os
from datetime import datetime
from pytz import timezone

tz = timezone("Asia/Kolkata")

def create_test_trades():
    """Create test trades for testing the monitor"""
    test_trades = {
        "RELIANCE": {
            "order_id": "test_order_1",
            "sl_order_id": "test_sl_1",
            "quantity": 1,
            "at_price": 2500.0,
            "stop_loss": 2450.0,
            "trade_type": "buy",
            "profit_target_1x": 2550.0,  # 1x profit
            "profit_target_2x": 2600.0,  # 2x profit
            "profit_target_3x": 2650.0,  # 3x profit
            "profit_target_4x": 2700.0,  # 4x profit
            "profit_target_5x": 2750.0,  # 5x profit
            "profit_target_1x_hit": False,
            "profit_target_2x_hit": False,
            "profit_target_3x_hit": False,
            "profit_target_4x_hit": False,
            "profit_target_5x_hit": False,
            "entry_time": datetime.now(tz).isoformat(),
            "instrument_token": "2885"  # RELIANCE token
        },
        "TCS": {
            "order_id": "test_order_2",
            "sl_order_id": "test_sl_2",
            "quantity": 1,
            "at_price": 3800.0,
            "stop_loss": 3850.0,
            "trade_type": "sell",
            "profit_target_1x": 3750.0,  # 1x profit
            "profit_target_2x": 3700.0,  # 2x profit
            "profit_target_3x": 3650.0,  # 3x profit
            "profit_target_4x": 3600.0,  # 4x profit
            "profit_target_5x": 3550.0,  # 5x profit
            "profit_target_1x_hit": False,
            "profit_target_2x_hit": False,
            "profit_target_3x_hit": False,
            "profit_target_4x_hit": False,
            "profit_target_5x_hit": False,
            "entry_time": datetime.now(tz).isoformat(),
            "instrument_token": "11536"  # TCS token
        }
    }
    
    with open("trades.json", "w") as f:
        json.dump(test_trades, f, indent=4)
    
    print("✅ Test trades created in trades.json")
    print("Trades created:")
    for symbol, trade in test_trades.items():
        print(f"  {symbol}: {trade['trade_type'].upper()} @ ₹{trade['at_price']}")
        print(f"    Stop Loss: ₹{trade['stop_loss']}")
        print(f"    1x Target: ₹{trade['profit_target_1x']}")
        print(f"    2x Target: ₹{trade['profit_target_2x']}")
        print(f"    3x Target: ₹{trade['profit_target_3x']}")
        print(f"    4x Target: ₹{trade['profit_target_4x']}")
        print(f"    5x Target: ₹{trade['profit_target_5x']}")
        print()

def view_trades():
    """View current trades"""
    if os.path.exists("trades.json"):
        with open("trades.json", "r") as f:
            trades = json.load(f)
        
        print(f"📊 Current Trades ({len(trades)}):")
        print("=" * 50)
        
        for symbol, trade in trades.items():
            print(f"Symbol: {symbol}")
            print(f"Type: {trade['trade_type'].upper()}")
            print(f"Entry: ₹{trade['at_price']}")
            print(f"Stop Loss: ₹{trade['stop_loss']}")
            print(f"1x Target: ₹{trade['profit_target_1x']} (Hit: {trade['profit_target_1x_hit']})")
            print(f"2x Target: ₹{trade['profit_target_2x']} (Hit: {trade['profit_target_2x_hit']})")
            print(f"3x Target: ₹{trade['profit_target_3x']} (Hit: {trade['profit_target_3x_hit']})")
            print(f"4x Target: ₹{trade['profit_target_4x']} (Hit: {trade['profit_target_4x_hit']})")
            print(f"5x Target: ₹{trade['profit_target_5x']} (Hit: {trade['profit_target_5x_hit']})")
            print(f"Quantity: {trade['quantity']}")
            print(f"Entry Time: {trade['entry_time']}")
            print("-" * 30)
    else:
        print("❌ No trades.json file found")

def clear_trades():
    """Clear all trades"""
    if os.path.exists("trades.json"):
        os.remove("trades.json")
        print("✅ trades.json cleared")
    else:
        print("❌ No trades.json file found")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "create":
            create_test_trades()
        elif command == "view":
            view_trades()
        elif command == "clear":
            clear_trades()
        else:
            print("Usage: python test_trade_monitor.py [create|view|clear]")
    else:
        print("Trade Monitor Test Script")
        print("Usage: python test_trade_monitor.py [create|view|clear]")
        print("\nCommands:")
        print("  create - Create test trades")
        print("  view   - View current trades")
        print("  clear  - Clear all trades") 