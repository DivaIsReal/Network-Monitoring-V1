from src.database import Database
from datetime import datetime, timedelta
import requests

class NetworkAnalyzer:
    def __init__(self):
        self.db = Database()
        # Import config
        import sys
        sys.path.append('..')
        from config import (
            LATENCY_THRESHOLD, 
            PACKET_LOSS_THRESHOLD, 
            SPEED_THRESHOLD,
            TELEGRAM_BOT_TOKEN,
            TELEGRAM_CHAT_ID
        )
        self.latency_threshold = LATENCY_THRESHOLD
        self.packet_loss_threshold = PACKET_LOSS_THRESHOLD
        self.speed_threshold = SPEED_THRESHOLD
        self.telegram_token = TELEGRAM_BOT_TOKEN
        self.telegram_chat_id = TELEGRAM_CHAT_ID
        
    def analyze_ping_result(self, result):
        """Analisis hasil ping dan buat alert kalau perlu"""
        alerts = []
        
        target = result['target']
        latency = result['latency']
        packet_loss = result['packet_loss']
        status = result['status']
        
        # Check latency
        if latency and latency > self.latency_threshold:
            message = f"⚠️ High latency to {target}: {latency:.2f}ms (threshold: {self.latency_threshold}ms)"
            alerts.append({
                'type': 'high_latency',
                'message': message,
                'severity': 'warning'
            })
            print(f"   🔔 ALERT: {message}")
        
        # Check packet loss
        if packet_loss > self.packet_loss_threshold:
            message = f"⚠️ Packet loss to {target}: {packet_loss:.0f}% (threshold: {self.packet_loss_threshold}%)"
            alerts.append({
                'type': 'packet_loss',
                'message': message,
                'severity': 'warning'
            })
            print(f"   🔔 ALERT: {message}")
        
        # Check if down
        if status == 'DOWN':
            message = f"🚨 Target {target} is DOWN!"
            alerts.append({
                'type': 'target_down',
                'message': message,
                'severity': 'critical'
            })
            print(f"   🔔 ALERT: {message}")
        
        # Simpan alerts ke database
        for alert in alerts:
            self.db.save_alert(
                alert_type=alert['type'],
                message=alert['message'],
                severity=alert['severity']
            )
            
            # Kirim ke Telegram (kalau configured)
            self.send_telegram_alert(alert['message'])
        
        return alerts
    
    def analyze_speed_test(self, result):
        """Analisis hasil speed test"""
        if not result:
            return []
        
        alerts = []
        download = result['download']
        upload = result['upload']
        
        # Check download speed
        if download < self.speed_threshold:
            message = f"⚠️ Low download speed: {download:.2f} Mbps (threshold: {self.speed_threshold} Mbps)"
            alerts.append({
                'type': 'low_speed',
                'message': message,
                'severity': 'warning'
            })
            print(f"   🔔 ALERT: {message}")
            
            # Simpan alert
            self.db.save_alert(
                alert_type='low_speed',
                message=message,
                severity='warning'
            )
            
            # Kirim ke Telegram
            self.send_telegram_alert(message)
        
        return alerts
    
    def send_telegram_alert(self, message):
        """Kirim alert ke Telegram"""
        # Skip kalau token belum di-set
        if self.telegram_token == "YOUR_BOT_TOKEN_HERE":
            return
        
        try:
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                'chat_id': self.telegram_chat_id,
                'text': f"🖥️ Network Monitor Alert\n\n{message}",
                'parse_mode': 'HTML'
            }
            response = requests.post(url, data=data, timeout=10)
            
            if response.status_code == 200:
                print(f"   📱 Telegram alert sent!")
            else:
                print(f"   ❌ Failed to send Telegram alert: {response.text}")
                
        except Exception as e:
            print(f"   ❌ Telegram error: {e}")
    
    def get_statistics(self, hours=24):
        """Dapatkan statistik network dalam X jam terakhir"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Timestamp X jam yang lalu
        since = datetime.now() - timedelta(hours=hours)
        
        # Average latency per target
        cursor.execute('''
            SELECT target, 
                   AVG(latency) as avg_latency,
                   AVG(packet_loss) as avg_packet_loss,
                   COUNT(*) as total_tests
            FROM ping_results
            WHERE timestamp > ? AND latency IS NOT NULL
            GROUP BY target
        ''', (since,))
        
        ping_stats = cursor.fetchall()
        
        # Speed test stats
        cursor.execute('''
            SELECT AVG(download_speed) as avg_download,
                   AVG(upload_speed) as avg_upload,
                   MIN(download_speed) as min_download,
                   MAX(download_speed) as max_download
            FROM speed_tests
            WHERE timestamp > ?
        ''', (since,))
        
        speed_stats = cursor.fetchone()
        
        conn.close()
        
        return {
            'ping_stats': ping_stats,
            'speed_stats': speed_stats
        }

# Test analyzer
if __name__ == "__main__":
    analyzer = NetworkAnalyzer()
    
    # Test dengan dummy data
    test_result = {
        'target': 'Google DNS',
        'latency': 150,  # High latency untuk trigger alert
        'packet_loss': 10,  # High packet loss
        'status': 'SLOW'
    }
    
    analyzer.analyze_ping_result(test_result)