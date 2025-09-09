#!/usr/bin/env python3
"""
Telegram notification system for trading bot
Sends notifications for trade events, stop-loss hits, profit targets, and market close
"""

import requests
import json
import os
from datetime import datetime
from pytz import timezone
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set timezone
tz = timezone("Asia/Kolkata")

class TelegramNotifier:
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        
        if not self.bot_token or not self.chat_id:
            print("⚠️ Telegram credentials not found in .env file")
            print("Please add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to your .env file")
    
    def send_message(self, message, parse_mode="HTML"):
        """
        Send message to Telegram
        """
        if not self.bot_token or not self.chat_id:
            print(f"❌ Cannot send Telegram message: {message}")
            return False
        
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode
            }
            
            response = requests.post(url, data=data)
            
            if response.status_code == 200:
                print(f"✅ Telegram message sent: {message[:50]}...")
                return True
            else:
                print(f"❌ Failed to send Telegram message: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending Telegram message: {e}")
            return False
    
    def send_document(self, file_path, caption="", parse_mode="HTML"):
        """
        Send document to Telegram
        """
        if not self.bot_token or not self.chat_id:
            print(f"❌ Cannot send Telegram document: {file_path}")
            return False
        
        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            return False
        
        try:
            url = f"{self.base_url}/sendDocument"
            
            with open(file_path, 'rb') as file:
                files = {'document': file}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption,
                    'parse_mode': parse_mode
                }
                
                response = requests.post(url, data=data, files=files)
            
            if response.status_code == 200:
                print(f"✅ Telegram document sent: {file_path}")
                return True
            else:
                print(f"❌ Failed to send Telegram document: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending Telegram document: {e}")
            return False
    
    def send_trade_notification(self, symbol, action, quantity, entry_price, stop_loss, order_id):
        """
        Send notification when a new trade is placed
        """
        emoji = "🟢" if action.lower() == "buy" else "🔴"
        action_text = "BOUGHT" if action.lower() == "buy" else "SOLD"
        
        message = f"""
{emoji} <b>NEW TRADE ALERT</b> {emoji}

📊 <b>Symbol:</b> {symbol}
🎯 <b>Action:</b> {action_text}
📈 <b>Quantity:</b> {quantity}
💰 <b>Entry Price:</b> ₹{entry_price}
🛑 <b>Stop Loss:</b> ₹{stop_loss}
🆔 <b>Order ID:</b> {order_id}
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}

💡 <i>Trade placed successfully!</i>
        """
        
        return self.send_message(message.strip())
    
    def send_stop_loss_notification(self, symbol, quantity, exit_price, loss_amount, order_id):
        """
        Send notification when stop-loss is hit
        """
        message = f"""
🛑 <b>STOP LOSS HIT</b> 🛑

📊 <b>Symbol:</b> {symbol}
📈 <b>Quantity:</b> {quantity}
💰 <b>Exit Price:</b> ₹{exit_price}
💸 <b>Loss Amount:</b> ₹{loss_amount}
🆔 <b>Order ID:</b> {order_id}
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}

😔 <i>Position closed at stop-loss</i>
        """
        
        return self.send_message(message.strip())
    
    def send_profit_target_notification(self, symbol, target_level, target_price, new_stop_loss, order_id):
        """
        Send notification when profit target is hit
        """
        emoji_map = {
            "2x": "🎯",
            "3x": "🎯🎯",
            "4x": "🎯🎯🎯",
            "5x": "🎯🎯🎯🎯"
        }
        
        emoji = emoji_map.get(target_level.lower(), "🎯")
        
        message = f"""
{emoji} <b>PROFIT TARGET HIT</b> {emoji}

📊 <b>Symbol:</b> {symbol}
🎯 <b>Target Level:</b> {target_level.upper()}
💰 <b>Target Price:</b> ₹{target_price}
🛑 <b>New Stop Loss:</b> ₹{new_stop_loss}
🆔 <b>Order ID:</b> {order_id}
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}

🎉 <i>Trailing stop-loss updated!</i>
        """
        
        return self.send_message(message.strip())
    
    def send_market_close_notification(self, positions_exited, orders_cancelled, backup_file):
        """
        Send notification when market closes and cleanup is performed
        """
        message = f"""
🏁 <b>MARKET CLOSE CLEANUP</b> 🏁

📊 <b>Positions Exited:</b> {positions_exited}
📋 <b>Orders Cancelled:</b> {orders_cancelled}
💾 <b>Backup File:</b> {backup_file}
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}

✅ <i>All positions closed and orders cancelled</i>
📅 <i>Ready for tomorrow's trading</i>
        """
        
        return self.send_message(message.strip())
    
    def send_daily_summary(self, total_trades, profitable_trades, total_pnl):
        """
        Send daily trading summary
        """
        emoji = "🟢" if total_pnl >= 0 else "🔴"
        
        message = f"""
📊 <b>DAILY TRADING SUMMARY</b> 📊

📈 <b>Total Trades:</b> {total_trades}
✅ <b>Profitable Trades:</b> {profitable_trades}
💰 <b>Total P&L:</b> {emoji} ₹{total_pnl}
📅 <b>Date:</b> {datetime.now(tz).strftime('%Y-%m-%d')}

📈 <i>End of trading day</i>
        """
        
        return self.send_message(message.strip())
    
    def send_error_notification(self, error_message, context=""):
        """
        Send notification for errors
        """
        message = f"""
❌ <b>TRADING SYSTEM ERROR</b> ❌

🚨 <b>Error:</b> {error_message}
📋 <b>Context:</b> {context}
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}

⚠️ <i>Please check the system immediately</i>
        """
        
        return self.send_message(message.strip())
    
    def send_system_status(self, status, details=""):
        """
        Send system status updates
        """
        emoji = "🟢" if status == "ONLINE" else "🔴"
        
        message = f"""
{emoji} <b>SYSTEM STATUS</b> {emoji}

📊 <b>Status:</b> {status}
📋 <b>Details:</b> {details}
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}
        """
        
        return self.send_message(message.strip())
    
    def send_csv_report(self, csv_file_path, title, description):
        """
        Send CSV file with trading report
        """
        if not os.path.exists(csv_file_path):
            print(f"❌ CSV file not found: {csv_file_path}")
            return False
        
        caption = f"""
📊 <b>{title}</b>

📈 <b>Description:</b> {description}
📅 <b>Generated:</b> {datetime.now(tz).strftime('%Y-%m-%d %H:%M:%S')}
📁 <b>File:</b> {os.path.basename(csv_file_path)}

💼 <i>Detailed trade analysis report attached</i>
        """
        
        return self.send_document(csv_file_path, caption.strip())

