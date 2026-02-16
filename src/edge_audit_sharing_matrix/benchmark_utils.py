# src/benchmark_utils.py
import time, psutil, os, csv
from edge_audit_sharing_matrix.utils import log
from typing import Dict

proc = psutil.Process(os.getpid())

def now_ms():
    return int(time.time() * 1000)

class Timer:
    def __init__(self):
        self.start = None
    def __enter__(self):
        self.start = time.perf_counter()
        return self
    def __exit__(self, exc_type, exc, tb):
        self.elapsed = time.perf_counter() - self.start

def get_mem_mb():
    try:
        return proc.memory_info().rss / (1024*1024)
    except Exception:
        return -1

def write_csv(path: str, rows: list, header: list):
    with open(path, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    log(f"Wrote CSV: {path}")
