from flask import Flask, render_template, jsonify
from src.database import Database
from datetime import datetime, timedelta
import json

app = Flask(__name__, template_folder='../templates', static_folder='../static')
db = Database()

@app.route('/')
def index():
    """Halaman utama dashboard"""
    return render_template('index.html')

@app.route('/api/current-status')
def current_status():
    """API untuk status saat ini"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Ambil ping results terbaru per target
    cursor.execute('''
        SELECT target, latency, packet_loss, status, timestamp
        FROM ping_results
        WHERE id IN (
            SELECT MAX(id)
            FROM ping_results
            GROUP BY target
        )
        ORDER BY timestamp DESC
    ''')
    
    ping_results = []
    for row in cursor.fetchall():
        ping_results.append({
            'target': row[0],
            'latency': row[1],
            'packet_loss': row[2],
            'status': row[3],
            'timestamp': row[4]
        })
    
    # Ambil speed test terakhir
    cursor.execute('''
        SELECT download_speed, upload_speed, ping, timestamp
        FROM speed_tests
        ORDER BY timestamp DESC
        LIMIT 1
    ''')
    
    speed_row = cursor.fetchone()
    speed_result = None
    if speed_row:
        speed_result = {
            'download': speed_row[0],
            'upload': speed_row[1],
            'ping': speed_row[2],
            'timestamp': speed_row[3]
        }
    
    conn.close()
    
    return jsonify({
        'ping_results': ping_results,
        'speed_result': speed_result
    })

@app.route('/api/ping-history/<target>')
def ping_history(target):
    """API untuk history ping per target"""
    hours = 24  # Last 24 hours
    
    conn = db.get_connection()
    cursor = conn.cursor()
    
    since = datetime.now() - timedelta(hours=hours)
    
    cursor.execute('''
        SELECT timestamp, latency, packet_loss
        FROM ping_results
        WHERE target = ? AND timestamp > ?
        ORDER BY timestamp ASC
    ''', (target, since))
    
    data = []
    for row in cursor.fetchall():
        data.append({
            'timestamp': row[0],
            'latency': row[1],
            'packet_loss': row[2]
        })
    
    conn.close()
    
    return jsonify(data)

@app.route('/api/speed-history')
def speed_history():
    """API untuk history speed test"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Last 20 speed tests
    cursor.execute('''
        SELECT timestamp, download_speed, upload_speed, ping
        FROM speed_tests
        ORDER BY timestamp DESC
        LIMIT 20
    ''')
    
    data = []
    for row in cursor.fetchall():
        data.append({
            'timestamp': row[0],
            'download': row[1],
            'upload': row[2],
            'ping': row[3]
        })
    
    conn.close()
    
    # Reverse agar chronological
    data.reverse()
    
    return jsonify(data)

@app.route('/api/alerts')
def get_alerts():
    """API untuk recent alerts"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Last 50 alerts
    cursor.execute('''
        SELECT timestamp, alert_type, message, severity
        FROM alerts
        ORDER BY timestamp DESC
        LIMIT 50
    ''')
    
    alerts = []
    for row in cursor.fetchall():
        alerts.append({
            'timestamp': row[0],
            'type': row[1],
            'message': row[2],
            'severity': row[3]
        })
    
    conn.close()
    
    return jsonify(alerts)

@app.route('/api/statistics')
def statistics():
    """API untuk statistik"""
    conn = db.get_connection()
    cursor = conn.cursor()
    
    # Total tests
    cursor.execute('SELECT COUNT(*) FROM ping_results')
    total_pings = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM speed_tests')
    total_speed_tests = cursor.fetchone()[0]
    
    # Average latency (24h)
    since = datetime.now() - timedelta(hours=24)
    cursor.execute('''
        SELECT AVG(latency)
        FROM ping_results
        WHERE timestamp > ? AND latency IS NOT NULL
    ''', (since,))
    avg_latency = cursor.fetchone()[0]
    
    # Average speeds (24h)
    cursor.execute('''
        SELECT AVG(download_speed), AVG(upload_speed)
        FROM speed_tests
        WHERE timestamp > ?
    ''', (since,))
    speed_row = cursor.fetchone()
    avg_download = speed_row[0] if speed_row[0] else 0
    avg_upload = speed_row[1] if speed_row[1] else 0
    
    # Total alerts
    cursor.execute('SELECT COUNT(*) FROM alerts WHERE timestamp > ?', (since,))
    total_alerts = cursor.fetchone()[0]
    
    conn.close()
    
    return jsonify({
        'total_pings': total_pings,
        'total_speed_tests': total_speed_tests,
        'avg_latency': round(avg_latency, 2) if avg_latency else 0,
        'avg_download': round(avg_download, 2),
        'avg_upload': round(avg_upload, 2),
        'total_alerts_24h': total_alerts
    })

def run_dashboard(port=5000):
    """Jalankan dashboard"""
    print(f"\n{'='*50}")
    print(f"🌐 Dashboard running at http://localhost:{port}")
    print(f"{'='*50}\n")
    app.run(host='0.0.0.0', port=port, debug=True, use_reloader=False)

if __name__ == "__main__":
    run_dashboard()