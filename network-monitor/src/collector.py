from ping3 import ping
import speedtest
import time
from datetime import datetime
from src.database import Database

class NetworkCollector:
    def __init__(self):
        self.db = Database()
        # Target yang mau di-ping
        self.ping_targets = {
            'Google DNS': '8.8.8.8',
            'Cloudflare': '1.1.1.1',
            'OpenDNS': '208.67.222.222'
        }
    
    def do_ping(self, target_name, target_ip, count=4):
        """Ping ke target dan return hasilnya"""
        print(f"🔍 Pinging {target_name} ({target_ip})...")
        
        latencies = []
        packet_loss = 0
        
        for i in range(count):
            try:
                result = ping(target_ip, timeout=2)
                if result is not None:
                    # Convert to milliseconds
                    latencies.append(result * 1000)
                else:
                    packet_loss += 1
            except Exception as e:
                print(f"   ❌ Error: {e}")
                packet_loss += 1
            
            time.sleep(0.5)  # Jeda antar ping
        
        # Hitung average latency
        if latencies:
            avg_latency = sum(latencies) / len(latencies)
            status = 'OK' if avg_latency < 100 else 'SLOW'
        else:
            avg_latency = None
            status = 'DOWN'
        
        # Hitung packet loss percentage
        packet_loss_pct = (packet_loss / count) * 100
        
        # Tampilkan hasil
        if avg_latency:
            print(f"   ✅ Latency: {avg_latency:.2f}ms | Packet Loss: {packet_loss_pct:.0f}%")
        else:
            print(f"   ❌ Target unreachable | Packet Loss: {packet_loss_pct:.0f}%")
        
        # Simpan ke database
        self.db.save_ping_result(
            target=target_name,
            latency=avg_latency,
            packet_loss=packet_loss_pct,
            status=status
        )
        
        return {
            'target': target_name,
            'latency': avg_latency,
            'packet_loss': packet_loss_pct,
            'status': status
        }
    
    def ping_all_targets(self):
        """Ping semua target"""
        print(f"\n{'='*50}")
        print(f"🚀 Starting ping tests - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*50}")
        
        results = []
        for name, ip in self.ping_targets.items():
            result = self.do_ping(name, ip)
            results.append(result)
        
        return results
    
    def do_speed_test(self):
        """Jalankan speed test"""
        print(f"\n{'='*50}")
        print(f"📊 Running speed test...")
        print(f"{'='*50}")
        
        try:
            st = speedtest.Speedtest()
            st.get_best_server()
            
            # Download speed
            print("   ⬇️  Testing download speed...")
            download = st.download() / 1_000_000  # Convert to Mbps
            
            # Upload speed
            print("   ⬆️  Testing upload speed...")
            upload = st.upload() / 1_000_000  # Convert to Mbps
            
            # Ping
            ping_ms = st.results.ping
            
            print(f"   ✅ Download: {download:.2f} Mbps")
            print(f"   ✅ Upload: {upload:.2f} Mbps")
            print(f"   ✅ Ping: {ping_ms:.2f} ms")
            
            # Simpan ke database
            self.db.save_speed_test(download, upload, ping_ms)
            
            return {
                'download': download,
                'upload': upload,
                'ping': ping_ms
            }
            
        except Exception as e:
            print(f"   ❌ Speed test failed: {e}")
            return None

# Test collector
if __name__ == "__main__":
    collector = NetworkCollector()
    
    # Test ping
    collector.ping_all_targets()
    
    # Test speed test (comment kalau mau skip, soalnya lama)
    # collector.do_speed_test()