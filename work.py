import sys, os, time, hashlib, zlib
import numpy as np
os.sched_setaffinity(0, {int(sys.argv[2])})
kind = sys.argv[1]
rng = np.random.default_rng(1)
def mem_burst(big, n=20000):
    idx = rng.integers(0, big.size, n)
    return big[idx].sum()
if kind == "idle":
    while True: time.sleep(1)
elif kind == "spin":
    x = 0
    while True:
        for i in range(100000): x += i
elif kind == "sha256":
    b = os.urandom(1 << 16)
    while True: hashlib.sha256(b).digest()
elif kind == "zlib":
    b = (os.urandom(1 << 14) + b"a" * (1 << 14)) * 8
    while True: zlib.compress(b, 6)
elif kind == "matmul":
    a = rng.random((300, 300))
    while True: a @ a
elif kind == "memthrash":
    big = np.zeros(1 << 25, dtype=np.int64)  # 256 MB
    while True: mem_burst(big)
elif kind == "sort":
    a = rng.random(1 << 21)
    while True: np.sort(a)
elif kind == "disk":
    b = os.urandom(1 << 20)
    while True:
        with open("/tmp/_w.bin", "wb") as f:
            f.write(b); f.flush(); os.fsync(f.fileno())
elif kind == "pulse":
    bpm = float(sys.argv[3]); period = 60.0 / bpm; duty = 0.4
    big = np.zeros(1 << 25, dtype=np.int64)
    t0 = time.perf_counter() + rng.random() * period
    while True:
        ph = ((time.perf_counter() - t0) % period) / period
        if ph < duty: mem_burst(big, 5000)
        else: time.sleep(0.001)
