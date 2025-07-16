#!/usr/bin/env python3
"""
Demo mode script that simulates the trading system without placing actual trades
Useful for testing and understanding the system behavior
"""

import os
import json
import time
import sys
from datetime import datetime, timedelta
from pytz import timezone
import logging
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

tz = timezone("Asia/Kolkata")
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('demo_logs.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def log_demo_activity(action, stock_symbol, details=None):
    """Log demo activities"""
    timestamp = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[DEMO] [{timestamp}] {action}: {stock_symbol}"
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

def trade_quantity(current_price, stop_loss, trade_type):
    """Calculate trade quantity"""
    max_loss = 100
    if trade_type == "buy":
        loss = current_price - stop_loss
    else:
        loss = stop_loss - current_price
    
    if loss > max_loss:
        logger.warning(f"Can't take trade, loss is more than {max_loss}")
        return 0
    else:
        quantity = int(max_loss / loss)
        logger.info(f"Trade quantity calculated: {quantity}")
        return quantity

def simulate_trade_placement(stock_symbol, side, at_price, stop_loss, quantity):
    """Simulate trade placement without actually placing orders"""
    
    # Check if it's before 2 PM
    if not is_market_time_allowed():
        log_demo_activity("TRADE_REJECTED", stock_symbol, "After 2 PM cutoff time")
        return "Trade rejected - after 2 PM cutoff time"
    
    # Simulate order IDs
    entry_order_id = f"DEMO_ENTRY_{stock_symbol}_{int(time.time())}"
    sl_order_id = f"DEMO_SL_{stock_symbol}_{int(time.time())}"
    
    logger.info(f"🎯 DEMO: Would place {side.upper()} trade for {stock_symbol}")
    logger.info(f"   Entry Price: ₹{at_price}")
    logger.info(f"   Stop Loss: ₹{stop_loss}")
    logger.info(f"   Quantity: {quantity}")
    logger.info(f"   Entry Order ID: {entry_order_id}")
    logger.info(f"   SL Order ID: {sl_order_id}")
    
    # Calculate profit targets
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
    
    # Create demo trade data
    demo_trade = {
        "order_id": entry_order_id,
        "sl_order_id": sl_order_id,
        "quantity": quantity,
        "at_price": at_price,
        "stop_loss": stop_loss,
        "trade_type": side,
        "entry_time": datetime.now(tz).isoformat(),
        "instrument_token": f"DEMO_TOKEN_{stock_symbol}",
        **profit_targets,
        **profit_targets_hit
    }
    
    # Save to demo_trades.json
    demo_trades = {}
    if os.path.exists("demo_trades.json"):
        with open("demo_trades.json", "r") as f:
            demo_trades = json.load(f)
    
    demo_trades[stock_symbol] = demo_trade
    
    with open("demo_trades.json", "w") as f:
        json.dump(demo_trades, f, indent=4)
    
    log_demo_activity("TRADE_PLACED", stock_symbol, 
                      f"Type: {side.upper()}, Entry: {at_price}, SL: {stop_loss}, Qty: {quantity}")
    
    logger.info("📊 Profit Targets:")
    for i in range(1, 6):
        target_key = f"profit_target_{i}x"
        logger.info(f"   {i}x Target: ₹{profit_targets[target_key]}")
    
    return entry_order_id

def simulate_market_analysis():
    """Simulate the market analysis process"""
    logger.info("🔍 DEMO: Starting market analysis...")
    
    # Get parent directory for file paths
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Load shortlisted stocks
    try:
        file_path = os.path.join(parent_dir, "ShortListedStocks.json")
        with open(file_path, "r") as f:
            shortlisted = json.load(f)
        
        all_symbols = []
        for category in ["best_buy", "buy", "best_sell", "sell"]:
            all_symbols.extend(shortlisted.get(category, []))
        
        logger.info(f"📋 Found {len(all_symbols)} stocks to analyze")
        
        # Simulate analysis for a few stocks
        demo_stocks = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"]
        
        for symbol in demo_stocks:
            if symbol in all_symbols:
                logger.info(f"\n📊 Analyzing {symbol}...")
                
                # Simulate price data
                current_price = 1000 + (hash(symbol) % 500)  # Demo price
                open_price = current_price - 10
                
                # Simulate Bollinger Bands
                upper_band = current_price + 50
                lower_band = current_price - 50
                
                logger.info(f"   Current Price: ₹{current_price}")
                logger.info(f"   Open Price: ₹{open_price}")
                logger.info(f"   Upper Band: ₹{upper_band}")
                logger.info(f"   Lower Band: ₹{lower_band}")
                
                # Check if price is within Bollinger Bands
                if lower_band < current_price < upper_band:
                    logger.info(f"   ✅ Price within Bollinger Bands - Signal detected!")
                    
                    # Determine trade type based on category
                    trade_type = "buy"
                    if symbol in shortlisted.get("best_sell", []) or symbol in shortlisted.get("sell", []):
                        trade_type = "sell"
                    
                    # Calculate entry and stop loss
                    if trade_type == "buy":
                        entry_price = current_price + 1
                        stop_loss = open_price - 1
                    else:
                        entry_price = current_price - 1
                        stop_loss = open_price + 1
                    
                    # Calculate quantity
                    quantity = trade_quantity(entry_price, stop_loss, trade_type)
                    
                    if quantity > 0:
                        logger.info(f"   🎯 Would place {trade_type.upper()} trade")
                        simulate_trade_placement(symbol, trade_type, entry_price, stop_loss, quantity)
                    else:
                        logger.info(f"   ⚠️ Invalid quantity calculated, skipping trade")
                else:
                    logger.info(f"   ❌ Price outside Bollinger Bands - No signal")
            else:
                logger.info(f"📊 {symbol} not in shortlist, skipping...")
        
    except Exception as e:
        logger.error(f"Error in market analysis: {e}")

def simulate_trade_monitoring():
    """Simulate trade monitoring with price movements"""
    logger.info("📈 DEMO: Starting trade monitoring...")
    
    if not os.path.exists("demo_trades.json"):
        logger.info("No demo trades to monitor")
        return
    
    with open("demo_trades.json", "r") as f:
        demo_trades = json.load(f)
    
    if not demo_trades:
        logger.info("No demo trades to monitor")
        return
    
    logger.info(f"Monitoring {len(demo_trades)} demo trades...")
    
    for symbol, trade in demo_trades.items():
        logger.info(f"\n📊 Monitoring {symbol}:")
        logger.info(f"   Entry: ₹{trade['at_price']}")
        logger.info(f"   Stop Loss: ₹{trade['stop_loss']}")
        logger.info(f"   Type: {trade['trade_type'].upper()}")
        
        # Simulate price movements
        current_price = trade['at_price']
        if trade['trade_type'].lower() == "buy":
            # Simulate upward movement
            price_movement = 20
            current_price += price_movement
        else:
            # Simulate downward movement
            price_movement = -20
            current_price += price_movement
        
        logger.info(f"   Current Price: ₹{current_price}")
        
        # Check profit targets
        if trade['trade_type'].lower() == "buy":
            for i in range(2, 6):  # Start from 2x (skip 1x)
                target_key = f"profit_target_{i}x"
                hit_key = f"profit_target_{i}x_hit"
                
                if current_price >= trade[target_key] and not trade[hit_key]:
                    logger.info(f"   🎯 {i}x profit target hit!")
                    logger.info(f"   Would modify stop loss to breakeven/previous target")
                    break
        else:
            for i in range(2, 6):  # Start from 2x (skip 1x)
                target_key = f"profit_target_{i}x"
                hit_key = f"profit_target_{i}x_hit"
                
                if current_price <= trade[target_key] and not trade[hit_key]:
                    logger.info(f"   🎯 {i}x profit target hit!")
                    logger.info(f"   Would modify stop loss to breakeven/previous target")
                    break

def main():
    """Main demo function"""
    print("🎭 TRADING SYSTEM DEMO MODE")
    print("=" * 50)
    print("This demo simulates the trading system without placing actual trades")
    print("=" * 50)
    
    # Step 1: Market Analysis
    print("\n1️⃣ STEP 1: Market Analysis")
    simulate_market_analysis()
    
    # Step 2: Trade Monitoring
    print("\n2️⃣ STEP 2: Trade Monitoring")
    simulate_trade_monitoring()
    
    print("\n" + "=" * 50)
    print("🎭 Demo completed!")
    print("Check demo_logs.log for detailed demo activities")
    print("Check demo_trades.json for simulated trade data")
    print("\nTo run the actual system:")
    print("1. python GetEntry.py")
    print("2. python TradeMonitor.py")

if __name__ == "__main__":
    main() 