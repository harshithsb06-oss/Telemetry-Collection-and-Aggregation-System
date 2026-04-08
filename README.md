# Telemetry Collection and Aggregation System

A distributed UDP-based telemetry system with a central server and multiple clients continuously sending telemetry data. Includes sequence tracking, loss statistics, data aggregation, scalability testing, performance evaluation, and **real-time web dashboard**.

## Features

- **Central UDP Server**: High-rate packet ingestion with multi-threaded processing
- **Multiple Distributed Clients**: Simulate telemetry sources sending data continuously
- **Web Dashboard**: Real-time visualization with Flask web UI
  - Live client monitoring
  - Performance charts and graphs
  - Packet loss statistics
  - CPU and memory metrics
  - Click-and-view detailed client history
- **Sequence Tracking**: Monitor packet sequences from each client
- **Loss Detection**: Detect and track packet loss with detailed statistics
- **Data Aggregation**: Aggregate telemetry metrics with min/max/avg calculations
- **Secure UDP Option**: DTLS support for encrypted telemetry transport
- **Real-time Monitoring**: Live statistics printed at fixed intervals
- **Scalability Testing**: Test system with varying numbers of clients
- **Performance Evaluation**: Comprehensive performance benchmarking
- **Configurable**: Packet rates, loss simulation, and more

## System Architecture

```
┌─────────────────────────────────────────────────┐
│          Telemetry Server (UDP Port 5000)       │
│  - Listens for incoming packets from clients    │
│  - Tracks sequence numbers and detects loss     │
│  - Aggregates statistics per client             │
│  - Real-time monitoring and statistics          │
└──────────────┬──────────────────────────────────┘
               │
    ┌──────────┼──────────┬──────────┐
    │          │          │          │
┌───▼──┐   ┌───▼──┐   ┌───▼──┐   ┌───▼──┐
│Client│   │Client│   │Client│   │Client│
│  1   │   │  2   │   │  3   │   │  N   │
│(UDP) │   │(UDP) │   │(UDP) │   │(UDP) │
└──────┘   └──────┘   └──────┘   └──────┘
```

## Files

- `telemetry_server.py` - Central server for collecting and aggregating telemetry
- `telemetry_client.py` - Client that sends telemetry data to server
- `dashboard_server.py` - Flask web server with real-time dashboard
- `scalability_tester.py` - Automated testing tool for scalability evaluation
- `performance_evaluator.py` - Comprehensive performance testing and benchmarking
- `results_analyzer.py` - Analyze and export performance test results
- `DASHBOARD_GUIDE.md` - Complete dashboard usage guide
- `WAZUH_ANALYSIS.md` - Wazuh integration analysis and recommendations
- `requirements.txt` - Python dependencies

## Installation

```bash
pip install -r requirements.txt
```

DTLS dependencies are optional and environment-specific. Base installation intentionally excludes DTLS packages to avoid pip failures on unsupported Python versions/platforms.

## Usage

### 1. Start the Server

```bash
python telemetry_server.py
```

DTLS mode:

```bash
python telemetry_server.py --dtls --certfile certs/server-cert.pem --keyfile certs/server-key.pem
```

Output:
```
Telemetry Server started on 0.0.0.0:5000

======================================================================
Telemetry Server Statistics (Elapsed: 5.0s)
======================================================================

Client: 127.0.0.1:50000
  Packets Received: 500
  Packets Lost: 0
  Loss Rate: 0.00%
  Throughput: 100.00 pps
  Last Sequence: 499

Overall Statistics:
  Total Packets: 500
  Total Loss: 0
  Loss Rate: 0.00%
  Active Clients: 1
```

### 2. Start the Dashboard (Optional)

For real-time web-based visualization, start the dashboard in another terminal:

```bash
python dashboard_server.py
```

Output:
```
Dashboard Server started
  UDP Listener: 0.0.0.0:5000
  Web Dashboard: http://localhost:8080
  * Running on http://0.0.0.0:8080
```

Then open your browser and visit: **http://localhost:8080**

The dashboard displays:
- Live client connections and status
- Real-time CPU and memory metrics
- Packet loss statistics
- Performance charts
- Detailed client history

See [DASHBOARD_GUIDE.md](DASHBOARD_GUIDE.md) for complete dashboard documentation.

### 3. Start Individual Clients

In separate terminals, start one or more clients:

```bash
# Client 1 - 100 pps
python telemetry_client.py --server 127.0.0.1 --port 5000 --id client_1 --rate 100

# Client 2 - 50 pps with 5% simulated loss
python telemetry_client.py --server 127.0.0.1 --id client_2 --rate 50 --loss 5

# Client 3 - 200 pps
python telemetry_client.py --server 127.0.0.1 --id client_3 --rate 200

# DTLS client (requires a compatible DTLS backend in your Python environment)
python telemetry_client.py --server 127.0.0.1 --port 5000 --dtls --cafile certs/ca-cert.pem
```

#### Client Options

