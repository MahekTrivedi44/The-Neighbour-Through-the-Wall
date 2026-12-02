import os, time, subprocess, sys
import numpy as np
SC, WC = 0, 1
_rng = np.random.default_rng(7)
BIG = np.zeros(1 << 23, dtype=np.int64)       # 64 MB probe array
IDX = [_rng.integers(0, BIG.size, 2048) for _ in range(64)]
SEQ = BIG[:1 << 18]                          # 2 MB slice
pc = time.perf_counter_ns
def record(seconds):
    out = []; k = 0; end = pc() + int(seconds * 1e9)
    while True:
        t0 = pc()
        if t0 >= end: break
        x = 0
        for i in range(1500): x += i          # cpu probe
        t1 = pc()
        BIG[IDX[k & 63]].sum()                # memory probe
        t2 = pc()
        SEQ.sum()                             # sequential cache probe
        t3 = pc()
        time.sleep(0.0002)                    # scheduler probe
        t4 = pc()
        out.append((t0, t1 - t0, t2 - t1, t3 - t2, t4 - t3)); k += 1
    return np.array(out, dtype=np.int64)
def run(kind, seconds, extra=(), wcore=WC):
    p = subprocess.Popen([sys.executable, "work.py", kind, str(wcore), *map(str, extra)])
    time.sleep(1.5)
    try: return record(seconds)
    finally:
        p.kill(); p.wait(); time.sleep(0.3)
