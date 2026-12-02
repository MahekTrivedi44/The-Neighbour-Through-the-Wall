import numpy as np
from analyze_lib import *
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import LeaveOneGroupOut, cross_val_predict
X,y,g=load(["cross","pilot"],1.0)
def acc(yy):
    p=cross_val_predict(RandomForestClassifier(100,random_state=0,n_jobs=2),X,yy,groups=g,cv=LeaveOneGroupOut())
    return np.mean(p==yy), np.mean((p=="idle")==(yy=="idle"))
real=acc(y); rng=np.random.default_rng(0); null=[]
# shuffle labels of whole runs within each round (keeps run structure)
runs=[(r,k) for r in sorted(set(g)) for k in sorted(set(y[g==r]))]
for it in range(60):
    yy=y.copy()
    for r in sorted(set(g)):
        ks=sorted(set(y[g==r])); pm=rng.permutation(ks); m=dict(zip(ks,pm))
        idx=g==r; yy[idx]=[m[v] for v in y[idx]]
    null.append(acc(yy)[0])
null=np.array(null)
print("real acc %.3f presence %.3f | null mean %.3f sd %.3f max %.3f | p=%.3f"%(real[0],real[1],null.mean(),null.std(),null.max(),(1+np.sum(null>=real[0]))/(1+len(null))))
print("always-busy baseline presence", np.mean(y!="idle"))