```
--server HOST     Server hostname or IP (default: localhost)
--port PORT       Server UDP port (default: 5000)
--id CLIENT_ID    Unique client identifier (default: client_1)
--rate RATE       Packets per second (default: 100)
--loss LOSS%      Simulated packet loss 0-100% (default: 0)
--dtls           Use DTLS instead of plain UDP
--cafile FILE    CA certificate file for server certificate validation
--insecure       Disable DTLS certificate validation (testing only)
```

### 4. Scalability Testing

Scalability test is configured to run with exactly 2 clients:

```bash
python scalability_tester.py --clients 2 --rate 100 --duration 60
```

#### Scalability Tester Options

```
--server HOST       Server hostname (default: 127.0.0.1)
--port PORT         Server UDP port (default: 5000)
--clients N         Number of clients (fixed to 2 in this scenario)
--rate PPS          Packets per second per client (default: 100)
--dtls              Use DTLS for secure communication
```

### 5. Performance Evaluation

Run comprehensive performance tests:

```bash
# Single test: 10 clients @ 100 pps for 30 seconds
python performance_evaluator.py --test single --clients 10 --rate 100

# Stress test: Incrementally increase load up to 50 clients
python performance_evaluator.py --test stress

# Throughput test: Test different packet rates (10, 50, 100, 500, 1000 pps)
python performance_evaluator.py --test throughput

# Loss tolerance: Test with packet loss (0%, 1%, 5%, 10%, 25%)
python performance_evaluator.py --test loss

# All tests combined
python performance_evaluator.py --test all
```

Results are saved to `performance_results.json`.

## Quick Start Examples

### Example 1: Basic Setup with Dashboard (Recommended)
```bash
# Terminal 1
python dashboard_server.py

# Terminal 2
python telemetry_client.py --id client_1 --rate 100

# Then open: http://localhost:8080
```

### Example 2: Multiple Clients with Dashboard
```bash
# Terminal 1
python dashboard_server.py

# Terminal 2
python telemetry_client.py --id client_1 --rate 100

# Terminal 3
python telemetry_client.py --id client_2 --rate 150

# Terminal 4
python telemetry_client.py --id client_3 --rate 200

# Open: http://localhost:8080 to see all 3 clients
```

### Example 3: Scalability Test
```bash
# Terminal 1
python dashboard_server.py

# Terminal 2
python scalability_tester.py --clients 50 --rate 100 --duration 60

# Dashboard updates in real-time
```

## Wazuh Integration

Interested in security monitoring with Wazuh? See [WAZUH_ANALYSIS.md](WAZUH_ANALYSIS.md) for:
- Pros and cons of Wazuh for this use case
- Hybrid architecture recommendations
- Step-by-step integration guide
- Cost comparison

**Recommendation**: Use your system without Wazuh for metrics, add Wazuh only if you need security/compliance monitoring.

## Packet Format

UDP packets are 28 bytes structured as:

```
[Sequence (4 bytes)]  [Timestamp (8 bytes)]  [Value1 (8 bytes)]  [Value2 (8 bytes)]
```

- **Sequence**: 32-bit unsigned integer incrementing with each packet
- **Timestamp**: 64-bit double precision float (current time)
- **Value1**: 64-bit double precision float (simulated CPU usage %)
- **Value2**: 64-bit double precision float (simulated Memory usage %)

## Key Metrics

The system tracks:

- **Packets Received**: Total packets successfully received
- **Packets Lost**: Calculated from sequence gaps
- **Loss Rate**: Loss percentage = Lost / (Received + Lost) * 100
- **Throughput**: Packets per second (pps)
- **Sequence Numbers**: Detect out-of-order or missing packets

## Performance Benchmarks

Expected performance (varies by system):

| Clients | Rate/Client | Total Rate | Avg Latency | Loss Rate |
|---------|-------------|-----------|------------|-----------|
| 1       | 1000 pps    | 1k pps    | <1ms       | 0%        |
| 10      | 100 pps     | 1k pps    | <2ms       | 0%        |
| 50      | 100 pps     | 5k pps    | 1-5ms      | 0%        |
| 100     | 100 pps     | 10k pps   | 5-10ms     | <1%       |

## Troubleshooting

### Dashboard Not Loading
- Check if Flask server is running on port 8080
- Verify Flask and Flask-CORS are installed
- Check port availability with `netstat -an | grep 8080`

### Port Already in Use
```bash
# Change dashboard port
# Edit dashboard_server.py and change web_port=8080 to another port
python dashboard_server.py
```

### High Packet Loss
- Check network conditions
- Reduce packet rate per client
- Increase server resources
- Check firewall settings

### Clients Can't Reach Server
```bash
# Make sure server is bound to correct interface
# For local testing, use 127.0.0.1
# For remote, use server's IP address
python telemetry_client.py --server <server_ip>
```

## System Requirements

- Python 3.9+
- psutil library (for system monitoring)
- Flask and Flask-CORS (for dashboard)
- UDP port 5000 (configurable)
- TCP port 8080 (dashboard, configurable)
- ~100MB RAM per 100 clients

## License

MIT License
