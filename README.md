# Trading Application Monitoring 

Production support simulation for equity trading environments.
Monitors trade execution, EOD batch jobs, latency, and incidents.

## What it does
- Tracks trade failures and success rates
- Monitors EOD batch job execution (PnL, reconciliation, settlement)
- Detects high latency alerts
- Logs and resolves production incidents (P1/P2/P3)

## Run
pip install -r requirements.txt
python trading_monitor.py

## Stack
Python · SQLite · Production Support Simulation