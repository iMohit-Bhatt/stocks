#!/usr/bin/env python3
"""
Script to check timezone settings and machine time
"""

from datetime import datetime
from pytz import timezone
import time
import os

def check_timezone_info():
    """
    Check and display timezone information
    """
    print("🌍 TIMEZONE INFORMATION")
    print("=" * 50)
    
    # Get system timezone
    system_tz = time.tzname
    print(f"🖥️ System timezone: {system_tz}")
    
    # Get current system time
    system_time = datetime.now()
    print(f"🕐 System time: {system_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Get IST time
    ist_tz = timezone("Asia/Kolkata")
    ist_time = datetime.now(ist_tz)
    print(f"🇮🇳 IST time: {ist_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if system time matches IST
    time_diff = abs((system_time - ist_time.replace(tzinfo=None)).total_seconds())
    
    if time_diff < 60:  # Within 1 minute
        print("✅ System time matches IST (within 1 minute)")
    else:
        print(f"⚠️ System time differs from IST by {time_diff/60:.1f} minutes")
        print("💡 This might affect the daily job timing")
    
    print("-" * 50)
    
    return time_diff < 60

def check_daily_job_timing():
    """
    Show how the daily job would behave with current time
    """
    print("⏰ DAILY JOB TIMING ANALYSIS")
    print("=" * 50)
    
    ist_tz = timezone("Asia/Kolkata")
    now = ist_tz.localize(datetime.now())
    
    print(f"🕐 Current IST time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check if it's before 9:45 AM
    target_945 = now.replace(hour=9, minute=45, second=0, microsecond=0)
    
    if now < target_945:
        wait_seconds = (target_945 - now).total_seconds()
        wait_minutes = wait_seconds / 60
        print(f"🎯 Will wait until 9:45 AM ({wait_minutes:.1f} minutes)")
    else:
        print("✅ Past 9:45 AM, would run at next 15-minute interval")
        
        # Calculate next 15-minute interval
        minutes = now.minute
        rounded_minutes = (minutes // 15) * 15
        next_run = now.replace(minute=rounded_minutes, second=0, microsecond=0)
        
        if next_run <= now:
            next_run = next_run.replace(minute=next_run.minute + 15)
        
        wait_seconds = (next_run - now).total_seconds()
        wait_minutes = wait_seconds / 60
        print(f"🎯 Next run at: {next_run.strftime('%H:%M')} ({wait_minutes:.1f} minutes)")
    
    # Check cutoff time
    cutoff_time = now.replace(hour=14, minute=0, second=0, microsecond=0)
    if now < cutoff_time:
        print("✅ Before 2 PM cutoff - job will continue")
    else:
        print("🛑 After 2 PM cutoff - job would stop")
    
    print("-" * 50)

def show_timezone_dependencies():
    """
    Explain timezone dependencies
    """
    print("📋 TIMEZONE DEPENDENCIES")
    print("=" * 50)
    
    print("🔍 The daily_job.py script depends on:")
    print("1. Your machine's system time")
    print("2. IST (Indian Standard Time) timezone")
    print("3. pytz library for timezone handling")
    
    print("\n⚠️ Potential issues:")
    print("- If your machine time is wrong, job timing will be wrong")
    print("- If your machine is in a different timezone, it uses IST anyway")
    print("- If pytz is not installed, script will fail")
    
    print("\n✅ How to ensure correct timing:")
    print("1. Set your machine time to IST or ensure it's accurate")
    print("2. Install pytz: pip install pytz")
    print("3. Run this script to verify timezone settings")
    
    print("\n💡 Alternative: Use UTC and convert to IST")
    print("This would make it independent of your machine's timezone")

def test_timezone_conversion():
    """
    Test timezone conversion
    """
    print("🧪 TIMEZONE CONVERSION TEST")
    print("=" * 50)
    
    # Test different timezones
    timezones = [
        ("UTC", "UTC"),
        ("IST", "Asia/Kolkata"),
        ("EST", "America/New_York"),
        ("PST", "America/Los_Angeles"),
        ("GMT", "Europe/London"),
    ]
    
    for tz_name, tz_zone in timezones:
        try:
            tz = timezone(tz_zone)
            current_time = datetime.now(tz)
            print(f"🕐 {tz_name}: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
        except Exception as e:
            print(f"❌ {tz_name}: Error - {e}")
    
    print("-" * 50)

def main():
    """
    Main function
    """
    print("🚀 Timezone and Time Check")
    print("=" * 50)
    
    # Check timezone info
    time_matches = check_timezone_info()
    
    # Check daily job timing
    check_daily_job_timing()
    
    # Show dependencies
    show_timezone_dependencies()
    
    # Test timezone conversion
    test_timezone_conversion()
    
    print("\n" + "=" * 50)
    if time_matches:
        print("✅ Your machine time appears to be correctly set for IST")
        print("✅ The daily job should work correctly")
    else:
        print("⚠️ Your machine time differs from IST")
        print("💡 Consider setting your machine time to IST or ensure it's accurate")
    
    print("\n💡 To run the daily job:")
    print("python daily_job.py")

if __name__ == "__main__":
    main() 