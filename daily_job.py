from datetime import datetime, timedelta
from FindStocksET import job as find_stocks_et
from ShortlistStocks import job as shortlist_stocks
from GetEntry import job as get_entry
import time
import traceback
from pytz import timezone

# Set timezone to IST
tz = timezone("Asia/Kolkata")

def wait_until_target_time(target_hour=9, target_minute=45):
    """
    Wait until the target time (9:45 AM by default)
    Returns the time waited in seconds
    """
    now = datetime.now(tz)
    target_time = now.replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
    
    # If target time has already passed today, wait until tomorrow
    if now >= target_time:
        target_time = target_time + timedelta(days=1)
    
    wait_seconds = (target_time - now).total_seconds()
    
    print(f"⏰ Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🎯 Target time: {target_time.strftime('%Y-%m-%d %H:%M:%S')}")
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
    
    print(f"✅ Reached target time: {datetime.now(tz).strftime('%Y-%m-%d %H:%M:%S')}")
    return True

def is_before_cutoff_time():
    """
    Check if current time is before 2 PM cutoff
    """
    now = datetime.now(tz)
    cutoff_time = now.replace(hour=14, minute=0, second=0, microsecond=0)
    return now < cutoff_time

def get_next_run_time():
    """
    Calculate the next run time (every 15 minutes)
    """
    now = datetime.now(tz)
    
    # Round down to the nearest 15-minute interval
    minutes = now.minute
    rounded_minutes = (minutes // 15) * 15
    
    next_run = now.replace(minute=rounded_minutes, second=0, microsecond=0)
    
    # If we're already at a 15-minute mark, add 15 minutes
    if next_run <= now:
        next_run = next_run + timedelta(minutes=15)
    
    return next_run

def wait_until_next_run():
    """
    Wait until the next 15-minute interval
    """
    next_run = get_next_run_time()
    now = datetime.now(tz)
    wait_seconds = (next_run - now).total_seconds()
    
    if wait_seconds > 0:
        print(f"⏰ Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🎯 Next run time: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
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
        
        print(f"✅ Reached run time: {datetime.now(tz).strftime('%Y-%m-%d %H:%M:%S')}")

def job():
    try:
        print(f"\n🕐 Starting job at {datetime.now(tz).strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
        print("1️⃣ Finding stocks...")
        find_stocks_et()
        
        print("\n2️⃣ Shortlisting stocks...")
        shortlist_stocks()
        
        print("\n3️⃣ Getting entry signals...")
        get_entry()
        
        print(f"\n✅ Job completed successfully at {datetime.now(tz).strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error in job execution: {e}")
        print("📋 Full traceback:")
        traceback.print_exc()
        print("=" * 50)

def run_daily_job():
    """
    Run the daily job at exactly 9:45 AM, then every 15 minutes until 2 PM
    """
    print("🚀 Starting Auto-Trader daily job...")
    print("⏰ Will run at exactly 9:45 AM, then every 15 minutes until 2 PM")
    print("=" * 50)
    
    # Wait until 9:45 AM for the first run
    wait_until_target_time(9, 45)
    
    while True:
        try:
            # Check if we're past the cutoff time
            if not is_before_cutoff_time():
                now = datetime.now(tz)
                print(f"\n⏰ Current time: {now.strftime('%Y-%m-%d %H:%M:%S')}")
                print("🛑 Reached 2 PM cutoff time. Stopping daily job.")
                print("💡 The job will resume tomorrow at 9:45 AM")
                break
            
            # Run the job
            job()
            
            # Check if we're still before cutoff time
            if not is_before_cutoff_time():
                print("🛑 Reached 2 PM cutoff time. Stopping daily job.")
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