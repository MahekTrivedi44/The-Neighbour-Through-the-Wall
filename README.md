# Timing a hidden neighbour: code for "The Neighbour Through the Wall"

Linux only (uses os.sched_setaffinity to pin processes to cores). Needs at least 2 CPU cores,
Python 3, numpy and scikit-learn. Run every script from this folder after `mkdir data`.
Results in the paper were measured on a 2-core KVM virtual machine (Intel Xeon 2.3 GHz).
Timing results depend on the machine, so reruns will differ in the last digits.

## Files
| File | Role |
|---|---|
| sensor.py | The sensor. Four probes per heartbeat (CPU count, random memory, 2 MB cache slice, 0.2 ms sleep). Pinned to core 0. |
| work.py | The hidden neighbour. Eight workloads (idle, spin, sha256, zlib, matmul, memthrash, sort, disk) and the bursting "pulse" workload. |
| feat.py | Turns a window of timings into summary statistics for the classifier. |
| pilot.py | Cross-core pilot (3 rounds, 5 s per workload, neighbour on the other core). Its data is part of the "other core" test set. |
| full.py | Main data collection: same-core fingerprint (8 rounds, 8 s each), first-design pulse sets (24 same-core trials, 8 other-core trials), cross-core fingerprint (4 rounds, 6 s each). |
| analyze.py, analyze_lib.py | Presence and fingerprint accuracy, glimpse length, single-probe tests, and the first-design pulse reader. Writes results.json. |
| perm.py | Label-shuffling test for the other-core result (60 shuffles). |
| busy.py | Final pulse sensor (never sleeps, measures stolen CPU time) and its trial runner. |
| score_pulse.py | Scores the busy.py trials, including the 2, 3 and 5 second windows. |

## Order of the runs used in the paper
```
mkdir data
python3 pilot.py
python3 full.py                      # about 25 to 35 minutes
python3 analyze.py                   # presence 448/448, 92.6%, glimpse lengths, single probes, first pulse design
python3 perm.py                      # other-core significance
python3 busy.py bd 6 5 0 10          # six design trials (tag, trials, seed, neighbour core, seconds)
python3 busy.py bv 30 99 0 10        # 30 validation trials, same core
python3 busy.py bx 10 77 1 10        # 10 trials, neighbour on the other core
python3 score_pulse.py bv bx         # median error 0.03 per minute; other core 0 of 10 within 5
```

## Which file gives which result in the paper
- Presence (448 of 448) and workload accuracy (92.6%): analyze.py, "shared" block.
- Other core (18% accuracy, 77% presence): analyze.py, "cross" block (full.py and pilot.py data).
- 50 ms glimpse (89.9%) and single-probe table: analyze.py ("glimpse", "ablate").
- Other-core significance (p about 0.02): perm.py.
- First sensor design (15 of 24 rates within 2 per minute): full.py data, analyze.py pulse reader (results.json).
- Final pulse results (30 trials, 0.03 median error; 2 second windows): busy.py bv, score_pulse.py.
- Time lost to the neighbour (20 to 22% same core, 0.4 to 1.2% other core): the "stolen" value printed by busy.py for bv and bx.
