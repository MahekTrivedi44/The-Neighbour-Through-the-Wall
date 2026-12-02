import glob, json, numpy as np
from feat import *
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
from sklearn.metrics import confusion_matrix
K=["idle","spin","sha256","zlib","matmul","memthrash","sort","disk"]
def load(pres,w,cols=None):
    X=[];y=[];g=[]
    for pi,pre in enumerate(pres):
        for p in glob.glob(f"data/{pre}_*.npy"):
            _,r,k=p.split("/")[-1][:-4].rsplit("_",2)
            d=np.load(p)
            if cols: d=d[:,[0]+cols]
            for win in windows(d,w):
                if len(win)>20: X.append(feats(win)); y.append(k); g.append(pi*100+int(r))
    return np.array(X),np.array(y),np.array(g)
def cv(X,y,g):
    return cross_val_predict(RandomForestClassifier(300,random_state=0,n_jobs=2),X,y,groups=g,cv=LeaveOneGroupOut())
R={}
for name,pres in [("shared",["shared"]),("cross",["cross","pilot"])]:
    X,y,g=load(pres,1.0); p=cv(X,y,g)
    # permutation baseline
    R[name]=dict(n=len(y),rounds=len(set(g)),acc=float(np.mean(p==y)),
        presence=float(np.mean((p=="idle")==(y=="idle"))),
        idle_recall=float(np.mean(p[y=="idle"]=="idle")),
        false_alarm=float(np.mean(p[y=="idle"]!="idle")), miss=float(np.mean(p[y!="idle"]=="idle")),
        recall={k:float(np.mean(p[y==k]==k)) for k in K},
        cm=confusion_matrix(y,p,labels=K).tolist())
    # round-level bootstrap CI
    rs=np.array([np.mean(p[g==r]==y[g==r]) for r in sorted(set(g))]); R[name]["per_round"]=rs.tolist()
R["glimpse"]={}
for w in [0.05,0.1,0.25,0.5,1,2,4]:
    X,y,g=load(["shared"],w); p=cv(X,y,g); R["glimpse"][str(w)]=float(np.mean(p==y)); print("w",w,R["glimpse"][str(w)],flush=True)
R["ablate"]={}
for nm,c in [("cpu",[1]),("random memory",[2]),("cache",[3]),("scheduler",[4])]:
    X,y,g=load(["shared"],1.0,c); p=cv(X,y,g); R["ablate"][nm]=float(np.mean(p==y))
# pulse
truth=json.load(open("data/truth.json"))
def bpm_est(d,fs=50.0):
    t=(d[:,0]-d[0,0])/1e9; n=int(t[-1]*fs); b=np.minimum((t*fs).astype(int),n-1)
    cnt=np.bincount(b,minlength=n)[:n].astype(float); spec=0
    chans=[cnt]
    for c in range(1,d.shape[1]):
        s=np.bincount(b,weights=np.log(d[:,c]),minlength=n)[:n]
        m=s/np.maximum(cnt,1); m[cnt==0]=np.nan
        idx=np.arange(n); ok=~np.isnan(m); chans.append(np.interp(idx,idx[ok],m[ok]))
    N=1<<15; f=np.fft.rfftfreq(N,1/fs); band=(f>=0.55)&(f<=3.2)
    for v in chans:
        v=v-np.mean(v); sd=v.std()
        if sd==0: continue
        P=np.abs(np.fft.rfft(v/sd*np.hanning(n),N))**2
        spec=spec+P/np.median(P[(f>0.3)&(f<10)])
    pk=f[band][np.argmax(spec[band])]
    return pk*60, float(spec[band].max()/np.median(spec[band]))
R["pulse"]=[]
for k,b in truth.items():
    e,snr=bpm_est(np.load(f"data/{k}.npy")); R["pulse"].append(dict(id=k,mode="shared" if k.startswith("ps") else "cross",true=b,est=round(e,1),snr=round(snr,1)))
json.dump(R,open("results.json","w"),indent=1)
for n in ("shared","cross"):
    r=R[n]; print(n,{k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items() if k not in("cm","recall")}); print("  ",{k:round(v,2) for k,v in r["recall"].items()})
print(R["glimpse"]); print(R["ablate"])
for m in ("shared","cross"):
    e=np.array([abs(x["est"]-x["true"]) for x in R["pulse"] if x["mode"]==m]); print(m,"pulse n",len(e),"median abs err %.2f"%np.median(e),"max %.1f"%e.max(),"within 2bpm %.2f"%np.mean(e<2))
