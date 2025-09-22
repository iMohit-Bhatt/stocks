from kiteconnect import KiteConnect, KiteTicker
from datetime import datetime, timedelta
from dotenv import load_dotenv
import pandas as pd
import json, os, time, threading
from pytz import timezone
import logging
import csv

# Import Telegram notifications
from telegram_notifications import (
    send_stop_loss_notification,
    send_profit_target_notification,
    send_error_notification,
    send_system_status,
    send_csv_file
)

tz = timezone("Asia/Kolkata")
load_dotenv()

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

def log_trade_activity(action, stock_symbol, details=None):
    """Log all trade activities"""
    timestamp = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {action}: {stock_symbol}"
    if details:
        log_message += f" - {details}"
    logger.info(log_message)

class TradeMonitor:
    def __init__(self):
        self.kite = self.get_kite_session()
        self.trades = {}
        self.kws = None
        self.is_connected = False
        self.load_trades()
        
    def get_kite_session(self):
        """Get or create Kite session"""
        kite = KiteConnect(api_key=os.getenv("API_KEY"))
        
        # Configure longer timeout for better reliability
        kite.reqsession.timeout = 30  # 30 seconds timeout
        
        token_file = "kite_token.json"
        if os.path.exists(token_file):
            try:
                with open(token_file, "r") as f:
                    token_data = json.load(f)
                    if isinstance(token_data, dict) and "access_token" in token_data:
                        if "date" in token_data:
                            token_date = datetime.fromisoformat(token_data["date"])
                            if token_date.date() == datetime.now().date():
                                kite.set_access_token(token_data["access_token"])
                                logger.info("Using existing Kite session")
                                return kite
            except Exception as e:
                logger.error(f"Error reading token file: {e}")
        
        logger.error("No valid session found. Please run GetEntry.py first to create a session.")
        return None
    
    def load_trades(self):
        """Load trades from trades.json"""
        try:
            if os.path.exists("trades.json"):
                with open("trades.json", "r") as f:
                    new_trades = json.load(f)
                
                # Check if there are new trades
                if len(new_trades) > len(self.trades):
                    logger.info(f"Found {len(new_trades)} trades (was {len(self.trades)})")
                    # Get new trades
                    new_symbols = set(new_trades.keys()) - set(self.trades.keys())
                    if new_symbols:
                        logger.info(f"New trades detected: {new_symbols}")
                        log_trade_activity("NEW_TRADES_DETECTED", ", ".join(new_symbols))
                        # Subscribe to new instruments
                        if self.kws and self.is_connected:
                            new_tokens = [int(new_trades[symbol]["instrument_token"]) for symbol in new_symbols]
                            self.kws.subscribe(new_tokens)
                            self.kws.set_mode(self.kws.MODE_QUOTE, new_tokens)
                            logger.info(f"Subscribed to new instruments: {new_tokens}")
                
                self.trades = new_trades
                logger.info(f"Loaded {len(self.trades)} trades from trades.json")
            else:
                logger.warning("trades.json not found")
                self.trades = {}
        except Exception as e:
            logger.error(f"Error loading trades: {e}")
            self.trades = {}
    
    def reload_trades(self):
        """Reload trades from file to check for new trades"""
        try:
            if os.path.exists("trades.json"):
                with open("trades.json", "r") as f:
                    new_trades = json.load(f)
                
                # Check if there are new trades
                if len(new_trades) > len(self.trades):
                    logger.info(f"New trades detected! Reloading...")
                    old_trades = self.trades.copy()
                    self.trades = new_trades
                    
                    # Find new trades
                    new_symbols = set(new_trades.keys()) - set(old_trades.keys())
                    if new_symbols and self.kws and self.is_connected:
                        new_tokens = [int(new_trades[symbol]["instrument_token"]) for symbol in new_symbols]
                        self.kws.subscribe(new_tokens)
                        self.kws.set_mode(self.kws.MODE_QUOTE, new_tokens)
                        logger.info(f"✅ Subscribed to new instruments: {new_symbols}")
                        log_trade_activity("SUBSCRIBED_TO_NEW_TRADES", ", ".join(new_symbols))
                        
        except Exception as e:
            logger.error(f"Error reloading trades: {e}")
    
    def save_trades(self):
        """Save trades to trades.json"""
        try:
            with open("trades.json", "w") as f:
                json.dump(self.trades, f, indent=4)
            logger.info("Trades saved to trades.json")
        except Exception as e:
            logger.error(f"Error saving trades: {e}")
    
    def get_live_price(self, instrument_token):
        """Get live price for an instrument"""
        try:
            quote = self.kite.quote(f"NSE:{instrument_token}")
            return quote[f"NSE:{instrument_token}"]["last_price"]
        except Exception as e:
            logger.error(f"Error getting live price: {e}")
            return None
    
    def modify_stop_loss(self, stock_symbol, new_stop_loss):
        """Modify stop loss order for a trade"""
        try:
            trade = self.trades[stock_symbol]
            old_stop_loss = trade["stop_loss"]
            
            # Cancel existing stop loss order
            self.kite.cancel_order(
                variety=self.kite.VARIETY_REGULAR,
                order_id=trade["sl_order_id"]
            )
            logger.info(f"Cancelled existing SL order for {stock_symbol}")
            log_trade_activity("STOPLOSS_CANCELLED", stock_symbol, f"Old SL: {old_stop_loss}")
            
            # Place new stop loss order
            sl_transaction_type = (self.kite.TRANSACTION_TYPE_SELL 
                                 if trade["trade_type"].lower() == "buy" 
                                 else self.kite.TRANSACTION_TYPE_BUY)
            
            new_sl_order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NSE,
                tradingsymbol=stock_symbol,
                transaction_type=sl_transaction_type,
                quantity=trade["quantity"],
                product=self.kite.PRODUCT_MIS,
                order_type=self.kite.ORDER_TYPE_SL,
                price=new_stop_loss,
                trigger_price=new_stop_loss,
                validity=self.kite.VALIDITY_DAY
            )
            
            # Update trade data
            self.trades[stock_symbol]["sl_order_id"] = new_sl_order_id
            self.trades[stock_symbol]["stop_loss"] = new_stop_loss
            self.save_trades()
            
            logger.info(f"✅ Modified SL for {stock_symbol}: {new_stop_loss}")
            log_trade_activity("STOPLOSS_MODIFIED", stock_symbol, f"Old: {old_stop_loss} → New: {new_stop_loss}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error modifying SL for {stock_symbol}: {e}")
            log_trade_activity("STOPLOSS_MODIFY_ERROR", stock_symbol, f"Error: {str(e)}")
            return False
    
    def check_order_status(self, stock_symbol):
        """Check if stop-loss order has been executed and remove trade if so"""
        try:
            trade = self.trades[stock_symbol]
            
            # Check stop-loss order status only
            sl_order_status = self.kite.order_history(trade["sl_order_id"])
            
            # Check if stop-loss was executed
            if sl_order_status:
                latest_sl_status = sl_order_status[-1]
                sl_status = latest_sl_status.get("status")
                
                if sl_status == "COMPLETE":
                    execution_price = latest_sl_status.get('average_price')
                    logger.info(f"🛑 Stop-loss executed for {stock_symbol} at {execution_price}")
                    log_trade_activity("STOPLOSS_EXECUTED", stock_symbol, f"Price: {execution_price}")
                    
                    # Calculate loss amount
                    entry_price = trade["at_price"]
                    quantity = trade["quantity"]
                    if trade["trade_type"].lower() == "buy":
                        loss_amount = (entry_price - execution_price) * quantity
                    else:
                        loss_amount = (execution_price - entry_price) * quantity
                    
                    # Send Telegram notification for stop-loss
                    try:
                        send_stop_loss_notification(
                            stock_symbol, 
                            quantity, 
                            execution_price, 
                            loss_amount, 
                            trade["sl_order_id"]
                        )
                    except Exception as e:
                        logger.error(f"Failed to send Telegram stop-loss notification: {e}")
                    
                    self.remove_trade(stock_symbol)
                    return True
                elif sl_status == "CANCELLED":
                    logger.info(f"❌ Stop-loss order cancelled for {stock_symbol}")
                    log_trade_activity("STOPLOSS_CANCELLED", stock_symbol, "Order cancelled")
                    # Don't remove trade if SL was cancelled (might be modified)
                    return False
            
            # Stop-loss order still pending
            return False
                    
        except Exception as e:
            logger.error(f"Error checking order status for {stock_symbol}: {e}")
            return False
    
    def remove_trade(self, stock_symbol):
        """Remove a trade from monitoring"""
        try:
            if stock_symbol in self.trades:
                trade = self.trades[stock_symbol]
                
                # Remove from trades dictionary
                del self.trades[stock_symbol]
                
                # Save updated trades to file
                self.save_trades()
                
                # Unsubscribe from instrument if websocket is connected
                if self.kws and self.is_connected:
                    try:
                        if trade.get("instrument_token"):
                            self.kws.unsubscribe([int(trade["instrument_token"])])
                            logger.info(f"Unsubscribed from {stock_symbol}")
                            log_trade_activity("UNSUBSCRIBED", stock_symbol, "Trade completed")
                    except Exception as e:
                        logger.error(f"Error unsubscribing from {stock_symbol}: {e}")
                
                logger.info(f"✅ Removed {stock_symbol} from monitoring")
                log_trade_activity("TRADE_REMOVED", stock_symbol, "Stop-loss executed")
                return True
            else:
                logger.warning(f"Trade {stock_symbol} not found in monitoring list")
                return False
                
        except Exception as e:
            logger.error(f"Error removing trade {stock_symbol}: {e}")
            return False
    
    def check_all_trades_status(self):
        """Check status of all trades and remove completed ones"""
        try:
            trades_to_remove = []
            
            for stock_symbol in list(self.trades.keys()):
                if self.check_order_status(stock_symbol):
                    trades_to_remove.append(stock_symbol)
            
            # Remove completed trades
            for stock_symbol in trades_to_remove:
                self.remove_trade(stock_symbol)
                
            if trades_to_remove:
                logger.info(f"Removed {len(trades_to_remove)} completed trades: {trades_to_remove}")
                log_trade_activity("BATCH_TRADE_REMOVAL", ", ".join(trades_to_remove), f"Count: {len(trades_to_remove)}")
                
        except Exception as e:
            logger.error(f"Error checking trades status: {e}")
    
    def export_trades_to_csv(self):
        """Export all trade data to CSV file"""
        try:
            timestamp = datetime.now(tz).strftime("%Y%m%d_%H%M%S")
            csv_filename = f"trades_summary_{timestamp}.csv"
            
            # Prepare data for CSV
            csv_data = []
            
            for symbol, trade in self.trades.items():
                # Get current price if possible
                current_price = None
                try:
                    if self.kite and trade.get("instrument_token"):
                        current_price = self.get_live_price(trade["instrument_token"])
                except:
                    pass
                
                # Calculate unrealized P&L
                unrealized_pnl = 0
                if current_price and trade.get("at_price") and trade.get("quantity"):
                    entry_price = trade["at_price"]
                    quantity = trade["quantity"]
                    if trade["trade_type"].lower() == "buy":
                        unrealized_pnl = (current_price - entry_price) * quantity
                    else:
                        unrealized_pnl = (entry_price - current_price) * quantity
                
                # Check which profit targets were hit
                targets_hit = []
                for i in range(1, 6):
                    if trade.get(f"profit_target_{i}x_hit", False):
                        targets_hit.append(f"{i}x")
                
                row = {
                    "Symbol": symbol,
                    "Trade_Type": trade.get("trade_type", "").upper(),
                    "Entry_Price": trade.get("at_price", 0),
                    "Current_Price": current_price if current_price else "N/A",
                    "Stop_Loss": trade.get("stop_loss", 0),
                    "Quantity": trade.get("quantity", 0),
                    "Entry_Time": trade.get("entry_time", ""),
                    "Order_ID": trade.get("order_id", ""),
                    "SL_Order_ID": trade.get("sl_order_id", ""),
                    "Unrealized_PnL": round(unrealized_pnl, 2) if unrealized_pnl else 0,
                    "Targets_Hit": ", ".join(targets_hit) if targets_hit else "None",
                    "Target_1x": trade.get("profit_target_1x", 0),
                    "Target_2x": trade.get("profit_target_2x", 0),
                    "Target_3x": trade.get("profit_target_3x", 0),
                    "Target_4x": trade.get("profit_target_4x", 0),
                    "Target_5x": trade.get("profit_target_5x", 0),
                    "Instrument_Token": trade.get("instrument_token", "")
                }
                csv_data.append(row)
            
            # Write to CSV file
            if csv_data:
                fieldnames = csv_data[0].keys()
                with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(csv_data)
                
                logger.info(f"✅ Trades exported to CSV: {csv_filename}")
                log_trade_activity("CSV_EXPORT", "ALL_TRADES", f"File: {csv_filename}, Trades: {len(csv_data)}")
                return csv_filename
            else:
                logger.warning("No trades to export")
                return None
                
        except Exception as e:
            logger.error(f"Error exporting trades to CSV: {e}")
            return None

    def check_profit_targets(self, stock_symbol, current_price):
        """Check if profit targets are hit and modify stop loss accordingly"""
        trade = self.trades[stock_symbol]
        
        if trade["trade_type"].lower() == "buy":
            # For buy trades, check if price hits profit targets (starting from 2x)
            for i in range(5, 1, -1):  # Check from 5x down to 2x (skip 1x)
                target_key = f"profit_target_{i}x"
                hit_key = f"profit_target_{i}x_hit"
                
                if current_price >= trade[target_key] and not trade[hit_key]:
                    # Calculate new stop loss based on target hit
                    if i == 5:  # 5x target - move SL to 4x target level
                        new_sl = trade["profit_target_4x"]
                    elif i == 4:  # 4x target - move SL to 3x target level
                        new_sl = trade["profit_target_3x"]
                    elif i == 3:  # 3x target - move SL to 2x target level
                        new_sl = trade["profit_target_2x"]
                    elif i == 2:  # 2x target - move SL to entry price (breakeven)
                        new_sl = trade["at_price"]
                    
                    if self.modify_stop_loss(stock_symbol, new_sl):
                        self.trades[stock_symbol][hit_key] = True
                        logger.info(f"🎯 {i}x profit target hit for {stock_symbol}, SL moved to {new_sl}")
                        log_trade_activity("PROFIT_TARGET_HIT", stock_symbol, f"{i}x target hit, SL moved to {new_sl}")
                        
                        # Send Telegram notification for profit target
                        try:
                            send_profit_target_notification(
                                stock_symbol,
                                f"{i}x",
                                trade[target_key],
                                new_sl,
                                trade["sl_order_id"]
                            )
                        except Exception as e:
                            logger.error(f"Failed to send Telegram profit target notification: {e}")
                    break
                    
        else:  # sell trades
            # For sell trades, check if price hits profit targets (price goes down, starting from 2x)
            for i in range(5, 1, -1):  # Check from 5x down to 2x (skip 1x)
                target_key = f"profit_target_{i}x"
                hit_key = f"profit_target_{i}x_hit"
                
                if current_price <= trade[target_key] and not trade[hit_key]:
                    # Calculate new stop loss based on target hit
                    if i == 5:  # 5x target - move SL to 4x target level
                        new_sl = trade["profit_target_4x"]
                    elif i == 4:  # 4x target - move SL to 3x target level
                        new_sl = trade["profit_target_3x"]
                    elif i == 3:  # 3x target - move SL to 2x target level
                        new_sl = trade["profit_target_2x"]
                    elif i == 2:  # 2x target - move SL to entry price (breakeven)
                        new_sl = trade["at_price"]
                    
                    if self.modify_stop_loss(stock_symbol, new_sl):
                        self.trades[stock_symbol][hit_key] = True
                        logger.info(f"🎯 {i}x profit target hit for {stock_symbol}, SL moved to {new_sl}")
                        log_trade_activity("PROFIT_TARGET_HIT", stock_symbol, f"{i}x target hit, SL moved to {new_sl}")
                        
                        # Send Telegram notification for profit target
                        try:
                            send_profit_target_notification(
                                stock_symbol,
                                f"{i}x",
                                trade[target_key],
                                new_sl,
                                trade["sl_order_id"]
                            )
                        except Exception as e:
                            logger.error(f"Failed to send Telegram profit target notification: {e}")
                    break
    
    def on_ticks(self, ws, ticks):
        """Handle incoming ticks"""
        try:
            for tick in ticks:
                instrument_token = tick.get("instrument_token")
                current_price = tick.get("last_price")
                
                if instrument_token and current_price:
                    # Check if this instrument is in our trades
                    for stock_symbol, trade in self.trades.items():
                        if str(trade["instrument_token"]) == str(instrument_token):
                            logger.info(f"📊 {stock_symbol}: ₹{current_price}")
                            self.check_profit_targets(stock_symbol, current_price)
                            break
                            
        except Exception as e:
            logger.error(f"Error processing ticks: {e}")
    
    def on_connect(self, ws, response):
        """Handle websocket connect"""
        logger.info("WebSocket connection opened")
        self.is_connected = True
        
        # Subscribe to instruments
        if self.trades:
            instrument_tokens = [int(trade["instrument_token"]) for trade in self.trades.values()]
            ws.subscribe(instrument_tokens)
            ws.set_mode(ws.MODE_QUOTE, instrument_tokens)
            logger.info(f"Subscribed to {len(instrument_tokens)} instruments")
        else:
            logger.info("WebSocket connected but no trades to monitor yet")
    
    def on_close(self, ws, code, reason):
        """Handle websocket close"""
        logger.info(f"WebSocket connection closed: {code} - {reason}")
        self.is_connected = False
    
    def on_error(self, ws, code, reason):
        """Handle websocket errors"""
        logger.error(f"WebSocket error: {code} - {reason}")
        self.is_connected = False
    
    def start_monitoring(self):
        """Start monitoring trades with websocket"""
        if not self.kite:
            logger.error("No valid Kite session")
            return
        
        if not self.trades:
            logger.info("No trades to monitor yet. Waiting for new trades...")
            logger.info("💡 Run GetEntry.py to place trades, or add trades manually to trades.json")
            logger.info("🔄 Monitor will check for new trades every 30 seconds")
        else:
            logger.info(f"Starting monitoring for {len(self.trades)} trades")
        
        try:
            # Get access token from kite session
            access_token = self.kite.access_token
            
            # Initialize KiteTicker
            self.kws = KiteTicker(os.getenv("API_KEY"), access_token)
            
            # Assign callbacks
            self.kws.on_ticks = self.on_ticks
            self.kws.on_connect = self.on_connect
            self.kws.on_close = self.on_close
            self.kws.on_error = self.on_error
            
            logger.info("Starting trade monitoring...")
            
            # Connect to websocket only if we have trades
            if self.trades:
                self.kws.connect(threaded=True)
                logger.info("WebSocket connected for live price monitoring")
            else:
                logger.info("No trades yet - WebSocket will connect when trades are available")
            
            # Keep the main thread alive
            try:
                last_reload = time.time()
                last_status_check = time.time()
                last_websocket_attempt = time.time()
                last_status_message = time.time()
                
                while True:
                    time.sleep(1)
                    
                    # Show status message every 5 minutes
                    if time.time() - last_status_message > 300:  # 5 minutes
                        if self.trades:
                            logger.info(f"📊 Monitor running - {len(self.trades)} trades active, WebSocket: {'Connected' if self.is_connected else 'Disconnected'}")
                        else:
                            logger.info("🔄 Monitor running - Waiting for trades...")
                        last_status_message = time.time()
                    
                    # Reload trades every 30 seconds to check for new trades
                    if time.time() - last_reload > 30:
                        old_trade_count = len(self.trades)
                        self.reload_trades()
                        new_trade_count = len(self.trades)
                        
                        # If new trades were added, connect to websocket
                        if new_trade_count > old_trade_count and not self.is_connected:
                            logger.info(f"New trades detected! Connecting to WebSocket...")
                            try:
                                self.kws.connect(threaded=True)
                                logger.info("✅ WebSocket connected for new trades")
                            except Exception as e:
                                logger.error(f"Failed to connect WebSocket: {e}")
                        
                        last_reload = time.time()
                    
                    # Check order status every 60 seconds to remove completed trades
                    if time.time() - last_status_check > 60:
                        self.check_all_trades_status()
                        last_status_check = time.time()
                    
                    # Attempt to reconnect websocket if disconnected and we have trades
                    if not self.is_connected and self.trades and time.time() - last_websocket_attempt > 30:
                        logger.warning("WebSocket disconnected, attempting to reconnect...")
                        try:
                            self.kws.connect(threaded=True)
                            logger.info("✅ WebSocket reconnected")
                        except Exception as e:
                            logger.error(f"WebSocket reconnection failed: {e}")
                        last_websocket_attempt = time.time()
            except KeyboardInterrupt:
                logger.info("Stopping trade monitor...")
                
                # Export trades to CSV and send via Telegram
                try:
                    if self.trades:
                        logger.info("Exporting trades to CSV before shutdown...")
                        csv_file = self.export_trades_to_csv()
                        
                        if csv_file:
                            # Send CSV file via Telegram
                            send_csv_file(
                                csv_file,
                                f"📊 Trade Monitor Stopped - Summary Report",
                                f"Trade monitoring session ended with {len(self.trades)} active positions."
                            )
                            logger.info(f"✅ CSV report sent via Telegram: {csv_file}")
                            log_trade_activity("CSV_SENT_TELEGRAM", "SHUTDOWN", f"File: {csv_file}")
                        else:
                            logger.warning("No CSV file generated")
                    else:
                        logger.info("No trades to export")
                        # Still send notification about shutdown
                        from telegram_notifications import send_system_status
                        send_system_status("OFFLINE", "Trade Monitor stopped - No active trades")
                        
                except Exception as e:
                    logger.error(f"Error during shutdown CSV export: {e}")
                    log_trade_activity("CSV_EXPORT_ERROR", "SHUTDOWN", f"Error: {str(e)}")
                
                # Stop websocket connection
                if self.kws:
                    self.kws.stop()
                    
                logger.info("Trade monitor stopped successfully")
                    
        except Exception as e:
            logger.error(f"Error starting websocket: {e}")

def main():
    """Main function"""
    monitor = TradeMonitor()
    monitor.start_monitoring()

if __name__ == "__main__":
    main() 