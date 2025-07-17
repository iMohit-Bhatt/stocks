#!/usr/bin/env python3
"""
Test file for Telegram notifications
Tests all types of notifications used in the trading system
"""

import sys
import os
import time
from datetime import datetime

# Add parent directory to path to import telegram_notifications
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telegram_notifications import (
    send_trade_notification,
    send_stop_loss_notification,
    send_profit_target_notification,
    send_market_close_notification,
    send_error_notification,
    send_system_status,
    test_telegram_connection
)

def test_all_notifications():
    """Test all types of notifications"""
    print("🧪 Testing Telegram Notifications")
    print("=" * 50)
    
    # Test 1: Connection Test
    print("\n1️⃣ Testing Telegram Connection...")
    if test_telegram_connection():
        print("✅ Connection test successful!")
    else:
        print("❌ Connection test failed!")
        return False
    
    time.sleep(2)  # Wait between notifications
    
    # Test 2: New Trade Notification
    print("\n2️⃣ Testing New Trade Notification...")
    success = send_trade_notification(
        symbol="RELIANCE",
        action="buy",
        quantity=20,
        entry_price=2500.50,
        stop_loss=2450.00,
        order_id="123456789"
    )
    print("✅ New trade notification sent!" if success else "❌ Failed to send new trade notification")
    
    time.sleep(2)
    
    # Test 3: Stop Loss Notification
    print("\n3️⃣ Testing Stop Loss Notification...")
    success = send_stop_loss_notification(
        symbol="RELIANCE",
        quantity=20,
        exit_price=2450.00,
        loss_amount=1010.00,
        order_id="123456790"
    )
    print("✅ Stop loss notification sent!" if success else "❌ Failed to send stop loss notification")
    
    time.sleep(2)
    
    # Test 4: Profit Target Notifications (2x, 3x, 4x, 5x)
    print("\n4️⃣ Testing Profit Target Notifications...")
    
    profit_targets = [
        ("RELIANCE", "2x", 2550.00, 2500.50),
        ("RELIANCE", "3x", 2600.00, 2550.00),
        ("RELIANCE", "4x", 2650.00, 2600.00),
        ("RELIANCE", "5x", 2700.00, 2650.00)
    ]
    
    for symbol, target_level, target_price, new_stop_loss in profit_targets:
        success = send_profit_target_notification(
            symbol=symbol,
            target_level=target_level,
            target_price=target_price,
            new_stop_loss=new_stop_loss,
            order_id="123456791"
        )
        print(f"✅ {target_level} profit target notification sent!" if success else f"❌ Failed to send {target_level} notification")
        time.sleep(1)
    
    time.sleep(2)
    
    # Test 5: Market Close Notification
    print("\n5️⃣ Testing Market Close Notification...")
    success = send_market_close_notification(
        positions_exited=3,
        orders_cancelled=2,
        backup_file="trades_backup_20240115_151400.json"
    )
    print("✅ Market close notification sent!" if success else "❌ Failed to send market close notification")
    
    time.sleep(2)
    
    # Test 6: Error Notification
    print("\n6️⃣ Testing Error Notification...")
    success = send_error_notification(
        error_message="Connection timeout to Kite API",
        context="Trade placement for RELIANCE"
    )
    print("✅ Error notification sent!" if success else "❌ Failed to send error notification")
    
    time.sleep(2)
    
    # Test 7: System Status Notification
    print("\n7️⃣ Testing System Status Notification...")
    success = send_system_status(
        status="ONLINE",
        details="All systems operational, monitoring 3 active trades"
    )
    print("✅ System status notification sent!" if success else "❌ Failed to send system status notification")
    
    time.sleep(2)
    
    # Test 8: Daily Summary Notification (using the class method directly)
    print("\n8️⃣ Testing Daily Summary Notification...")
    from telegram_notifications import telegram
    success = telegram.send_daily_summary(
        total_trades=5,
        profitable_trades=3,
        total_pnl=2500.00
    )
    print("✅ Daily summary notification sent!" if success else "❌ Failed to send daily summary notification")
    
    print("\n" + "=" * 50)
    print("🎉 All notification tests completed!")
    print("Check your Telegram group for all the test messages.")
    return True

