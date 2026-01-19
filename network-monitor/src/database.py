import sqlite3
from datetime import datetime
import os

class Database:
    def __init__(self, db_path='data/network.db'):
        self.db_path = db_path
        # Buat folder data kalau belum ada
        os.makedirs('data', exist_ok=True)
        self.init_database()
    
    def get_connection(self):
        """Buat koneksi ke database"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Buat tabel kalau belum ada"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabel untuk ping results
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ping_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                target TEXT NOT NULL,
                latency REAL,
                packet_loss REAL,
                status TEXT
            )
        ''')
        
        # Tabel untuk speed tests
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS speed_tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                download_speed REAL,
                upload_speed REAL,
                ping REAL
            )
        ''')
        
        # Tabel untuk SNMP data
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS snmp_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                device TEXT,
                metric_name TEXT,
                metric_value TEXT
            )
        ''')
        
        # Tabel untuk alerts
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT,
                message TEXT,
                severity TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ Database initialized successfully!")
    
    def save_ping_result(self, target, latency, packet_loss, status):
        """Simpan hasil ping"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO ping_results (target, latency, packet_loss, status)
            VALUES (?, ?, ?, ?)
        ''', (target, latency, packet_loss, status))
        conn.commit()
        conn.close()
    
    def save_speed_test(self, download, upload, ping):
        """Simpan hasil speed test"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO speed_tests (download_speed, upload_speed, ping)
            VALUES (?, ?, ?)
        ''', (download, upload, ping))
        conn.commit()
        conn.close()
    
    def save_alert(self, alert_type, message, severity='warning'):
        """Simpan alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO alerts (alert_type, message, severity)
            VALUES (?, ?, ?)
        ''', (alert_type, message, severity))
        conn.commit()
        conn.close()
    
    def get_recent_pings(self, limit=100):
        """Ambil ping results terbaru"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM ping_results 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_recent_speed_tests(self, limit=20):
        """Ambil speed test results terbaru"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM speed_tests 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        results = cursor.fetchall()
        conn.close()
        return results

# Test database
if __name__ == "__main__":
    db = Database()
    print("Database setup complete!")