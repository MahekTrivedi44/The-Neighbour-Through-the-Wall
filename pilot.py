import os, numpy as np, random
from sensor import *
os.sched_setaffinity(0, {SC})
K=["idle","spin","sha256","zlib","matmul","memthrash","sort","disk"]
X=[];y=[];g=[]
for r in range(3):
    o=K[:]; random.shuffle(o)
    for k in o:
        d=run(k,5)
        np.save(f"data/pilot_{r}_{k}.npy",d)
        print(r,k,len(d),[int(np.median(d[:,c])/1e3) for c in (1,2,3,4)],flush=True)
