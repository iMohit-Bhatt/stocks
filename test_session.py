#!/usr/bin/env python3
"""
Test script to verify Kite session refresh functionality
"""

from GetEntry import refresh_kite_session, kite
import time

def test_session_refresh():
    print("🧪 Testing Kite session refresh functionality...")
    
    # Test 1: Check if session is valid
    print("\n1️⃣ Testing current session validity...")
    refresh_kite_session()
    
    # Test 2: Make a simple API call
    print("\n2️⃣ Testing API call...")
    try:
        instruments = kite.instruments("NSE")
        print(f"✅ Successfully fetched {len(instruments)} instruments")
    except Exception as e:
        print(f"❌ API call failed: {e}")
    
    # Test 3: Test historical data call
    print("\n3️⃣ Testing historical data call...")
    try:
        # Get a sample instrument token
        instruments = kite.instruments("NSE")
        if instruments:
            sample_token = instruments[0]["instrument_token"]
            sample_symbol = instruments[0]["tradingsymbol"]
            print(f"Using sample instrument: {sample_symbol} (token: {sample_token})")
            
            # Get historical data
            from datetime import datetime, timedelta
            from pytz import timezone
            tz = timezone("Asia/Kolkata")
            now = datetime.now(tz)
            from_date = now - timedelta(days=1)
            
            data = kite.historical_data(
                sample_token,
                from_date=from_date,
                to_date=now,
                interval="15minute"
            )
            print(f"✅ Successfully fetched {len(data)} historical data points")
        else:
            print("❌ No instruments found")
    except Exception as e:
        print(f"❌ Historical data call failed: {e}")

if __name__ == "__main__":
    test_session_refresh() 