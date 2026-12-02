import os, numpy as np, random, json
from sensor import *
os.sched_setaffinity(0, {SC})
random.seed(42)
K=["idle","spin","sha256","zlib","matmul","memthrash","sort","disk"]
def fp(tag,rounds,secs,wcore):
    for r in range(rounds):
        o=K[:]; random.shuffle(o)
        for k in o:
            np.save(f"data/{tag}_{r}_{k}.npy",run(k,secs,wcore=wcore))
        print(tag,r,flush=True)
fp("shared",8,8,SC)
truth={}
for i in range(24):
    bpm=round(random.uniform(40,180),1); truth[f"ps_{i}"]=bpm
    np.save(f"data/ps_{i}.npy",run("pulse",10,extra=[bpm],wcore=SC))
for i in range(8):
    bpm=round(random.uniform(40,180),1); truth[f"pc_{i}"]=bpm
    np.save(f"data/pc_{i}.npy",run("pulse",10,extra=[bpm],wcore=WC))
json.dump(truth,open("data/truth.json","w")); print("pulse done",flush=True)
fp("cross",4,6,WC)
print("ALL DONE",flush=True)
