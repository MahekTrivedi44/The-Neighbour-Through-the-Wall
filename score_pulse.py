# Scores the pulse trials recorded by busy.py (tags bv = same core, bx = other core).
import json, sys, numpy as np
from busy import est
for tag in (sys.argv[1:] or ["bv", "bx"]):
    T = json.load(open(f"data/truth_{tag}.json")); rows = []
    for k, b in T.items():
        ts = np.load(f"data/{k}.npy"); e, _ = est(ts)
        sh = {s: est(ts[ts < ts[0] + s * 1e9])[0] for s in (2, 3, 5)}   # shorter listening windows
        rows.append((k, b, e, sh))
    e = np.array([abs(a - b) for _, b, a, _ in rows])
    print(tag, len(e), "trials: median %.2f mean %.2f max %.2f within1 %.2f within2 %.2f within5 %.2f"
          % (np.median(e), e.mean(), e.max(), np.mean(e <= 1), np.mean(e <= 2), np.mean(e <= 5)))
    for s in (2, 3, 5):
        es = np.array([abs(r[3][s] - r[1]) for r in rows])
        print("   %d s window: median %.2f within2 %.2f within5 %.2f" % (s, np.median(es), np.mean(es <= 2), np.mean(es <= 5)))
    json.dump([dict(id=k, true=b, est=round(a, 1)) for k, b, a, _ in rows], open(f"pulse_{tag}.json", "w"))
