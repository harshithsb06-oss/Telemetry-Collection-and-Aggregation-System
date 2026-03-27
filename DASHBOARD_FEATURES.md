# Dashboard Features Guide

## New Features Added ✨

### 1. 📥 Export Button - Download Data as JSON/CSV

**Location**: Header (top right)

**How to Use**:
- Click **"📥 JSON"** button → Downloads all dashboard data as JSON file
- Click **"📄 CSV"** button → Downloads as Excel-compatible CSV file

**What Gets Exported**:
- All connected clients
- Current metrics (CPU, Memory, Packets)
- Packet loss statistics
- Summary statistics
- Timestamp of export

**Files are automatically named**: `telemetry_YYYYMMDD_HHMMSS.json/csv`

### 2. ⏸ Stop/Pause Button - Freeze Data Collection

**Location**: Header (top right)

**How to Use**:
- Click **"⏸ Pause"** button → Stops accepting new packets (data freezes)
- Dashboard still updates, but no new data comes in
- Status badge changes to orange "⏸ PAUSED"
- Button changes to **"▶ Resume"** (green)
- Click again to resume accepting packets

**Use Cases**:
- Analyze current state without new data interfering
- Troubleshoot specific metrics
- Take a snapshot for comparison
- Prevent metrics from changing during investigation

**What Happens When Paused**:
- ✓ Current clients still visible
- ✓ All displayed data remains frozen
- ✓ Dashboard still updates UI (shows it's paused)
- ✗ New packets from clients are ignored
- ✗ Metrics won't change
- ✗ New clients can't connect

### 3. 🔍 Advanced Filters - Filter by Multiple Criteria

**Location**: Filter Panel (below header)

**Filter Options**:

#### By Client ID
```
Filter by Client: [input field]
Example: 127.0.0.1
```
Shows only clients matching this IP/ID

#### By CPU Usage
```
Min CPU Usage (%): [0-100]
Max CPU Usage (%): [0-100]
Example: Min 40, Max 80 → Shows only clients with 40-80% CPU
```

#### By Memory Usage
```
Min Memory Usage (%): [0-100]
Max Memory Usage (%): [0-100]
Example: Min 30, Max 70 → Shows only clients with 30-70% memory
```

#### By Client Status
```
Show Only: [Dropdown]
Options:
  - All Statuses (default)
  - Active (connected and sending)
  - Inactive (disconnected)
```

**How to Apply Filters**:
1. Set your filter criteria
2. Filters apply automatically as you type/select
3. Clients list and charts update in real-time
4. Click **"🔄 Reset Filters"** to show all clients

**Filter Examples**:

**Example 1**: Monitor high-CPU clients
```
Min CPU: 80
Show Only: Active
```
Result: Shows only active clients using >80% CPU

**Example 2**: Find specific client
```
Filter by Client: 192.168.1.5
```
Result: Shows only 192.168.1.5:xxxxx clients

**Example 3**: Balanced clients
```
Min CPU: 30, Max CPU: 70
Min Memory: 30, Max Memory: 70
```
Result: Shows clients in normal operating range

---

## Complete Feature List

| Feature | Location | Purpose |
|---------|----------|---------|
| **Real-time Dashboard** | Main view | Live client metrics and charts |
| **Export JSON** | Header | Download all data as JSON |
| **Export CSV** | Header | Download all data as Excel CSV |
| **Pause/Resume** | Header | Freeze data collection temporarily |
| **Client Filter** | Filter panel | Filter by IP address or hostname |
| **CPU Filter** | Filter panel | Filter by CPU usage range |
| **Memory Filter** | Filter panel | Filter by Memory usage range |
| **Status Filter** | Filter panel | Filter by Active/Inactive status |
| **Reset Filters** | Filter panel | Clear all filters and show all clients |
| **Client Details** | Client list | Click client to see detailed history |
| **Performance Chart** | Right panel | Visual CPU/Memory comparison |
| **Metrics Timeline** | Bottom panel | Historical CPU/Memory trends |

---

## Usage Workflow

### Workflow 1: Monitor Specific Client
```
1. Set "Filter by Client" to client IP
2. Filters automatically show only that client
3. See real-time metrics and history
4. Click client to view detailed chart
```

### Workflow 2: Find Problematic Clients
```
1. Set "Min CPU" to 90 (high usage)
2. Filter automatically shows high-CPU clients
3. Monitor them for issues
4. Can pause to freeze and analyze
```

### Workflow 3: Export Data for Analysis
```
1. (Optional) Apply filters to get specific data subset
2. Click "📥 JSON" or "📄 CSV"
3. File automatically downloads
4. Open in Excel, Python, or text editor
```

### Workflow 4: Snapshot Analysis
```
1. Let system run for a while
2. Click "⏸ Pause" to freeze current state
3. Analyze metrics without changes
4. Export if needed
5. Click "▶ Resume" when done
```

---

## API Reference

### Export Endpoints

**Get JSON Data**:
```bash
curl http://localhost:8080/api/export/json > data.json
```

**Get CSV Data**:
```bash
curl http://localhost:8080/api/export/csv > data.csv
```

### Pause Endpoint

**Toggle Pause State**:
```bash
curl -X POST http://localhost:8080/api/pause
```

Response:
```json
{
  "status": "paused|resumed",
  "paused": true/false,
  "timestamp": "2024-02-16T12:00:00"
}
```

### Status Endpoint

**Get Current System Status**:
```bash
curl http://localhost:8080/api/status
```

Response:
```json
{
  "paused": false,
  "pause_time": null,
  "running": true,
  "timestamp": "2024-02-16T12:00:00"
}
```

---

## Tips & Tricks

### Tip 1: Quick Client Lookup
- Use "Filter by Client" to quickly find specific client
- Filters update in real-time

### Tip 2: Capture Baseline
- Set filters to "normal" range (40-80% CPU, 40-80% Memory)
- Pause the system
- Export as baseline reference

### Tip 3: Anomaly Detection
- Set Min CPU to 85
- Filters show only problematic clients
- Can quickly identify issues

### Tip 4: Performance Analysis
- Let system run 5-10 minutes
- Pause
- Export CSV
- Use Excel/Python to analyze trends

### Tip 5: Multi-Monitor Setup
- Open dashboard in one window (filtered view)
- Export data to another window (detailed analysis)
- Compare side-by-side

---

## Keyboard Shortcuts (Future)

_These can be added in future updates_

```
P = Toggle Pause
J = Export JSON
C = Export CSV
F = Focus Filter
R = Reset Filters
Esc = Clear Focus
```

---

## Troubleshooting

### Export Button Not Working
```
✓ Check if Flask server running
✓ Check browser console for errors
✓ Try different browser
✓ Check disk space for file
```

### Pause Not Working
```
✓ Check server is running
✓ Check browser console
✓ Try refreshing page
✓ Packets still sent by clients (paused at server)
```

### Filters Not Applying
```
✓ Check filter values are numeric (for CPU/Memory)
✓ Try clearing with "Reset Filters"
✓ Refresh page
✓ Check for typos in client ID
```

---

**All features are production-ready and fully integrated!** 🚀
