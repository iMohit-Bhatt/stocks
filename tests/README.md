# Trading System Tests

This directory contains comprehensive test scripts for the trading system.

## Test Files

### 1. `verify_setup.py` - Quick Setup Verification
**Purpose**: Basic setup verification
**Usage**: `python tests/verify_setup.py`
**What it tests**:
- Environment variables (API_KEY, API_SECRET)
- Required files existence
- File formats
- Kite session status
- Market time validation

### 2. `quick_test.py` - Quick Test
**Purpose**: Fast verification of essential components
**Usage**: `python tests/quick_test.py`
**What it tests**:
- Environment setup
- File structure
- Basic functionality

### 3. `test_setup.py` - Comprehensive Testing Suite
**Purpose**: Thorough testing of all system components
**Usage**: `python tests/test_setup.py`
**What it tests**:
- API connectivity
- Session validation
- Trade calculations
- File operations
- Logging system
- Market time logic
- Instrument lookup

### 4. `demo_mode.py` - Safe Demo Mode
**Purpose**: Simulate trading system without placing actual trades
**Usage**: `python tests/demo_mode.py`
**What it does**:
- Simulates market analysis
- Shows trade placement logic
- Demonstrates profit target monitoring
- Safe testing environment

### 5. `test_telegram_notifications.py` - Telegram Notification Testing
**Purpose**: Test all Telegram notification types
**Usage**: `python tests/test_telegram_notifications.py`
**What it tests**:
- Telegram connection and credentials
- New trade notifications
- Stop-loss hit notifications
- Profit target notifications (2x, 3x, 4x, 5x)
- Market close cleanup notifications
- Error notifications
- System status notifications
- Daily summary notifications
**Features**:
- Interactive test menu
- Automatic test suite
- Real-time notification testing
- Connection validation

## Running Tests

### From Auto-Trader directory:
```bash
# Quick verification
python tests/verify_setup.py

# Quick test
python tests/quick_test.py

# Comprehensive testing
python tests/test_setup.py

# Demo mode (safe testing)
python tests/demo_mode.py

# Telegram notification testing
python tests/test_telegram_notifications.py
```

### From tests directory:
```bash
cd tests

# Quick verification
python verify_setup.py

# Quick test
python quick_test.py

# Comprehensive testing
python test_setup.py

# Demo mode
python demo_mode.py

# Telegram notification testing
python test_telegram_notifications.py
```

## Test Results

- ✅ **PASS**: Component is working correctly
- ❌ **FAIL**: Component has issues that need fixing
- ⚠️ **WARNING**: Component has minor issues but may still work

## What Each Test Checks

### Environment Setup
- API credentials in `.env` file
- Required Python packages
- File permissions

### API Connectivity
- Kite Connect API access
- Session token validation
- Instrument data retrieval

### Trading Logic
- Trade quantity calculations
- Profit target calculations
- Stop-loss modifications
- Market time validation

### File Operations
- JSON read/write operations
- Trade data management
- Logging system

### Safety Features
- 2 PM cutoff validation
- Maximum trade limits
- Error handling

### Telegram Notifications
- Bot token and chat ID validation
- Message sending functionality
- All notification types
- Connection stability

## Troubleshooting

### Common Issues:

1. **Missing API credentials**
   - Create `.env` file with API_KEY and API_SECRET

2. **Missing ShortListedStocks.json**
   - Create file with proper format (best_buy, buy, best_sell, sell categories)

3. **Invalid Kite session**
   - Run `python GetEntry.py` to create new session

4. **Import errors**
   - Ensure all required packages are installed
   - Check Python path configuration

5. **Telegram notification issues**
   - Verify TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in `.env`
   - Check bot permissions in Telegram group
   - Test connection with `python tests/test_telegram_notifications.py`

## Next Steps

After running tests successfully:

1. **Run the actual system**:
   ```bash
   python GetEntry.py
   python TradeMonitor.py
   ```

2. **Monitor logs**:
   ```bash
   python view_logs.py summary
   ```

3. **Check demo results**:
   - View `demo_logs.log` for demo activities
   - Check `demo_trades.json` for simulated trades

4. **Test notifications**:
   ```bash
   python tests/test_telegram_notifications.py
   ``` 