"""
Telemetry Dashboard with Flask - Real-time visualization of telemetry data
Provides web-based UI for viewing client metrics and system statistics
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import json
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta
import socket
import struct

app = Flask(__name__)
CORS(app)

class DashboardServer:
    """Aggregates telemetry data for dashboard"""
    
    def __init__(self, udp_port=5000, web_port=8080):
        self.udp_port = udp_port
        self.web_port = web_port
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_socket.bind(('0.0.0.0', udp_port))
        
        # Store client data with time windows
        self.client_data = defaultdict(lambda: {
            'packets_received': 0,
            'packets_lost': 0,
            'last_sequence': -1,
            'metrics': deque(maxlen=100),  # Keep last 100 measurements
            'first_seen': time.time(),
            'last_seen': time.time(),
            'status': 'active'
        })
        
        self.stats_history = deque(maxlen=288)  # 24 hours at 5-min intervals
        self.running = False
        self.paused = False  # Pause flag
        self.pause_time = None  # When paused
        self.lock = threading.Lock()
        
    def process_packet(self, data, addr):
        """Process incoming telemetry packet"""
        # Skip processing if paused
        if self.paused:
            return
            
        try:
            client_id = f"{addr[0]}:{addr[1]}"
            
            if len(data) < 28:
                return
            
            sequence = struct.unpack('!I', data[0:4])[0]
            timestamp = struct.unpack('!d', data[4:12])[0]
            cpu = struct.unpack('!d', data[12:20])[0]
            memory = struct.unpack('!d', data[20:28])[0]
            
            with self.lock:
                client = self.client_data[client_id]
                client['last_seen'] = time.time()
                client['status'] = 'active'
                
                # Detect packet loss
                if client['last_sequence'] != -1:
                    expected_seq = client['last_sequence'] + 1
                    if sequence != expected_seq:
                        client['packets_lost'] += (sequence - expected_seq)
                
                client['last_sequence'] = sequence
                client['packets_received'] += 1
                
                # Store metrics
                client['metrics'].append({
                    'timestamp': timestamp,
                    'cpu': cpu,
                    'memory': memory,
                    'sequence': sequence
                })
        
        except Exception as e:
            print(f"Error processing packet from {addr}: {e}")
    
    def start(self):
        """Start the dashboard server"""
        self.running = True
        
        # UDP listener thread
        udp_thread = threading.Thread(target=self._udp_listener, daemon=True)
        udp_thread.start()
        
        # Stats aggregation thread
        stats_thread = threading.Thread(target=self._aggregate_stats, daemon=True)
        stats_thread.start()
        
        print(f"Dashboard Server started")
        print(f"  UDP Listener: 0.0.0.0:{self.udp_port}")
        print(f"  Web Dashboard: http://localhost:{self.web_port}")
    
    def _udp_listener(self):
        """Listen for UDP telemetry packets"""
        while self.running:
            try:
                data, addr = self.udp_socket.recvfrom(4096)
                self.process_packet(data, addr)
            except Exception as e:
                if self.running:
                    print(f"UDP listener error: {e}")
    
    def _aggregate_stats(self):
        """Aggregate statistics every 5 minutes"""
        while self.running:
            time.sleep(300)  # 5 minutes
            
            with self.lock:
                if not self.client_data:
                    continue
                
                total_packets = sum(c['packets_received'] for c in self.client_data.values())
                total_loss = sum(c['packets_lost'] for c in self.client_data.values())
                avg_cpu = sum(c['metrics'][-1]['cpu'] if c['metrics'] else 0 
                             for c in self.client_data.values()) / max(1, len(self.client_data))
                
                self.stats_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'total_packets': total_packets,
                    'total_loss': total_loss,
                    'avg_cpu': avg_cpu,
                    'active_clients': len(self.client_data)
                })
    
    def get_dashboard_data(self):
        """Get data for dashboard"""
        with self.lock:
            now = time.time()
            clients = []
            
            for client_id, data in self.client_data.items():
                last_metric = data['metrics'][-1] if data['metrics'] else None
                uptime = now - data['first_seen']
                
                loss_rate = 0
                total = data['packets_received'] + data['packets_lost']
                if total > 0:
                    loss_rate = (data['packets_lost'] / total) * 100
                
                clients.append({
                    'id': client_id,
                    'status': data['status'],
                    'packets_received': data['packets_received'],
                    'packets_lost': data['packets_lost'],
                    'loss_rate': f"{loss_rate:.2f}%",
                    'uptime_seconds': int(uptime),
                    'last_seen': datetime.fromtimestamp(data['last_seen']).isoformat(),
                    'current_cpu': last_metric['cpu'] if last_metric else 0,
                    'current_memory': last_metric['memory'] if last_metric else 0,
                })
            
            total_packets = sum(c['packets_received'] for c in clients)
            total_loss = sum(c['packets_lost'] for c in clients)
            overall_loss_rate = 0
            if total_packets + total_loss > 0:
                overall_loss_rate = (total_loss / (total_packets + total_loss)) * 100
            
            return {
                'clients': clients,
                'summary': {
                    'active_clients': len(clients),
                    'total_packets': total_packets,
                    'total_loss': total_loss,
                    'loss_rate': f"{overall_loss_rate:.2f}%",
                    'avg_cpu': f"{sum(c['current_cpu'] for c in clients) / max(1, len(clients)):.1f}%",
                    'avg_memory': f"{sum(c['current_memory'] for c in clients) / max(1, len(clients)):.1f}%"
                },
                'timestamp': datetime.now().isoformat()
            }

# Initialize dashboard
dashboard = None

def init_dashboard(udp_port=5000, web_port=8080):
    global dashboard
    dashboard = DashboardServer(udp_port, web_port)
    dashboard.start()

# Flask routes
@app.route('/')
def index():
    """Serve dashboard HTML"""
    return render_template('dashboard.html')

@app.route('/api/dashboard')
def api_dashboard():
    """Get current dashboard data"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    return jsonify(dashboard.get_dashboard_data())

