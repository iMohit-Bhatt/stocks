from datetime import datetime, timedelta
from FindStocksET import job as find_stocks_et
from ShortlistStocks import job as shortlist_stocks
from GetEntry import job as get_entry
import time
import traceback
from pytz import timezone, utc

# Use UTC for calculations, then convert to IST for display
utc_tz = utc
ist_tz = timezone("Asia/Kolkata")

def get_ist_time():
    """
    Get current IST time using UTC as base
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    return ist_now

def wait_until_target_time(target_hour=9, target_minute=45):
    """
    Wait until the target time (9:45 AM IST by default)
    Uses UTC for calculations to be timezone-independent
    """
    # Get current UTC time
    utc_now = datetime.now(utc_tz)
    
    # Convert target time to UTC
    ist_target = utc_now.astimezone(ist_tz).replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
    utc_target = ist_target.astimezone(utc_tz)
    
    # If target time has already passed today, wait until tomorrow
    if utc_now >= utc_target:
        utc_target = utc_target + timedelta(days=1)
    
    wait_seconds = (utc_target - utc_now).total_seconds()
    
    # Display in IST for user
    ist_now = utc_now.astimezone(ist_tz)
    ist_target_display = utc_target.astimezone(ist_tz)
    
    print(f"⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target time (IST): {ist_target_display.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏳ Waiting {wait_seconds:.0f} seconds ({wait_seconds/60:.1f} minutes) until target time...")
    
    # Wait in smaller intervals to allow for graceful interruption
    while wait_seconds > 0:
        sleep_interval = min(60, wait_seconds)  # Check every minute or remaining time
        time.sleep(sleep_interval)
        wait_seconds -= sleep_interval
        
        # Show progress every 5 minutes
        if wait_seconds > 0 and int(wait_seconds) % 300 < 60:
            remaining_minutes = wait_seconds / 60
            print(f"⏳ Still waiting... {remaining_minutes:.1f} minutes remaining")
    
    final_ist_time = datetime.now(utc_tz).astimezone(ist_tz)
    print(f"✅ Reached target time: {final_ist_time.strftime('%Y-%m-%d %H:%M:%S')}")
    return True

def is_before_cutoff_time():
    """
    Check if current time is before 2 PM IST cutoff
    Uses UTC for calculations
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    ist_cutoff = ist_now.replace(hour=14, minute=0, second=0, microsecond=0)
    utc_cutoff = ist_cutoff.astimezone(utc_tz)
    
    return utc_now < utc_cutoff

def get_next_run_time():
    """
    Calculate the next run time (every 15 minutes) in UTC
    """
    utc_now = datetime.now(utc_tz)
    ist_now = utc_now.astimezone(ist_tz)
    
    # Round down to the nearest 15-minute interval in IST
    minutes = ist_now.minute
    rounded_minutes = (minutes // 15) * 15
    
    ist_next_run = ist_now.replace(minute=rounded_minutes, second=0, microsecond=0)
    
    # If we're already at a 15-minute mark, add 15 minutes
    if ist_next_run <= ist_now:
        ist_next_run = ist_next_run + timedelta(minutes=15)
    
    # Convert back to UTC
    utc_next_run = ist_next_run.astimezone(utc_tz)
    
    return utc_next_run

def wait_until_next_run():
    """
    Wait until the next 15-minute interval
    Uses UTC for calculations
    """
    utc_next_run = get_next_run_time()
    utc_now = datetime.now(utc_tz)
    wait_seconds = (utc_next_run - utc_now).total_seconds()
    
    if wait_seconds > 0:
        ist_now = utc_now.astimezone(ist_tz)
        ist_next_run = utc_next_run.astimezone(ist_tz)
        
        print(f"⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Next run time (IST): {ist_next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"⏳ Waiting {wait_seconds:.0f} seconds ({wait_seconds/60:.1f} minutes)...")
        
        # Wait in smaller intervals
        while wait_seconds > 0:
            sleep_interval = min(30, wait_seconds)  # Check every 30 seconds
            time.sleep(sleep_interval)
            wait_seconds -= sleep_interval
            
            # Show progress every 5 minutes
            if wait_seconds > 0 and int(wait_seconds) % 300 < 30:
                remaining_minutes = wait_seconds / 60
                print(f"⏳ Still waiting... {remaining_minutes:.1f} minutes remaining")
        
        final_ist_time = datetime.now(utc_tz).astimezone(ist_tz)
        print(f"✅ Reached run time: {final_ist_time.strftime('%Y-%m-%d %H:%M:%S')}")

def job():
    try:
        ist_now = get_ist_time()
        print(f"\n🕐 Starting job at {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
        print("1️⃣ Finding stocks...")
        find_stocks_et()
        
        print("\n2️⃣ Shortlisting stocks...")
        shortlist_stocks()
        
        print("\n3️⃣ Getting entry signals...")
        get_entry()
        
        ist_complete = get_ist_time()
        print(f"\n✅ Job completed successfully at {ist_complete.strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error in job execution: {e}")
        print("📋 Full traceback:")
        traceback.print_exc()
        print("=" * 50)

def run_daily_job():
    """
    Run the daily job at exactly 9:45 AM IST, then every 15 minutes until 2 PM IST
    Uses UTC for calculations to be timezone-independent
    """
    print("🚀 Starting Auto-Trader daily job (UTC-based)...")
    print("⏰ Will run at exactly 9:45 AM IST, then every 15 minutes until 2 PM IST")
    print("🌍 Uses UTC for calculations - independent of machine timezone")
    print("=" * 50)
    
    # Wait until 9:45 AM IST for the first run
    wait_until_target_time(9, 45)
    
    while True:
        try:
            # Check if we're past the cutoff time
            if not is_before_cutoff_time():
                ist_now = get_ist_time()
                print(f"\n⏰ Current time (IST): {ist_now.strftime('%Y-%m-%d %H:%M:%S')}")
                print("🛑 Reached 2 PM IST cutoff time. Stopping daily job.")
                print("💡 The job will resume tomorrow at 9:45 AM IST")
                break
            
            # Run the job
            job()
            
            # Check if we're still before cutoff time
            if not is_before_cutoff_time():
                print("🛑 Reached 2 PM IST cutoff time. Stopping daily job.")
                break
            
            print(f"⏳ Job completed. Waiting for next 15-minute interval...")
            print("💡 Press Ctrl+C to stop the script")
            
            # Wait until next 15-minute interval
            wait_until_next_run()
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping Auto-Trader (Ctrl+C pressed)")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error in main loop: {e}")
            print("📋 Full traceback:")
            traceback.print_exc()
            print("⏳ Waiting 5 minutes before retrying...")
            time.sleep(5 * 60)  # Wait 5 minutes before retrying

if __name__ == "__main__":
    run_daily_job() 