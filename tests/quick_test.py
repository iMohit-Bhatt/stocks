#!/usr/bin/env python3
"""
Quick test script for basic trading system verification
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

def quick_test():
    print("🚀 Quick Trading System Test")
    print("=" * 40)
    
    # Get parent directory for file paths
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Test 1: Environment variables
    print("1. Testing environment variables...")
    api_key = os.getenv("API_KEY")
    api_secret = os.getenv("API_SECRET")
    
    if api_key and api_secret:
        print("   ✅ API_KEY and API_SECRET found")
    else:
        print("   ❌ Missing API_KEY or API_SECRET")
        return False
    
    # Test 2: Required files
    print("2. Testing required files...")
    required_files = [os.path.join(parent_dir, "ShortListedStocks.json")]
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"   ✅ {os.path.basename(file)} found")
        else:
            print(f"   ❌ {os.path.basename(file)} missing")
            missing_files.append(file)
    
    if missing_files:
        print(f"   Please create missing files: {[os.path.basename(f) for f in missing_files]}")
        return False
    
    # Test 3: ShortListedStocks.json format
    print("3. Testing ShortListedStocks.json format...")
    try:
        file_path = os.path.join(parent_dir, "ShortListedStocks.json")
        with open(file_path, "r") as f:
            data = json.load(f)
        
        required_categories = ["best_buy", "buy", "best_sell", "sell"]
        for category in required_categories:
            if category in data:
                count = len(data[category])
                print(f"   ✅ {category}: {count} stocks")
            else:
                print(f"   ❌ Missing category: {category}")
                return False
    except Exception as e:
        print(f"   ❌ Error reading ShortListedStocks.json: {e}")
        return False
    
    # Test 4: Kite token file
    print("4. Testing Kite session...")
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
            else:
                print("   ❌ Invalid token file format")
        except Exception as e:
            print(f"   ❌ Error reading token file: {e}")
    else:
        print("   ⚠️ No Kite token file found (run GetEntry.py first)")
    
    # Test 5: Trades file
    print("5. Testing trades.json...")
    trades_file = os.path.join(parent_dir, "trades.json")
    if os.path.exists(trades_file):
        try:
            with open(trades_file, "r") as f:
                trades = json.load(f)
            print(f"   ✅ trades.json found with {len(trades)} trades")
        except Exception as e:
            print(f"   ❌ Error reading trades.json: {e}")
    else:
        print("   ✅ trades.json will be created on first trade")
    
    # Test 6: Market time check
    print("6. Testing market time validation...")
    now = datetime.now(tz)
    cutoff_time = now.replace(hour=14, minute=0, second=0, microsecond=0)
    
    if now < cutoff_time:
        print(f"   ✅ Current time ({now.strftime('%H:%M')}) is before 2 PM cutoff")
    else:
        print(f"   ⚠️ Current time ({now.strftime('%H:%M')}) is after 2 PM cutoff")
    
    print("\n" + "=" * 40)
    print("✅ Quick test completed!")
    print("\nNext steps:")
    print("1. Run: python GetEntry.py (if no valid session)")
    print("2. Run: python tests/test_setup.py (for comprehensive testing)")
    print("3. Run: python TradeMonitor.py (to monitor trades)")
    
    return True

if __name__ == "__main__":
    quick_test() 