@app.route('/api/clients')
def api_clients():
    """Get all clients"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    data = dashboard.get_dashboard_data()
    return jsonify(data['clients'])

@app.route('/api/client/<client_id>')
def api_client(client_id):
    """Get specific client details"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    with dashboard.lock:
        if client_id not in dashboard.client_data:
            return jsonify({'error': 'Client not found'}), 404
        
        client = dashboard.client_data[client_id]
        metrics = list(client['metrics'])
        
        return jsonify({
            'id': client_id,
            'packets_received': client['packets_received'],
            'packets_lost': client['packets_lost'],
            'status': client['status'],
            'metrics_history': metrics[-50:]  # Last 50 measurements
        })

@app.route('/api/stats-history')
def api_stats_history():
    """Get historical statistics"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    with dashboard.lock:
        return jsonify(list(dashboard.stats_history))

@app.route('/api/pause', methods=['POST'])
def api_pause():
    """Toggle pause/resume"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    with dashboard.lock:
        dashboard.paused = not dashboard.paused
        if dashboard.paused:
            dashboard.pause_time = time.time()
            status = "paused"
        else:
            dashboard.pause_time = None
            status = "resumed"
    
    return jsonify({
        'status': status,
        'paused': dashboard.paused,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/export/json')
def api_export_json():
    """Export dashboard data as JSON"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    data = dashboard.get_dashboard_data()
    
    from flask import make_response
    response = make_response(jsonify(data))
    response.headers['Content-Disposition'] = f'attachment; filename=telemetry_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    return response

@app.route('/api/export/csv')
def api_export_csv():
    """Export dashboard data as CSV"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    import csv
    import io
    
    data = dashboard.get_dashboard_data()
    
    # Create CSV
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Headers
    writer.writerow(['Client ID', 'Status', 'Packets Received', 'Packets Lost', 'Loss Rate', 'CPU (%)', 'Memory (%)', 'Uptime (s)'])
    
    # Rows
    for client in data['clients']:
        writer.writerow([
            client['id'],
            client['status'],
            client['packets_received'],
            client['packets_lost'],
            client['loss_rate'],
            f"{client['current_cpu']:.2f}",
            f"{client['current_memory']:.2f}",
            client['uptime_seconds']
        ])
    
    # Summary
    writer.writerow([])
    writer.writerow(['Summary'])
    writer.writerow(['Active Clients', data['summary']['active_clients']])
    writer.writerow(['Total Packets', data['summary']['total_packets']])
    writer.writerow(['Total Loss', data['summary']['total_loss']])
    writer.writerow(['Loss Rate', data['summary']['loss_rate']])
    writer.writerow(['Avg CPU', data['summary']['avg_cpu']])
    writer.writerow(['Avg Memory', data['summary']['avg_memory']])
    
    from flask import make_response
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = f'attachment; filename=telemetry_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
    response.headers['Content-type'] = 'text/csv'
    return response

@app.route('/api/status')
def api_status():
    """Get system status including pause state"""
    if not dashboard:
        return jsonify({'error': 'Dashboard not initialized'}), 500
    
    with dashboard.lock:
        return jsonify({
            'paused': dashboard.paused,
            'pause_time': dashboard.pause_time,
            'running': dashboard.running,
            'timestamp': datetime.now().isoformat()
        })

if __name__ == '__main__':
    init_dashboard(udp_port=5000, web_port=8080)
    app.run(host='0.0.0.0', port=8080, debug=False)
