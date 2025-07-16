#!/usr/bin/env python3
"""
Script to view and filter trading logs
"""

import os
import re
from datetime import datetime, timedelta
from pytz import timezone

tz = timezone("Asia/Kolkata")

def view_logs(filter_type=None, stock_symbol=None, hours=None):
    """View trading logs with optional filters"""
    
    if not os.path.exists("trading_logs.log"):
        print("❌ No trading logs found. Run the trading scripts first.")
        return
    
    with open("trading_logs.log", "r") as f:
        logs = f.readlines()
    
    # Apply time filter
    if hours:
        cutoff_time = datetime.now(tz) - timedelta(hours=hours)
        filtered_logs = []
        for log in logs:
            try:
                # Extract timestamp from log line
                timestamp_str = log.split(" - ")[0]
                log_time = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
                log_time = tz.localize(log_time)
                
                if log_time >= cutoff_time:
                    filtered_logs.append(log)
            except:
                continue
        logs = filtered_logs
    
    # Apply stock symbol filter
    if stock_symbol:
        logs = [log for log in logs if stock_symbol.upper() in log.upper()]
    
    # Apply action filter
    if filter_type:
        logs = [log for log in logs if filter_type.upper() in log.upper()]
    
    if not logs:
        print("No logs found matching the criteria.")
        return
    
    print(f"📊 Trading Logs ({len(logs)} entries):")
    print("=" * 80)
    
    for log in logs:
        print(log.strip())

def get_log_summary():
    """Get a summary of trading activities"""
    
    if not os.path.exists("trading_logs.log"):
        print("❌ No trading logs found.")
        return
    
    with open("trading_logs.log", "r") as f:
        logs = f.readlines()
    
    # Count different activities
    activities = {}
    stocks_traded = set()
    
    for log in logs:
        # Extract action from log
        if " - " in log:
            parts = log.split(" - ")
            if len(parts) >= 2:
                action_part = parts[1]
                action = action_part.split(":")[0] if ":" in action_part else "UNKNOWN"
                activities[action] = activities.get(action, 0) + 1
                
                # Extract stock symbol
                if ":" in action_part:
                    stock_part = action_part.split(":")[1].strip()
                    stock = stock_part.split(" - ")[0].strip()
                    if stock and len(stock) <= 10:  # Reasonable stock symbol length
                        stocks_traded.add(stock)
    
    print("📈 Trading Summary:")
    print("=" * 50)
    print(f"Total log entries: {len(logs)}")
    print(f"Unique stocks traded: {len(stocks_traded)}")
    print(f"Stocks: {', '.join(sorted(stocks_traded))}")
    print("\nActivity Breakdown:")
    for action, count in sorted(activities.items()):
        print(f"  {action}: {count}")

def view_recent_trades(hours=24):
    """View recent trading activities"""
    print(f"🕒 Recent Trading Activities (Last {hours} hours):")
    print("=" * 60)
    view_logs(hours=hours)

def view_stock_activity(stock_symbol):
    """View all activities for a specific stock"""
    print(f"📊 Activities for {stock_symbol.upper()}:")
    print("=" * 50)
    view_logs(stock_symbol=stock_symbol)

def view_trade_placements():
    """View all trade placements"""
    print("📋 Trade Placements:")
    print("=" * 40)
    view_logs(filter_type="TRADE_PLACED")

def view_profit_targets():
    """View all profit target hits"""
    print("🎯 Profit Target Hits:")
    print("=" * 40)
    view_logs(filter_type="PROFIT_TARGET_HIT")

def view_stop_loss_executions():
    """View all stop-loss executions"""
    print("🛑 Stop-Loss Executions:")
    print("=" * 40)
    view_logs(filter_type="STOPLOSS_EXECUTED")

def view_rejected_trades():
    """View all rejected trades"""
    print("❌ Rejected Trades:")
    print("=" * 40)
    view_logs(filter_type="TRADE_REJECTED")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "summary":
            get_log_summary()
        elif command == "recent":
            hours = int(sys.argv[2]) if len(sys.argv) > 2 else 24
            view_recent_trades(hours)
        elif command == "stock":
            if len(sys.argv) > 2:
                view_stock_activity(sys.argv[2])
            else:
                print("Usage: python view_logs.py stock <STOCK_SYMBOL>")
        elif command == "trades":
            view_trade_placements()
        elif command == "targets":
            view_profit_targets()
        elif command == "stoploss":
            view_stop_loss_executions()
        elif command == "rejected":
            view_rejected_trades()
        elif command == "all":
            view_logs()
        else:
            print("Usage: python view_logs.py [summary|recent|stock|trades|targets|stoploss|rejected|all]")
    else:
        print("Trading Logs Viewer")
        print("Usage: python view_logs.py [command]")
        print("\nCommands:")
        print("  summary   - Show trading summary")
        print("  recent    - Show recent activities (last 24h)")
        print("  stock     - Show activities for specific stock")
        print("  trades    - Show all trade placements")
        print("  targets   - Show profit target hits")
        print("  stoploss  - Show stop-loss executions")
        print("  rejected  - Show rejected trades")
        print("  all       - Show all logs")
        print("\nExamples:")
        print("  python view_logs.py summary")
        print("  python view_logs.py recent 48")
        print("  python view_logs.py stock RELIANCE") 