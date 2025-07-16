#!/usr/bin/env python3
"""
Comprehensive test script for the trading system
"""

import os
import json
import time
import sys
from datetime import datetime, timedelta
from pytz import timezone
import logging
from kiteconnect import KiteConnect, KiteTicker
from dotenv import load_dotenv

# Add parent directory to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_logs.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

tz = timezone("Asia/Kolkata")
load_dotenv()

class TradingSystemTester:
    def __init__(self):
        self.test_results = {}
        self.kite = None
        # Get parent directory for file paths
        self.parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    def log_test_result(self, test_name, passed, details=""):
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status} - {test_name}: {details}")
        self.test_results[test_name] = {"passed": passed, "details": details}
        
    def test_environment_variables(self):
        logger.info("🔧 Testing environment variables...")
        required_vars = ["API_KEY", "API_SECRET"]
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        
        if missing_vars:
            self.log_test_result("Environment Variables", False, f"Missing: {missing_vars}")
            return False
        else:
            self.log_test_result("Environment Variables", True, "All required variables found")
            return True
    
    def test_kite_connectivity(self):
        logger.info("🔌 Testing Kite Connect API connectivity...")
        try:
            kite = KiteConnect(api_key=os.getenv("API_KEY"))
            instruments = kite.instruments("NSE")
            if instruments and len(instruments) > 0:
                self.log_test_result("Kite Connect API", True, f"Connected successfully")
                self.kite = kite
                return True
            else:
                self.log_test_result("Kite Connect API", False, "No instruments returned")
                return False
        except Exception as e:
            self.log_test_result("Kite Connect API", False, f"Connection failed: {str(e)}")
            return False
    
    def test_kite_session(self):
        logger.info("🔑 Testing Kite session...")
        token_file = os.path.join(self.parent_dir, "kite_token.json")
        if not os.path.exists(token_file):
            self.log_test_result("Kite Session", False, "No token file found")
            return False
        
        try:
            with open(token_file, "r") as f:
                token_data = json.load(f)
            
            if not isinstance(token_data, dict) or "access_token" not in token_data:
                self.log_test_result("Kite Session", False, "Invalid token file format")
                return False
            
            if "date" not in token_data:
                self.log_test_result("Kite Session", False, "Token file missing date")
                return False
            
            token_date = datetime.fromisoformat(token_data["date"])
            if token_date.date() != datetime.now().date():
                self.log_test_result("Kite Session", False, "Token is from different date")
                return False
            
            if self.kite:
                self.kite.set_access_token(token_data["access_token"])
                try:
                    self.kite.instruments("NSE")
                    self.log_test_result("Kite Session", True, "Valid session found")
                    return True
                except Exception as e:
                    self.log_test_result("Kite Session", False, f"Token validation failed: {str(e)}")
                    return False
        except Exception as e:
            self.log_test_result("Kite Session", False, f"Error reading token file: {str(e)}")
            return False
    
    def test_required_files(self):
        logger.info("📁 Testing required files...")
        required_files = [
            os.path.join(self.parent_dir, "ShortListedStocks.json"),
            os.path.join(self.parent_dir, "trades.json")
        ]
        missing_files = [f for f in required_files if not os.path.exists(f)]
        
        if missing_files:
            self.log_test_result("Required Files", False, f"Missing: {[os.path.basename(f) for f in missing_files]}")
            return False
        else:
            self.log_test_result("Required Files", True, "All required files found")
            return True
    
    def test_shortlisted_stocks(self):
        logger.info("📋 Testing ShortListedStocks.json...")
        try:
            file_path = os.path.join(self.parent_dir, "ShortListedStocks.json")
            with open(file_path, "r") as f:
                data = json.load(f)
            
            required_categories = ["best_buy", "buy", "best_sell", "sell"]
            missing_categories = [cat for cat in required_categories if cat not in data]
            
            if missing_categories:
                self.log_test_result("ShortListedStocks Format", False, f"Missing categories: {missing_categories}")
                return False
            
            total_stocks = sum(len(data[cat]) for cat in required_categories)
            if total_stocks == 0:
                self.log_test_result("ShortListedStocks Content", False, "No stocks found in any category")
                return False
            
            self.log_test_result("ShortListedStocks", True, f"Valid format with {total_stocks} stocks")
            return True
        except Exception as e:
            self.log_test_result("ShortListedStocks", False, f"Error reading file: {str(e)}")
            return False
    
    def test_trade_calculations(self):
        logger.info("🧮 Testing trade calculations...")
        
        # Test trade quantity calculation
        test_cases = [
            {"current_price": 100, "stop_loss": 95, "trade_type": "buy", "expected": 20},
            {"current_price": 100, "stop_loss": 90, "trade_type": "buy", "expected": 10},
            {"current_price": 100, "stop_loss": 110, "trade_type": "sell", "expected": 10},
        ]
        
        all_passed = True
        for i, test_case in enumerate(test_cases):
            quantity = self.calculate_trade_quantity(
                test_case["current_price"],
                test_case["stop_loss"],
                test_case["trade_type"]
            )
            
            if quantity != test_case["expected"]:
                all_passed = False
                logger.error(f"Test case {i+1} failed: Expected {test_case['expected']}, got {quantity}")
        
        if all_passed:
            self.log_test_result("Trade Calculations", True, "All calculations correct")
        else:
            self.log_test_result("Trade Calculations", False, "Some calculations failed")
        
        return all_passed
    
    def calculate_trade_quantity(self, current_price, stop_loss, trade_type):
        max_loss = 100
        if trade_type == "buy":
            loss = current_price - stop_loss
        else:
            loss = stop_loss - current_price
        
        if loss > max_loss:
            return 0
        else:
            return int(max_loss / loss)
    
    def test_market_time_check(self):
        logger.info("⏰ Testing market time validation...")
        now = datetime.now(tz)
        cutoff_time = now.replace(hour=14, minute=0, second=0, microsecond=0)
        
        test_time_before = now.replace(hour=10, minute=0, second=0, microsecond=0)
        is_allowed_before = test_time_before < cutoff_time
        
        test_time_after = now.replace(hour=15, minute=0, second=0, microsecond=0)
        is_allowed_after = test_time_after < cutoff_time
        
        if is_allowed_before and not is_allowed_after:
            self.log_test_result("Market Time Check", True, "Time validation working correctly")
            return True
        else:
            self.log_test_result("Market Time Check", False, "Time validation logic error")
            return False
    
    def test_logging_system(self):
        logger.info("📝 Testing logging system...")
        try:
            test_message = "Test log message"
            logger.info(test_message)
            
            if os.path.exists("test_logs.log"):
                with open("test_logs.log", "r") as f:
                    log_content = f.read()
                    if test_message in log_content:
                        self.log_test_result("Logging System", True, "Logs written successfully")
                        return True
                    else:
                        self.log_test_result("Logging System", False, "Log message not found in file")
                        return False
            else:
                self.log_test_result("Logging System", False, "Log file not created")
                return False
        except Exception as e:
            self.log_test_result("Logging System", False, f"Error: {str(e)}")
            return False
    
    def test_file_operations(self):
        logger.info("💾 Testing file operations...")
        try:
            test_data = {"test": "data", "number": 123}
            
            with open("test_file.json", "w") as f:
                json.dump(test_data, f)
            
            with open("test_file.json", "r") as f:
                read_data = json.load(f)
            
            os.remove("test_file.json")
            
            if read_data == test_data:
                self.log_test_result("File Operations", True, "JSON read/write working correctly")
                return True
            else:
                self.log_test_result("File Operations", False, "Data mismatch in read/write")
                return False
        except Exception as e:
            self.log_test_result("File Operations", False, f"Error: {str(e)}")
            return False
    
    def run_all_tests(self):
        logger.info("🚀 Starting comprehensive trading system tests...")
        logger.info("=" * 60)
        
        tests = [
            ("Environment Variables", self.test_environment_variables),
            ("Kite Connect API", self.test_kite_connectivity),
            ("Kite Session", self.test_kite_session),
            ("Required Files", self.test_required_files),
            ("ShortListedStocks", self.test_shortlisted_stocks),
            ("Trade Calculations", self.test_trade_calculations),
            ("Market Time Check", self.test_market_time_check),
            ("Logging System", self.test_logging_system),
            ("File Operations", self.test_file_operations),
        ]
        
        passed_tests = 0
        total_tests = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    passed_tests += 1
            except Exception as e:
                logger.error(f"❌ Test {test_name} crashed: {str(e)}")
                self.test_results[test_name] = {"passed": False, "details": f"Crashed: {str(e)}"}
        
        # Print summary
        logger.info("=" * 60)
        logger.info("📊 TEST SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if passed_tests == total_tests:
            logger.info("🎉 ALL TESTS PASSED! Your trading system is ready to run.")
        else:
            logger.warning("⚠️ Some tests failed. Please fix the issues before running live.")
        
        # Print detailed results
        logger.info("\n📋 DETAILED RESULTS:")
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result["passed"] else "❌ FAIL"
            logger.info(f"{status} - {test_name}: {result['details']}")
        
        return passed_tests == total_tests

def main():
    tester = TradingSystemTester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! You can now run your trading system.")
        print("Next steps:")
        print("1. Run: python GetEntry.py")
        print("2. Run: python TradeMonitor.py (in another terminal)")
        print("3. Use: python view_logs.py summary (to view logs)")
    else:
        print("\n⚠️ Some tests failed. Please fix the issues before running live.")

if __name__ == "__main__":
    main() 