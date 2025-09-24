import time, sys

def audit_log(event: str, data: dict):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    sys.stdout.write(f"[AUDIT] {ts} {event} {data}\n")
    sys.stdout.flush()
