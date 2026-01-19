import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import Database

def clean_database():
    """Hapus semua data dari database"""
    db = Database()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    print("🗑️  Cleaning database...")
    
    cursor.execute("DELETE FROM ping_results")
    cursor.execute("DELETE FROM speed_tests")
    cursor.execute("DELETE FROM snmp_data")
    cursor.execute("DELETE FROM alerts")
    
    conn.commit()
    
    # Get counts
    cursor.execute("SELECT COUNT(*) FROM ping_results")
    ping_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM speed_tests")
    speed_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM alerts")
    alert_count = cursor.fetchone()[0]
    
    conn.close()
    
    print(f"✅ Database cleaned!")
    print(f"   Ping results: {ping_count}")
    print(f"   Speed tests: {speed_count}")
    print(f"   Alerts: {alert_count}")

if __name__ == "__main__":
    confirm = input("⚠️  This will delete ALL data. Continue? (yes/no): ")
    if confirm.lower() == 'yes':
        clean_database()
    else:
        print("❌ Cancelled")