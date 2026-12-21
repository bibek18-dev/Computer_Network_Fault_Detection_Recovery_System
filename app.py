from flask import Flask, render_template, request, jsonify, Response
from pathlib import Path
import sqlite3, threading, time, socket, subprocess, platform, csv, io
from datetime import datetime
from network_monitor import check_device as check_tcp_device

BASE = Path(__file__).resolve().parent
DB = Path('/tmp/netguard.db')
app = Flask(__name__)
lock = threading.Lock()
monitor_state = {'running': False, 'thread': None, 'interval': 10}


def db():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as con:
        con.executescript('''
        CREATE TABLE IF NOT EXISTS devices (
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
          host TEXT NOT NULL, port INTEGER, protocol TEXT NOT NULL DEFAULT 'ping',
          created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS checks (
          id INTEGER PRIMARY KEY AUTOINCREMENT, device_id INTEGER NOT NULL,
          status TEXT NOT NULL, latency REAL, message TEXT, checked_at TEXT NOT NULL,
          FOREIGN KEY(device_id) REFERENCES devices(id));
        CREATE TABLE IF NOT EXISTS events (
          id INTEGER PRIMARY KEY AUTOINCREMENT, device_id INTEGER,
          event_type TEXT NOT NULL, message TEXT NOT NULL, created_at TEXT NOT NULL);
        ''')
        count = con.execute('SELECT COUNT(*) FROM devices').fetchone()[0]
        if count == 0:
            now = datetime.now().isoformat(timespec='seconds')
            con.executemany('INSERT INTO devices(name,host,port,protocol,created_at) VALUES(?,?,?,?,?)', [
                ('Example Website','example.com',443,'tcp',now),
                ('Cloudflare DNS','1.1.1.1',None,'ping',now),
            ])


def log_event(device_id, event_type, message):
    with db() as con:
        con.execute('INSERT INTO events(device_id,event_type,message,created_at) VALUES(?,?,?,?)',
                    (device_id,event_type,message,datetime.now().isoformat(timespec='seconds')))



def check_device(device):
    """
    Check device connectivity using TCP or ping.
    TCP checking is handled by network_monitor.py.
    """

    try:
        if device['protocol'] == 'tcp':

            if not device['port']:
                raise ValueError(
                    'TCP checks require a port.'
                )

            result = check_tcp_device(
                device['host'],
                int(device['port']),
                timeout=3
            )

            return (
                result['status'],
                result['response_time'],
                result['message']
            )

        else:
            # Ping check for devices using the ping protocol.

            count_flag = (
                '-n'
                if platform.system().lower() == 'windows'
                else '-c'
            )

            started = time.perf_counter()

            cmd = [
                'ping',
                count_flag,
                '1',
                device['host']
            ]

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=4
            )

            if result.returncode != 0:
                raise ConnectionError(
                    'No ping reply received.'
                )

            latency = round(
                (time.perf_counter() - started) * 1000,
                2
            )

            return (
                'ONLINE',
                latency,
                'Ping connectivity successful.'
            )

    except Exception as exc:

        return (
            'OFFLINE',
            None,
            str(exc)[:180]
        )

    started = time.perf_counter()
    try:
        if device['protocol'] == 'tcp':
            if not device['port']:
                raise ValueError('TCP checks require a port.')
            with socket.create_connection((device['host'], int(device['port'])), timeout=3):
                pass
        else:
            # TCP port 443 fallback is deliberately not used: ping uses the OS ping utility.
            count_flag = '-n' if platform.system().lower() == 'windows' else '-c'
            cmd = ['ping', count_flag, '1', device['host']]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=4)
            if result.returncode != 0:
                raise ConnectionError('No ping reply received.')
        latency = round((time.perf_counter()-started)*1000, 2)
        return 'ONLINE', latency, 'Connectivity check successful.'
    except Exception as exc:
        return 'OFFLINE', None, str(exc)[:180]


def perform_checks():
    with db() as con:
        devices = [dict(r) for r in con.execute('SELECT * FROM devices').fetchall()]
    for device in devices:
        status, latency, message = check_device(device)
        with db() as con:
            previous = con.execute('SELECT status FROM checks WHERE device_id=? ORDER BY id DESC LIMIT 1', (device['id'],)).fetchone()
            con.execute('INSERT INTO checks(device_id,status,latency,message,checked_at) VALUES(?,?,?,?,?)',
                        (device['id'],status,latency,message,datetime.now().isoformat(timespec='seconds')))
        if status == 'OFFLINE':
            # Bounded recovery: retry connectivity check twice; no system/network configuration is changed.
            recovered = False
            for attempt in range(2):
                time.sleep(1)
                retry_status, retry_latency, retry_message = check_device(device)
                if retry_status == 'ONLINE':
                    recovered = True
                    with db() as con:
                        con.execute('INSERT INTO checks(device_id,status,latency,message,checked_at) VALUES(?,?,?,?,?)',
                                    (device['id'],retry_status,retry_latency,'Online after retry.',datetime.now().isoformat(timespec='seconds')))
                    log_event(device['id'],'RECOVERY',f"{device['name']} recovered after retry {attempt+1}.")
                    break
            if not recovered:
                log_event(device['id'],'FAULT',f"{device['name']} is offline. Retry attempts exhausted: {message}")
        elif previous and previous['status'] == 'OFFLINE':
            log_event(device['id'],'RECOVERY',f"{device['name']} connectivity restored.")