def test_specific_notification(notification_type):
    """Test a specific type of notification"""
    print(f"🧪 Testing {notification_type} notification...")
    
    if notification_type == "trade":
        return send_trade_notification("RELIANCE", "buy", 20, 2500.50, 2450.00, "123456789")
    
    elif notification_type == "stop_loss":
        return send_stop_loss_notification("RELIANCE", 20, 2450.00, 1010.00, "123456790")
    
    elif notification_type == "profit_target":
        return send_profit_target_notification("RELIANCE", "3x", 2600.00, 2550.00, "123456791")
    
    elif notification_type == "market_close":
        return send_market_close_notification(3, 2, "trades_backup_20240115_151400.json")
    
    elif notification_type == "error":
        return send_error_notification("Test error message", "Test context")
    
    elif notification_type == "status":
        return send_system_status("ONLINE", "Test status")
    
    elif notification_type == "summary":
        from telegram_notifications import telegram
        return telegram.send_daily_summary(5, 3, 2500.00)
    
    else:
        print(f"❌ Unknown notification type: {notification_type}")
        return False

def interactive_test():
    """Interactive test menu"""
    print("\n🧪 Interactive Telegram Notification Test")
    print("=" * 40)
    
    while True:
        print("\nAvailable tests:")
        print("1. Connection test")
        print("2. New trade notification")
        print("3. Stop loss notification")
        print("4. Profit target notification")
        print("5. Market close notification")
        print("6. Error notification")
        print("7. System status notification")
        print("8. Daily summary notification")
        print("9. Test all notifications")
        print("0. Exit")
        
        choice = input("\nEnter your choice (0-9): ").strip()
        
        if choice == "0":
            print("👋 Exiting test...")
            break
        
        elif choice == "1":
            test_telegram_connection()
        
        elif choice == "2":
            test_specific_notification("trade")
        
        elif choice == "3":
            test_specific_notification("stop_loss")
        
        elif choice == "4":
            test_specific_notification("profit_target")
        
        elif choice == "5":
            test_specific_notification("market_close")
        
        elif choice == "6":
            test_specific_notification("error")
        
        elif choice == "7":
            test_specific_notification("status")
        
        elif choice == "8":
            test_specific_notification("summary")
        
        elif choice == "9":
            test_all_notifications()
        
        else:
            print("❌ Invalid choice. Please try again.")
        
        time.sleep(1)

def main():
    """Main function"""
    print("🚀 Telegram Notification Test Suite")
    print("=" * 40)
    
    # Check if .env file exists (try both current and parent directory)
    env_path = ".env"
    if not os.path.exists(env_path):
        env_path = "../.env"
        if not os.path.exists(env_path):
            print("❌ .env file not found!")
            print("Please make sure you have set up your Telegram credentials in .env file")
            return
    
    print(f"✅ Found .env file at: {env_path}")
    
    # Check if required environment variables are set
    from dotenv import load_dotenv
    load_dotenv(env_path)
    
    if not os.getenv("TELEGRAM_BOT_TOKEN") or not os.getenv("TELEGRAM_CHAT_ID"):
        print("❌ Telegram credentials not found in .env file!")
        print("Please add TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID to your .env file")
        return
    
    print("✅ Environment variables found")
    
    # Ask user what type of test they want
    print("\nChoose test type:")
    print("1. Run all tests automatically")
    print("2. Interactive test menu")
    
    choice = input("Enter choice (1 or 2): ").strip()
    
    if choice == "1":
        test_all_notifications()
    elif choice == "2":
        interactive_test()
    else:
        print("❌ Invalid choice. Running all tests...")
        test_all_notifications()

if __name__ == "__main__":
    main() 