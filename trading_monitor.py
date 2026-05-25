"""
trading_monitor.py - Trading Application Monitoring Dashboard
Simulates front-office production support workflows:
- Incident tracking
- EOD batch job monitoring  
- Latency monitoring
- Failed trade detection
- Structured alerting
"""

import sqlite3
import random
import time
from datetime import datetime, timedelta

DB = "trading_monitor.db"

INSTRUMENTS = ["EUR/USD", "GBP/USD", "USD/JPY", "AAPL", "SPX", "TSLA"]
BATCH_JOBS = ["EOD_PNL_CALC", "POSITION_RECON", "TRADE_CONFIRM", "SETTLE_CHECK", "RISK_REPORT"]
SEVERITIES = ["P1", "P2", "P3"]

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            instrument TEXT,
            quantity INTEGER,
            price REAL,
            latency_ms INTEGER,
            status TEXT,
            error_code TEXT
        );
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            severity TEXT,
            description TEXT,
            status TEXT,
            resolution_time_mins INTEGER
        );
        CREATE TABLE IF NOT EXISTS batch_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            job_name TEXT,
            status TEXT,
            duration_secs INTEGER,
            records_processed INTEGER
        );
    """)
    conn.commit()
    return conn

def simulate_trades(conn, n=20):
    c = conn.cursor()
    for _ in range(n):
        instrument = random.choice(INSTRUMENTS)
        latency = random.randint(10, 500)
        failed = random.random() < 0.15  # 15% failure rate
        c.execute("""
            INSERT INTO trades (timestamp, instrument, quantity, price, latency_ms, status, error_code)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            instrument,
            random.randint(100, 10000),
            round(random.uniform(1.0, 300.0), 4),
            latency,
            "FAILED" if failed else "FILLED",
            "ERR_TIMEOUT" if failed and latency > 300 else ("ERR_REJECT" if failed else None)
        ))
    conn.commit()

def simulate_eod_batch(conn):
    c = conn.cursor()
    for job in BATCH_JOBS:
        failed = random.random() < 0.10
        c.execute("""
            INSERT INTO batch_jobs (timestamp, job_name, status, duration_secs, records_processed)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            job,
            "FAILED" if failed else "SUCCESS",
            random.randint(30, 600),
            random.randint(1000, 50000) if not failed else 0
        ))
    conn.commit()

def simulate_incidents(conn):
    c = conn.cursor()
    for _ in range(random.randint(1, 3)):
        severity = random.choice(SEVERITIES)
        descriptions = [
            "Trade booking failure — FIX connectivity lost",
            "High latency on EUR/USD pricing engine",
            "EOD batch job POSITION_RECON failed",
            "Market data feed disconnected — Bloomberg",
            "OMS unresponsive — trader escalation received",
        ]
        c.execute("""
            INSERT INTO incidents (timestamp, severity, description, status, resolution_time_mins)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            severity,
            random.choice(descriptions),
            "RESOLVED",
            random.randint(5, 120)
        ))
    conn.commit()

def run_diagnostics(conn):
    c = conn.cursor()
    print("\n" + "="*60)
    print(f"  TRADING OPERATIONS MONITORING DASHBOARD")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    # Trade summary
    c.execute("SELECT status, COUNT(*) FROM trades GROUP BY status")
    rows = c.fetchall()
    total = sum(r[1] for r in rows)
    failed = next((r[1] for r in rows if r[0] == "FAILED"), 0)
    print(f"\n📊 TRADE SUMMARY")
    print(f"   Total trades   : {total}")
    print(f"   Failed trades  : {failed} ({round(failed/total*100,1) if total else 0}%)")

    # Latency
    c.execute("SELECT AVG(latency_ms), MAX(latency_ms) FROM trades")
    avg_lat, max_lat = c.fetchone()
    print(f"\n⚡ LATENCY")
    print(f"   Avg latency    : {round(avg_lat or 0)} ms")
    print(f"   Max latency    : {max_lat or 0} ms")
    if (max_lat or 0) > 300:
        print(f"   ⚠️  ALERT: High latency detected")

    # EOD batch
    c.execute("SELECT job_name, status FROM batch_jobs ORDER BY id DESC LIMIT 5")
    print(f"\n🔄 EOD BATCH JOBS")
    for job, status in c.fetchall():
        icon = "✅" if status == "SUCCESS" else "❌"
        print(f"   {icon} {job:<25} {status}")

    # Incidents
    c.execute("SELECT severity, description, resolution_time_mins FROM incidents ORDER BY id DESC LIMIT 3")
    print(f"\n🚨 RECENT INCIDENTS")
    for sev, desc, res in c.fetchall():
        print(f"   [{sev}] {desc[:45]}")
        print(f"        Resolved in {res} mins")

    print("\n" + "="*60)

def main():
    print("Initializing Trading Operations Monitor...")
    conn = init_db()
    simulate_trades(conn, 50)
    simulate_eod_batch(conn)
    simulate_incidents(conn)
    run_diagnostics(conn)
    conn.close()
    print("\nDatabase saved to trading_monitor.db")

if __name__ == "__main__":
    main()