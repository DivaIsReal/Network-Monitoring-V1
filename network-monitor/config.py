# Network monitoring configuration

# Ping targets
PING_TARGETS = {
    'Google DNS': '8.8.8.8',
    'Cloudflare': '1.1.1.1',
    'OpenDNS': '208.67.222.222',
    # Tambahkan gateway router kamu kalau tau IP-nya
    # 'Router': '192.168.1.1'
}

# Monitoring intervals (in seconds)
PING_INTERVAL = 30  # Ping every 30 seconds
SPEED_TEST_INTERVAL = 900  # Speed test every 15 minutes (900 seconds)

# Alert thresholds
LATENCY_THRESHOLD = 100  # ms
PACKET_LOSS_THRESHOLD = 5  # percent
SPEED_THRESHOLD = 10  # Mbps (minimum acceptable speed)

# Telegram settings (optional - untuk nanti)
TELEGRAM_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID_HERE"

# Database
DATABASE_PATH = "data/network.db"

# Dashboard
DASHBOARD_PORT = 5000