# Global notifier instance
telegram = TelegramNotifier()

def send_trade_notification(symbol, action, quantity, entry_price, stop_loss, order_id):
    """Helper function to send trade notification"""
    return telegram.send_trade_notification(symbol, action, quantity, entry_price, stop_loss, order_id)

def send_stop_loss_notification(symbol, quantity, exit_price, loss_amount, order_id):
    """Helper function to send stop-loss notification"""
    return telegram.send_stop_loss_notification(symbol, quantity, exit_price, loss_amount, order_id)

def send_profit_target_notification(symbol, target_level, target_price, new_stop_loss, order_id):
    """Helper function to send profit target notification"""
    return telegram.send_profit_target_notification(symbol, target_level, target_price, new_stop_loss, order_id)

def send_market_close_notification(positions_exited, orders_cancelled, backup_file):
    """Helper function to send market close notification"""
    return telegram.send_market_close_notification(positions_exited, orders_cancelled, backup_file)

def send_error_notification(error_message, context=""):
    """Helper function to send error notification"""
    return telegram.send_error_notification(error_message, context)

def send_system_status(status, details=""):
    """Helper function to send system status"""
    return telegram.send_system_status(status, details)

def send_csv_file(csv_file_path, title, description):
    """Helper function to send CSV file"""
    return telegram.send_csv_report(csv_file_path, title, description)

def test_telegram_connection():
    """
    Test Telegram connection and send a test message
    """
    print("🧪 Testing Telegram connection...")
    
    if not telegram.bot_token or not telegram.chat_id:
        print("❌ Telegram credentials not found")
        print("Please add to your .env file:")
        print("TELEGRAM_BOT_TOKEN=your_bot_token")
        print("TELEGRAM_CHAT_ID=your_chat_id")
        return False
    
    test_message = f"""
🧪 <b>TELEGRAM TEST MESSAGE</b> 🧪

✅ <b>Connection Status:</b> SUCCESS
⏰ <b>Time:</b> {datetime.now(tz).strftime('%H:%M:%S')}
📅 <b>Date:</b> {datetime.now(tz).strftime('%Y-%m-%d')}

🎉 <i>Trading system Telegram integration is working!</i>
        """
    
    success = telegram.send_message(test_message.strip())
    
    if success:
        print("✅ Telegram connection test successful!")
        return True
    else:
        print("❌ Telegram connection test failed!")
        return False

if __name__ == "__main__":
    test_telegram_connection() 