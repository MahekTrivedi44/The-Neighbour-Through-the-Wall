import os, sys, time, json, random, subprocess, numpy as np
from sensor import SC, WC, pc
def record_busy(seconds):
    out=[]; end=pc()+int(seconds*1e9)
    while True:
        t0=pc()
        if t0>=end: break
        x=0
        for i in range(1500): x+=i
        out.append(t0)
    return np.array(out,dtype=np.int64)
def run_busy(bpm,seconds,wcore):
    p=subprocess.Popen([sys.executable,"work.py","pulse",str(wcore),str(bpm)])
    time.sleep(1.5)
    try: return record_busy(seconds)
    finally: p.kill(); p.wait(); time.sleep(0.3)
FS=50.0
def stolen(ts):
    g=np.diff(ts).astype(float); med=np.median(g); extra=np.maximum(g-2*med,0)   # time taken from the sensor
    t=(ts[:-1]-ts[0])/1e9; n=int(t[-1]*FS); b=np.minimum((t*FS).astype(int),n-1)
    return np.bincount(b,weights=extra,minlength=n)[:n]/(1e9/FS)
def est(ts):
    s=stolen(ts); v=s-s.mean(); N=1<<15; f=np.fft.rfftfreq(N,1/FS)
    P=np.abs(np.fft.rfft(v*np.hanning(len(v)),N))**2; band=(f>=0.6)&(f<=3.2)
    return float(f[band][np.argmax(P[band])]*60), float(s.mean())
if __name__=="__main__":
    os.sched_setaffinity(0,{SC})
    tag,n,seed,wcore,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
    random.seed(seed); T={}
    for i in range(n):
        bpm=round(random.uniform(40,180),1); T[f"{tag}_{i}"]=bpm
        ts=run_busy(bpm,secs,wcore); np.save(f"data/{tag}_{i}.npy",ts)
        e,st=est(ts); print(tag,i,bpm,round(e,1),"stolen %.3f"%st,flush=True)
    json.dump(T,open(f"data/truth_{tag}.json","w"))
