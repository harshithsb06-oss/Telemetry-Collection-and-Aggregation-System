# Dashboard Quick Start Guide

## Overview

The telemetry system now includes a **real-time web-based dashboard** that displays:

- ✓ Active client connections
- ✓ Real-time CPU and memory metrics
- ✓ Packet loss statistics
- ✓ System performance charts
- ✓ Client-specific metrics history
- ✓ Live throughput monitoring

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Or verify setup:
```bash
python setup.py
```

### 2. Start Services

**Terminal 1 - Start Dashboard Server:**
```bash
python dashboard_server.py
```

Expected output:
```
 * Running on http://0.0.0.0:8080
Dashboard Server started
  UDP Listener: 0.0.0.0:5000
  Web Dashboard: http://localhost:8080
```

**Terminal 2 - Start Client(s):**
```bash
python telemetry_client.py --server localhost --id client_1 --rate 100
```

### 3. Open Dashboard

Open your browser and navigate to:
```
http://localhost:8080
```

## Dashboard Features

### Summary Cards (Top)
Real-time overview of the entire system:
- **Active Clients**: Number of connected clients
- **Total Packets**: Cumulative packets received
- **Packet Loss Rate**: Percentage of lost packets
- **Avg CPU Usage**: Average CPU across all clients
- **Avg Memory Usage**: Average memory across all clients
- **Last Update**: Timestamp of last data refresh

### Connected Clients Panel (Left)
Lists all connected clients with:
- **Status Indicator**: Green = active, Gray = inactive
- **Packet Count**: Packets successfully received
- **Loss Rate**: Percentage of packets lost
- **CPU/Memory**: Current resource usage

Click on any client to view detailed metrics history.

### System Performance Chart (Right)
Bar chart showing:
- Blue bars = CPU usage per client
- Purple bars = Memory usage per client

Updates in real-time as clients send data.

### Metrics Over Time (Bottom)
Line chart showing:
- CPU usage trends for selected client
- Memory usage trends for selected client
- Historical data (last 50 measurements)

Click any client to update this chart.

## API Endpoints

The dashboard provides REST API endpoints for integration:

### Get Dashboard Summary
```bash
curl http://localhost:8080/api/dashboard
```

Response:
```json
{
  "clients": [
    {
      "id": "127.0.0.1:50000",
      "status": "active",
      "packets_received": 1000,
      "packets_lost": 0,
      "loss_rate": "0.00%",
      "uptime_seconds": 10,
      "current_cpu": 45.2,
      "current_memory": 62.1
    }
  ],
  "summary": {
    "active_clients": 1,
    "total_packets": 1000,
    "total_loss": 0,
    "loss_rate": "0.00%",
    "avg_cpu": "45.2%",
    "avg_memory": "62.1%"
  },
  "timestamp": "2024-02-16T12:00:00.000000"
}
```

### Get All Clients
```bash
curl http://localhost:8080/api/clients
```

### Get Specific Client Details
```bash
curl http://localhost:8080/api/client/127.0.0.1:50000
```

Response:
```json
{
  "id": "127.0.0.1:50000",
  "packets_received": 1000,
  "packets_lost": 0,
  "status": "active",
  "metrics_history": [
    {
      "timestamp": 1708100400.123,
      "cpu": 45.2,
      "memory": 62.1,
      "sequence": 0
    },
    ...
  ]
}
```

### Get Historical Statistics
```bash
curl http://localhost:8080/api/stats-history
```

## Advanced Usage

### Multiple Clients Test

**Terminal 1 - Dashboard:**
```bash
python dashboard_server.py
```

**Terminal 2 - Client 1:**
```bash
python telemetry_client.py --id client_1 --rate 100
```

**Terminal 3 - Client 2:**
```bash
python telemetry_client.py --id client_2 --rate 150 --loss 2
```

**Terminal 4 - Client 3:**
```bash
python telemetry_client.py --id client_3 --rate 200 --loss 5
```

Then open: `http://localhost:8080`

Watch the dashboard update in real-time!

### Scalability Test with Dashboard

```bash
# In one terminal
python dashboard_server.py

# In another terminal
python scalability_tester.py --clients 10 --rate 500 --duration 60
```

