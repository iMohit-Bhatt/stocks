# Trade Monitoring System

This system automatically monitors your trades and manages stop-loss orders based on multiple profit targets using real-time websocket data.

## Features

- **Real-time Price Monitoring**: Uses Kite Connect KiteTicker for live price updates
- **Automatic Stop-Loss Management**: Modifies stop-loss orders when profit targets are hit
- **Multiple Profit Target Tracking**: 
  - 1x Profit Target: No action (monitoring only)
  - 2x Profit Target: Moves stop-loss to entry price (breakeven)
  - 3x Profit Target: Moves stop-loss to 2x target level
  - 4x Profit Target: Moves stop-loss to 3x target level
  - 5x Profit Target: Moves stop-loss to 4x target level
- **Progressive Trailing**: Each target hit moves the stop-loss to protect more profits
- **Trade Persistence**: All trades are saved to `trades.json` and persist across sessions
- **Automatic Trade Cleanup**: Removes completed trades from monitoring when stop-loss or entry orders are executed

## Files

- `GetEntry.py` - Modified to save trade data to `trades.json` with multiple profit targets
- `TradeMonitor.py` - Main monitoring script with KiteTicker websocket connection
- `test_trade_monitor.py` - Test script for creating/viewing trades
- `trades.json` - Trade data file (created automatically)

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Create Kite Session**:
   ```bash
   python GetEntry.py
   ```
   This will create a `kite_token.json` file with your session.

## Usage

### 1. Place Trades
Run your entry script to place trades:
```bash
python GetEntry.py
```

This will:
- Place entry orders
- Place initial stop-loss orders
- Save trade data to `trades.json`
- Calculate 5 profit targets automatically (1x to 5x)

### 2. Start Trade Monitoring
```bash
python TradeMonitor.py
```

This will:
- Load existing trades from `trades.json`
- Connect to KiteTicker websocket
- Monitor live prices
- Automatically modify stop-loss orders when profit targets are hit (starting from 2x)
- Remove completed trades from monitoring when stop-loss or entry orders are executed

### 3. Test the System
```bash
# Create test trades
python test_trade_monitor.py create

# View current trades
python test_trade_monitor.py view

# Clear all trades
python test_trade_monitor.py clear
```

## Trade Data Structure

Each trade in `trades.json` contains:

```json
{
  "RELIANCE": {
    "order_id": "order_id",
    "sl_order_id": "stop_loss_order_id",
    "quantity": 1,
    "at_price": 2500.0,
    "stop_loss": 2450.0,
    "trade_type": "buy",
    "profit_target_1x": 2550.0,
    "profit_target_2x": 2600.0,
    "profit_target_3x": 2650.0,
    "profit_target_4x": 2700.0,
    "profit_target_5x": 2750.0,
    "profit_target_1x_hit": false,
    "profit_target_2x_hit": false,
    "profit_target_3x_hit": false,
    "profit_target_4x_hit": false,
    "profit_target_5x_hit": false,
    "entry_time": "2024-01-01T10:00:00+05:30",
    "instrument_token": "2885"
  }
}
```

## Profit Target Logic

### For BUY Trades:
- **Entry**: ₹2500
- **Stop Loss**: ₹2450
- **Risk**: ₹50
- **1x Target**: ₹2550 (₹50 profit) - **No action**
- **2x Target**: ₹2600 (₹100 profit) - **Move SL to entry**
- **3x Target**: ₹2650 (₹150 profit) - **Move SL to 2x level**
- **4x Target**: ₹2700 (₹200 profit) - **Move SL to 3x level**
- **5x Target**: ₹2750 (₹250 profit) - **Move SL to 4x level**

### For SELL Trades:
- **Entry**: ₹2500
- **Stop Loss**: ₹2550
- **Risk**: ₹50
- **1x Target**: ₹2450 (₹50 profit) - **No action**
- **2x Target**: ₹2400 (₹100 profit) - **Move SL to entry**
- **3x Target**: ₹2350 (₹150 profit) - **Move SL to 2x level**
- **4x Target**: ₹2300 (₹200 profit) - **Move SL to 3x level**
- **5x Target**: ₹2250 (₹250 profit) - **Move SL to 4x level**

