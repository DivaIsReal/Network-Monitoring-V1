import schedule
import time
import threading
from datetime import datetime
from src.collector import NetworkCollector
from src.analyzer import NetworkAnalyzer
from src.dashboard import run_dashboard
from config import PING_INTERVAL, SPEED_TEST_INTERVAL

class NetworkMonitor:
    def __init__(self):
        self.collector = NetworkCollector()
        self.analyzer = NetworkAnalyzer()
        self.running = False
        
    def ping_job(self):
        """Job untuk ping monitoring"""
        print(f"\n{'='*60}")
        print(f"⏰ Scheduled Ping Job - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        try:
            # Jalankan ping ke semua target
            results = self.collector.ping_all_targets()
            
            # Analisis setiap hasil
            for result in results:
                self.analyzer.analyze_ping_result(result)
            
            print(f"✅ Ping job completed successfully")
            
        except Exception as e:
            print(f"❌ Error in ping job: {e}")
    
    def speed_test_job(self):
        """Job untuk speed test"""
        print(f"\n{'='*60}")
        print(f"⏰ Scheduled Speed Test Job - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        try:
            # Jalankan speed test
            result = self.collector.do_speed_test()
            
            # Analisis hasil
            if result:
                self.analyzer.analyze_speed_test(result)
            
            print(f"✅ Speed test job completed successfully")
            
        except Exception as e:
            print(f"❌ Error in speed test job: {e}")
    
    def run_scheduler(self):
        """Jalankan scheduler"""
        print(f"\n{'='*60}")
        print(f"🚀 Network Monitor Scheduler Started")
        print(f"{'='*60}")
        print(f"📍 Ping interval: {PING_INTERVAL} seconds")
        print(f"📍 Speed test interval: {SPEED_TEST_INTERVAL} seconds")
        print(f"{'='*60}\n")
        
        # Schedule ping job
        schedule.every(PING_INTERVAL).seconds.do(self.ping_job)
        
        # Schedule speed test job
        schedule.every(SPEED_TEST_INTERVAL).seconds.do(self.speed_test_job)
        
        # Jalankan job pertama kali langsung
        print("🔄 Running initial tests...")
        self.ping_job()
        # Uncomment untuk speed test awal (opsional, soalnya lama)
        # self.speed_test_job()
        
        # Loop scheduler
        self.running = True
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def start(self):
        """Start monitoring dengan dashboard"""
        print(f"\n{'#'*60}")
        print(f"#  NETWORK PERFORMANCE MONITOR")
        print(f"#  Starting all services...")
        print(f"{'#'*60}\n")
        
        # Start scheduler di thread terpisah
        scheduler_thread = threading.Thread(target=self.run_scheduler, daemon=True)
        scheduler_thread.start()
        
        # Start dashboard (blocking, jadi harus terakhir)
        print("\n🌐 Starting web dashboard...")
        run_dashboard(port=5000)
    
    def stop(self):
        """Stop monitoring"""
        print("\n\n⏹️  Stopping Network Monitor...")
        self.running = False

def main():
    """Main entry point"""
    monitor = NetworkMonitor()
    
    try:
        monitor.start()
    except KeyboardInterrupt:
        print("\n\n⚠️  Keyboard interrupt detected")
        monitor.stop()
        print("✅ Network Monitor stopped gracefully")

if __name__ == "__main__":
    main()