# Computer Network Fault Detection & Recovery System

A Python-based network monitoring application that detects connectivity failures, checks network device availability, retries failed checks, and tracks network recovery.

Built using Python and Flask with a simple web-based dashboard.

## Features

### Network Device Management
- Add and remove network devices.
- Monitor devices using hostnames or IP addresses.
- View device availability and status.

### Fault Detection & Recovery
- Detect online and offline network conditions.
- Perform ICMP ping or TCP port checks.
- Retry failed network checks.
- Track network status changes.

### Monitoring & Reports
- Start and stop automatic monitoring.
- View network activity and recent events.
- Display device monitoring statistics.
- Export monitoring records as CSV.

### Data Management
- Store monitoring information using SQLite.
- Maintain device and network event records.

## Technologies Used

- **Backend:** Python, Flask
- **Frontend:** HTML5, CSS3, JavaScript
- **Database:** SQLite
- **Network Monitoring:** Python networking utilities
- **Development Tool:** Visual Studio Code

## Project Structure

```text
NetGuard/
│
├── static/
│   ├── css/
│   └── js/
│
├── templates/
│   └── index.html
│
├── tests/
│   └── test_app.py
│
├── app.py
├── network_monitor.py
├── test_monitor.py
├── requirements.txt
├── .gitignore
└── README.md
```

Note: The local SQLite database and virtual environment folders are excluded from GitHub.

## Installation and Local Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Directory

```bash
cd netguard
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the Application

```bash
python app.py
```

### 6. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

## How to Use

1. Open the NetGuard dashboard.
2. Add a hostname or IP address.
3. Perform an immediate network check.
4. Start automatic monitoring.
5. View device status and network events.
6. Stop monitoring when required.
7. Export monitoring records as CSV.

## Testing

Run the network monitoring test:

```bash
python test_monitor.py
```

Basic test cases include:

- Checking an available hostname.
- Checking an invalid hostname.
- Starting and stopping monitoring.
- Checking device status.
- Reviewing network events.
- Testing CSV export.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/api/devices` | View devices |
| POST | `/api/devices` | Add device |
| DELETE | `/api/devices/<device_id>` | Delete device |
| POST | `/api/check-now` | Check network |
| POST | `/api/monitor/start` | Start monitoring |
| POST | `/api/monitor/stop` | Stop monitoring |
| GET | `/api/summary` | Monitoring summary |
| GET | `/api/events` | View events |
| GET | `/api/export.csv` | Export CSV |

## Learning Objectives

This project demonstrates practical implementation of:

- Computer network fundamentals.
- Network connectivity checking.
- Fault detection and recovery monitoring.
- Python programming.
- Flask web application development.
- SQLite database operations.
- REST API development.
- Software testing and debugging.

## Author

**Bibek Ruidas**

B.Tech-Department of Computer Science

DR B.C ROY ENGINERRING COLLEGE

Academic Year: 2026–2027