def monitor_loop():
    while monitor_state['running']:
        perform_checks()
        for _ in range(max(1, int(monitor_state['interval']))):
            if not monitor_state['running']:
                break
            time.sleep(1)


@app.get('/')
def index():
    return render_template('index.html')

@app.get('/api/devices')
def devices():
    with db() as con:
        rows = con.execute('''SELECT d.*, c.status, c.latency, c.checked_at
          FROM devices d LEFT JOIN checks c ON c.id=(SELECT MAX(id) FROM checks WHERE device_id=d.id)
          ORDER BY d.id DESC''').fetchall()
    return jsonify([dict(r) for r in rows])

@app.post('/api/devices')
def add_device():
    data = request.get_json(force=True)
    name, host = (data.get('name') or '').strip(), (data.get('host') or '').strip()
    protocol = data.get('protocol', 'ping')
    if not name or not host or protocol not in ('ping','tcp'):
        return jsonify(error='Name, host, and a valid protocol are required.'), 400
    port = data.get('port')
    if protocol == 'tcp':
        try: port = int(port)
        except (TypeError, ValueError): return jsonify(error='Enter a valid TCP port.'), 400
        if not 1 <= port <= 65535: return jsonify(error='Port must be between 1 and 65535.'), 400
    with db() as con:
        cur = con.execute('INSERT INTO devices(name,host,port,protocol,created_at) VALUES(?,?,?,?,?)',
                          (name,host,port if protocol == 'tcp' else None,protocol,datetime.now().isoformat(timespec='seconds')))
        new_id = cur.lastrowid
    log_event(new_id,'DEVICE_ADDED',f'{name} ({host}) added to monitoring.')
    return jsonify(id=new_id), 201

@app.delete('/api/devices/<int:device_id>')
def delete_device(device_id):
    with db() as con:
        row = con.execute('SELECT name FROM devices WHERE id=?',(device_id,)).fetchone()
        if not row: return jsonify(error='Device not found.'),404
        con.execute('DELETE FROM checks WHERE device_id=?',(device_id,))
        con.execute('DELETE FROM events WHERE device_id=?',(device_id,))
        con.execute('DELETE FROM devices WHERE id=?',(device_id,))
    return jsonify(ok=True)

@app.post('/api/check-now')
def check_now():
    threading.Thread(target=perform_checks, daemon=True).start()
    return jsonify(message='Connectivity checks started.')

@app.post('/api/monitor/start')
def start_monitor():
    if not monitor_state['running']:
        monitor_state['interval'] = max(5, min(300, int((request.get_json(silent=True) or {}).get('interval',10))))
        monitor_state['running'] = True
        monitor_state['thread'] = threading.Thread(target=monitor_loop, daemon=True)
        monitor_state['thread'].start()
    return jsonify(running=monitor_state['running'], interval=monitor_state['interval'])

@app.post('/api/monitor/stop')
def stop_monitor():
    monitor_state['running'] = False
    return jsonify(running=False)

@app.get('/api/summary')
def summary():
    with db() as con:
        total = con.execute('SELECT COUNT(*) FROM devices').fetchone()[0]
        latest = con.execute('''SELECT status, COUNT(*) n FROM (
          SELECT c.status FROM checks c JOIN (SELECT device_id,MAX(id) mid FROM checks GROUP BY device_id) x ON c.id=x.mid
        ) GROUP BY status''').fetchall()
        faults = con.execute("SELECT COUNT(*) FROM events WHERE event_type='FAULT'").fetchone()[0]
        recoveries = con.execute("SELECT COUNT(*) FROM events WHERE event_type='RECOVERY'").fetchone()[0]
        avg = con.execute('SELECT AVG(latency) FROM checks WHERE status=\'ONLINE\' AND id IN (SELECT MAX(id) FROM checks GROUP BY device_id)').fetchone()[0]
    counts = {r['status']:r['n'] for r in latest}
    return jsonify(total=total,online=counts.get('ONLINE',0),offline=counts.get('OFFLINE',0),
                    faults=faults,recoveries=recoveries,avg_latency=round(avg,1) if avg else None,
                    running=monitor_state['running'],interval=monitor_state['interval'])

@app.get('/api/events')
def events():
    with db() as con:
        rows = con.execute('''SELECT e.*,d.name device_name FROM events e LEFT JOIN devices d ON d.id=e.device_id ORDER BY e.id DESC LIMIT 100''').fetchall()
    return jsonify([dict(r) for r in rows])

@app.get('/api/export.csv')
def export_csv():
    with db() as con:
        rows = con.execute('''SELECT d.name,d.host,d.protocol,c.status,c.latency,c.message,c.checked_at
          FROM checks c JOIN devices d ON d.id=c.device_id ORDER BY c.id DESC LIMIT 1000''').fetchall()
    output = io.StringIO(); writer = csv.writer(output)
    writer.writerow(['Device','Host','Protocol','Status','Latency ms','Message','Checked at'])
    writer.writerows([tuple(r) for r in rows])
    return Response(output.getvalue(), mimetype='text/csv', headers={'Content-Disposition':'attachment; filename=netguard-report.csv'})

init_db()
if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