## Progressive Stop-Loss Modification Rules

The system uses a **progressive trailing strategy** starting from 2x profit target:

1. **When 1x Target is Hit**: 
   - **No action** - Continue monitoring
   - Stop-loss remains at original level

2. **When 2x Target is Hit**:
   - Move stop-loss to entry price (breakeven)
   - Ensures no loss even if price reverses

3. **When 3x Target is Hit**:
   - Move stop-loss to 2x target level
   - Locks in 1x profit

4. **When 4x Target is Hit**:
   - Move stop-loss to 3x target level
   - Locks in 2x profit

5. **When 5x Target is Hit**:
   - Move stop-loss to 4x target level
   - Locks in 3x profit

## Trade Completion and Cleanup

The system automatically removes trades from monitoring when:

### **Stop-Loss Execution**:
- When stop-loss order is executed
- Trade is removed from `trades.json`
- Unsubscribes from websocket monitoring
- Logs: `🛑 Stop-loss executed for RELIANCE at 2450.0`

### **Order Status Monitoring**:
- Checks order status every 60 seconds
- Monitors stop-loss orders only
- Handles cancelled orders appropriately
- Automatically cleans up completed trades

## Example Trailing Scenario

**BUY Trade**: Entry ₹2500, SL ₹2450

1. **Price hits ₹2550 (1x)**: No action - SL stays at ₹2450
2. **Price hits ₹2600 (2x)**: SL moves to ₹2500 (entry price)
3. **Price hits ₹2650 (3x)**: SL moves to ₹2600 (2x level)
4. **Price hits ₹2700 (4x)**: SL moves to ₹2650 (3x level)
5. **Price hits ₹2750 (5x)**: SL moves to ₹2700 (4x level)
6. **Stop-loss hit at ₹2700**: Trade removed from monitoring

This ensures that:
- At 1x: No action taken, let the trade run
- At 2x: You're at breakeven
- At 3x: You're guaranteed 1x profit
- At 4x: You're guaranteed 2x profit
- At 5x: You're guaranteed 3x profit
- When stop-loss hit: Trade automatically removed from monitoring

## Logging

The monitor provides detailed logging:
- ✅ Successful operations
- ❌ Errors and failures
- 📊 Live price updates
- 🎯 Profit target hits (2x, 3x, 4x, 5x)
- 🔄 Stop-loss modifications
- 🛑 Stop-loss executions
- ❌ Order cancellations

## Important Notes

1. **Market Hours**: The system works during market hours (9:15 AM - 3:30 PM IST)
2. **Session Management**: Ensure you have a valid Kite session before starting the monitor
3. **Order Management**: The system automatically cancels old stop-loss orders and places new ones
4. **Error Handling**: The system includes comprehensive error handling and reconnection logic
5. **Progressive Protection**: Each target hit provides better profit protection
6. **KiteTicker**: Uses Kite's official websocket implementation for reliable real-time data
7. **1x Target**: No stop-loss modification at 1x target - allows trades to run freely
8. **Automatic Cleanup**: Completed trades are automatically removed from monitoring
9. **Order Status Monitoring**: Checks order status every 60 seconds

## Troubleshooting

### No Trades to Monitor
- Ensure `trades.json` exists and contains valid trade data
- Run `GetEntry.py` to place trades first

### WebSocket Connection Issues
- Check your internet connection
- Verify Kite session is valid
- The system will automatically attempt to reconnect
- KiteTicker handles reconnection automatically

### Order Modification Errors
- Check if orders are still active
- Verify sufficient margin for new orders
- Check market hours and trading status

### Trade Cleanup Issues
- Check if orders are properly executed
- Verify order IDs are correct in `trades.json`
- Monitor logs for order status updates

## Example Workflow

1. **Morning Setup**:
   ```bash
   python GetEntry.py  # Place trades based on signals
   ```

2. **Start Monitoring**:
   ```bash
   python TradeMonitor.py  # Monitor and manage trades
   ```

3. **Evening Review**:
   ```bash
   python test_trade_monitor.py view  # Check trade status
   ```

The system will automatically handle all stop-loss modifications based on multiple profit targets, providing progressive profit protection as your trades move in your favor, and automatically clean up completed trades! 