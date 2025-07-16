#!/usr/bin/env python3
"""
Simple setup verification script
"""

import os
import json
import sys
from datetime import datetime
from pytz import timezone
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

tz = timezone("Asia/Kolkata")
load_dotenv()

def verify_setup():
    print("🔍 Trading System Setup Verification")
    print("=" * 50)
    
    # Get parent directory for file paths
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    all_good = True
    
    # Check environment variables
    print("1. Environment Variables:")
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")
    
    if api_key and api_secret:
        print("   ✅ API_KEY and API_SECRET found")
    else:
        print("   ❌ Missing API_KEY or API_SECRET")
        all_good = False
    
    # Check required files
    print("\n2. Required Files:")
    required_files = [os.path.join(parent_dir, "ShortListedStocks.json")]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {os.path.basename(file)} found")
        else:
            print(f"   ❌ {os.path.basename(file)} missing")
            all_good = False
    
    # Check ShortListedStocks.json format
    if os.path.exists(os.path.join(parent_dir, "ShortListedStocks.json")):
        print("\n3. ShortListedStocks.json Format:")
        try:
            file_path = os.path.join(parent_dir, "ShortListedStocks.json")
            with open(file_path, "r") as f:
                data = json.load(f)
            
            categories = ["best_buy", "buy", "best_sell", "sell"]
            for category in categories:
                if category in data:
                    count = len(data[category])
                    print(f"   ✅ {category}: {count} stocks")
                else:
                    print(f"   ❌ Missing category: {category}")
                    all_good = False
        except Exception as e:
            print(f"   ❌ Error reading file: {e}")
            all_good = False
    
    # Check Kite session
    print("\n4. Kite Session:")
    token_file = os.path.join(parent_dir, "kite_token.json")
    if os.path.exists(token_file):
        try:
            with open(token_file, "r") as f:
                token_data = json.load(f)
            
            if "access_token" in token_data and "date" in token_data:
                token_date = datetime.fromisoformat(token_data["date"])
                if token_date.date() == datetime.now().date():
                    print("   ✅ Valid Kite session found")
                else:
                    print("   ⚠️ Kite session is from a different date")
                    print("   💡 Run: python GetEntry.py to create new session")
            else:
                print("   ❌ Invalid token file format")
                all_good = False
        except Exception as e:
            print(f"   ❌ Error reading token file: {e}")
            all_good = False
    else:
        print("   ⚠️ No Kite token file found")
        print("   💡 Run: python GetEntry.py to create session")
    
    # Check trades file
    print("\n5. Trades File:")
    trades_file = os.path.join(parent_dir, "trades.json")
    if os.path.exists(trades_file):
        try:
            with open(trades_file, "r") as f:
                trades = json.load(f)
            print(f"   ✅ trades.json found with {len(trades)} trades")
        except Exception as e:
            print(f"   ❌ Error reading trades.json: {e}")
            all_good = False
    else:
        print("   ✅ trades.json will be created on first trade")
    
    # Check market time
    print("\n6. Market Time:")
    now = datetime.now(tz)
    cutoff_time = now.replace(hour=14, minute=0, second=0, microsecond=0)
    
    if now < cutoff_time:
        print(f"   ✅ Current time ({now.strftime('%H:%M')}) is before 2 PM cutoff")
    else:
        print(f"   ⚠️ Current time ({now.strftime('%H:%M')}) is after 2 PM cutoff")
        print("   💡 No new trades will be placed after 2 PM")
    
    # Summary
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 Setup verification completed successfully!")
        print("\n✅ Your trading system is ready to run!")
        print("\nNext steps:")
        print("1. Run: python GetEntry.py (if no valid session)")
        print("2. Run: python TradeMonitor.py (to monitor trades)")
        print("3. Use: python view_logs.py summary (to view logs)")
    else:
        print("⚠️ Some issues found. Please fix them before running live.")
        print("\nCommon fixes:")
        print("- Create .env file with API_KEY and API_SECRET")
        print("- Create ShortListedStocks.json with proper format")
        print("- Run: python GetEntry.py to create Kite session")
    
    return all_good

if __name__ == "__main__":
    verify_setup() 