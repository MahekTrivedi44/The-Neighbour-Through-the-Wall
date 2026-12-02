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
