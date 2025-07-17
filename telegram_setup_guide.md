# Telegram Integration Setup Guide

This guide will help you set up Telegram notifications for your trading system.

## 🚀 Step 1: Create a Telegram Bot

### 1.1 Create Bot via BotFather
1. Open Telegram and search for `@BotFather`
2. Send `/start` to BotFather
3. Send `/newbot` to create a new bot
4. Choose a name for your bot (e.g., "Trading Bot")
5. Choose a username for your bot (e.g., "my_trading_bot")
6. BotFather will give you a **Bot Token** (save this!)

### 1.2 Get Your Chat ID
1. Add your bot to a group or start a chat with it
2. Send any message to the bot
3. Visit this URL in your browser (replace with your bot token):
   ```
   https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
   ```
4. Look for the `"chat":{"id":` field - this is your **Chat ID**

## 🔧 Step 2: Update Your .env File

Add these lines to your `.env` file:

```env
# Existing variables
API_KEY=your_kite_api_key
API_SECRET=your_kite_api_secret

# New Telegram variables
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

## 🧪 Step 3: Test the Integration

Run the test script:

```bash
python telegram_notifications.py
```

You should receive a test message in your Telegram group.

## 📱 Step 4: Integration with Trading System

The Telegram notifications are now integrated into your trading system. You'll receive notifications for:

### ✅ New Trade Alerts
```
🟢 NEW TRADE ALERT 🟢

📊 Symbol: RELIANCE
🎯 Action: BOUGHT
📈 Quantity: 20
💰 Entry Price: ₹2500
🛑 Stop Loss: ₹2450
🆔 Order ID: 123456
⏰ Time: 10:15:30

💡 Trade placed successfully!
```

### 🛑 Stop Loss Notifications
```
🛑 STOP LOSS HIT 🛑

📊 Symbol: RELIANCE
📈 Quantity: 20
💰 Exit Price: ₹2450
💸 Loss Amount: ₹1000
🆔 Order ID: 123457
⏰ Time: 11:30:45

😔 Position closed at stop-loss
```

### 🎯 Profit Target Notifications
```
🎯🎯 PROFIT TARGET HIT 🎯🎯

📊 Symbol: RELIANCE
🎯 Target Level: 3X
💰 Target Price: ₹2650
🛑 New Stop Loss: ₹2550
🆔 Order ID: 123458
⏰ Time: 14:20:15

🎉 Trailing stop-loss updated!
```

### 🏁 Market Close Notifications
```
🏁 MARKET CLOSE CLEANUP 🏁

📊 Positions Exited: 3
📋 Orders Cancelled: 2
💾 Backup File: trades_backup_20240115_151400.json
⏰ Time: 15:14:00

✅ All positions closed and orders cancelled
📅 Ready for tomorrow's trading
```

## 🔄 Step 5: Update Your Trading Scripts

The notifications are automatically integrated. The system will send notifications for:

1. **New trades** - When a trade is placed
2. **Stop-loss hits** - When stop-loss is triggered
3. **Profit targets** - When 2x, 3x, 4x, 5x targets are hit
4. **Market close** - When cleanup is performed at 3:14 PM
5. **Errors** - When system errors occur
6. **System status** - When system starts/stops

## 📊 Step 6: Customize Notifications

You can customize the notification messages by editing `telegram_notifications.py`:

- Change emojis
- Modify message format
- Add more information
- Change notification timing

## 🛠️ Troubleshooting

### Issue: "Telegram credentials not found"
**Solution:** Make sure your `.env` file has the correct credentials:
```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=-1001234567890
```

### Issue: "Failed to send Telegram message"
**Solution:** 
1. Check your internet connection
2. Verify bot token is correct
3. Verify chat ID is correct
4. Make sure bot is added to the group

### Issue: No notifications received
**Solution:**
1. Run `python telegram_notifications.py` to test
2. Check if bot has permission to send messages
3. Verify chat ID is for the correct group

## 📱 Telegram Bot Commands

You can add these commands to your bot:

- `/status` - Check system status
- `/positions` - Show current positions
- `/trades` - Show today's trades
- `/help` - Show available commands

## 🔒 Security Notes

1. **Never share your bot token** - Keep it private
2. **Use private groups** - For better security
3. **Regular token rotation** - Change tokens periodically
4. **Monitor notifications** - Check for unusual activity

## 🎉 Success!

Once setup is complete, you'll receive real-time notifications for all trading activities in your Telegram group!

---

**Need help?** Check the logs or run the test script to verify everything is working correctly. 