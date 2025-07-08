from datetime import datetime, timedelta
from FindStocksET import job as find_stocks_et
from ShortlistStocks import job as shortlist_stocks
from GetEntry import job as get_entry
import time
import traceback

def job():
    try:
        print(f"\n🕐 Starting job at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
        print("1️⃣ Finding stocks...")
        find_stocks_et()
        
        print("\n2️⃣ Shortlisting stocks...")
        shortlist_stocks()
        
        print("\n3️⃣ Getting entry signals...")
        get_entry()
        
        print(f"\n✅ Job completed successfully at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ Error in job execution: {e}")
        print("📋 Full traceback:")
        traceback.print_exc()
        print("=" * 50)


if __name__ == "__main__":
    print("🚀 Starting Auto-Trader daily job...")
    print("⏰ Will run every 15 minutes")
    print("=" * 50)
    
    while True:
        try:
            job()
            print(f"⏳ Waiting 15 minutes before next iteration...")
            time.sleep(15 * 60)  # 15 minutes
        except KeyboardInterrupt:
            print("\n🛑 Stopping Auto-Trader (Ctrl+C pressed)")
            break
        except Exception as e:
            print(f"\n❌ Unexpected error in main loop: {e}")
            print("📋 Full traceback:")
            traceback.print_exc()
            print("⏳ Waiting 5 minutes before retrying...")
            time.sleep(5 * 60)  # Wait 5 minutes before retrying