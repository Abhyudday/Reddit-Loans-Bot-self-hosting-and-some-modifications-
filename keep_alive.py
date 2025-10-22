"""
Simple web server to keep Replit bot alive
This allows UptimeRobot to ping the bot and prevent it from sleeping
"""

from flask import Flask, jsonify
from threading import Thread
import logging

# Suppress Flask logs
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__)

@app.route('/')
def home():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'bot': 'Reddit Loans Bot',
        'message': 'Bot is running!'
    })

@app.route('/health')
def health():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'uptime': 'running'
    })

def run():
    """Run Flask server"""
    app.run(host='0.0.0.0', port=8080, debug=False)

def keep_alive():
    """Start the web server in a background thread"""
    t = Thread(target=run)
    t.daemon = True
    t.start()
    print("✅ Keep-alive server started on port 8080")
