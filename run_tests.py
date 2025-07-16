#!/usr/bin/env python3
"""
Test runner script for the trading system
Runs all tests from the main directory
"""

import os
import sys
import subprocess
from datetime import datetime

def run_test(test_name, test_file):
    """Run a specific test and return the result"""
    print(f"\n{'='*60}")
    print(f"🧪 Running {test_name}...")
    print(f"{'='*60}")
    
    try:
        # Run the test
        result = subprocess.run([
            sys.executable, 
            os.path.join("tests", test_file)
        ], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        
        # Print output
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("ERRORS:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"❌ Error running {test_name}: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Trading System Test Runner")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Define tests to run
    tests = [
        ("Quick Setup Verification", "verify_setup.py"),
        ("Quick Test", "quick_test.py"),
        ("Comprehensive Test Suite", "test_setup.py"),
        ("Demo Mode", "demo_mode.py")
    ]
    
    results = {}
    total_tests = len(tests)
    passed_tests = 0
    
    # Run each test
    for test_name, test_file in tests:
        success = run_test(test_name, test_file)
        results[test_name] = success
        if success:
            passed_tests += 1
    
    # Print summary
    print(f"\n{'='*60}")
    print("📊 TEST RUNNER SUMMARY")
    print(f"{'='*60}")
    print(f"Total tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    print(f"Success rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print(f"\n📋 DETAILED RESULTS:")
    for test_name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    if passed_tests == total_tests:
        print(f"\n🎉 ALL TESTS PASSED!")
        print("Your trading system is ready to run.")
        print("\nNext steps:")
        print("1. Run: python GetEntry.py")
        print("2. Run: python TradeMonitor.py")
        print("3. Use: python view_logs.py summary")
    else:
        print(f"\n⚠️ Some tests failed.")
        print("Please fix the issues before running live.")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 