Watch the dashboard handle 10+ clients at 5000 pps total throughput!

### Performance Evaluation

```bash
# Run comprehensive test suite
python performance_evaluator.py --test all

# View results in dashboard (server continues to run)
# Results saved to performance_results.json
```

## Configuration

### Changed Server Port

Edit `dashboard_server.py`:
```python
init_dashboard(udp_port=5001, web_port=8081)
```

Then update clients:
```bash
python telemetry_client.py --server localhost --port 5001
```

### Changed Refresh Rate

Edit dashboard HTML or use JavaScript console:
```javascript
// Change refresh interval (default 2000ms)
clearInterval(refreshInterval);
refreshInterval = setInterval(updateDashboard, 5000);  // 5 seconds
```

## Troubleshooting

### Dashboard Not Loading

1. Check if server is running
   ```bash
   curl http://localhost:8080
   ```

2. Check port availability
   ```bash
   netstat -an | grep 8080
   ```
   or on Windows:
   ```
   netstat -ano | findstr :8080
   ```

3. Check Flask is installed
   ```bash
   python -c "import flask; print(flask.__version__)"
   ```

### No Clients Showing

1. Verify clients can reach server
   ```bash
   ping localhost
   ```

2. Check UDP port is open
   ```bash
   netstat -an | grep 5000
   ```

3. Start a test client
   ```bash
   python telemetry_client.py --server 127.0.0.1
   ```

### High Latency or Lag

1. Reduce client packet rate
   ```bash
   python telemetry_client.py --rate 50  # Instead of 100
   ```

2. Reduce dashboard refresh rate
   - Edit HTML file
   - Change `setInterval(updateDashboard, 2000)` to higher value

3. Check system resources
   ```bash
   python setup.py  # Verify hardware
   ```

## Performance Tips

### For High-Throughput Scenarios

1. Run server on dedicated machine
2. Use local network interfaces
3. Increase UDP buffer sizes
4. Disable unnecessary logging

### For Many Clients

1. Keep only recent metrics in memory (already limited to 100 per client)
2. Aggregate statistics rather than store all packets
3. Use remote dashboard (separate machine from server)

### For Long-Running Systems

1. Monitor memory usage (should stay stable)
2. Stats aggregation runs every 5 minutes
3. Historical data kept for 24 hours (288 5-min intervals)

## Exporting Data

### Export to CSV

Use the results analyzer:
```bash
python results_analyzer.py --export-csv results.csv
```

### Export via API

```python
import requests
import json

response = requests.get('http://localhost:8080/api/dashboard')
data = response.json()

with open('dashboard_snapshot.json', 'w') as f:
    json.dump(data, f, indent=2)
```

## Integration Examples

### With Grafana

1. Install Grafana plugin for JSON endpoint
2. Add data source: `http://localhost:8080/api/dashboard`
3. Create dashboard visualizations

### With Custom Analytics

```python
import requests
import pandas as pd

# Fetch data
response = requests.get('http://localhost:8080/api/clients')
clients = response.json()

# Convert to DataFrame
df = pd.DataFrame(clients)

# Analyze
print(df.describe())
```

### With Slack Bot

```python
import requests
from slack_sdk import WebClient

client = WebClient(token="xoxb-your-token")

response = requests.get('http://localhost:8080/api/dashboard')
data = response.json()

summary = data['summary']
message = f"""
*Telemetry System Status*
Active Clients: {summary['active_clients']}
Total Packets: {summary['total_packets']}
Loss Rate: {summary['loss_rate']}
Avg CPU: {summary['avg_cpu']}
"""

client.chat_postMessage(channel="#monitoring", text=message)
```

## Next Steps

1. ✓ **Run the dashboard** - `python dashboard_server.py`
2. ✓ **Start clients** - `python telemetry_client.py`
3. ✓ **Open in browser** - `http://localhost:8080`
4. ✓ **Monitor metrics** - Watch real-time data flow
5. Integrate with other systems (Grafana, Wazuh, etc.)

## Support

- Check `README.md` for system overview
- Check `WAZUH_ANALYSIS.md` for Wazuh integration
- Check `results_analyzer.py -h` for data analysis
- Check Flask/Chart.js documentation for customization

---

**Happy Monitoring! 📊**
