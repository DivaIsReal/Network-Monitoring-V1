import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import Database

def view_database():
    """Lihat isi database"""
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    print("\n" + "="*60)
    print("DATABASE OVERVIEW")
    print("="*60)
    
    # Ping results
    cursor.execute("SELECT COUNT(*) FROM ping_results")
    ping_count = cursor.fetchone()[0]
    print(f"\n📍 Ping Results: {ping_count} records")
    
    if ping_count > 0:
        cursor.execute("""
            SELECT target, COUNT(*) as count, 
                   AVG(latency) as avg_latency,
                   AVG(packet_loss) as avg_loss
            FROM ping_results
            GROUP BY target
        """)
        print("\n   Per Target:")
        for row in cursor.fetchall():
            print(f"   - {row[0]}: {row[1]} tests, avg latency: {row[2]:.2f}ms, avg loss: {row[3]:.2f}%")
    
    # Speed tests
    cursor.execute("SELECT COUNT(*) FROM speed_tests")
    speed_count = cursor.fetchone()[0]
    print(f"\n🚀 Speed Tests: {speed_count} records")
    
    if speed_count > 0:
        cursor.execute("""
            SELECT AVG(download_speed), AVG(upload_speed)
            FROM speed_tests
        """)
        row = cursor.fetchone()
        print(f"   Average Download: {row[0]:.2f} Mbps")
        print(f"   Average Upload: {row[1]:.2f} Mbps")
    
    # Alerts
    cursor.execute("SELECT COUNT(*) FROM alerts")
    alert_count = cursor.fetchone()[0]
    print(f"\n🔔 Alerts: {alert_count} records")
    
    if alert_count > 0:
        cursor.execute("""
            SELECT severity, COUNT(*) as count
            FROM alerts
            GROUP BY severity
        """)
        print("\n   By Severity:")
        for row in cursor.fetchall():
            print(f"   - {row[0]}: {row[1]} alerts")
    
    # Latest entries
    print("\n" + "="*60)
    print("LATEST ENTRIES")
    print("="*60)
    
    cursor.execute("""
        SELECT timestamp, target, latency, packet_loss, status
        FROM ping_results
        ORDER BY timestamp DESC
        LIMIT 5
    """)
    
    print("\n📍 Latest Pings:")
    for row in cursor.fetchall():
        print(f"   {row[0]} | {row[1]} | {row[2]:.2f}ms | Loss: {row[3]:.0f}% | {row[4]}")
    
    cursor.execute("""
        SELECT timestamp, alert_type, message
        FROM alerts
        ORDER BY timestamp DESC
        LIMIT 5
    """)
    
    alerts = cursor.fetchall()
    if alerts:
        print("\n🔔 Latest Alerts:")
        for row in alerts:
            print(f"   {row[0]} | {row[1]} | {row[2]}")
    
    print("\n" + "="*60 + "\n")
    
    conn.close()

if __name__ == "__main__":
    view_database()