import numpy as np
def feats(d):
    f=[]
    for c in range(1,d.shape[1]):
        v=np.log(d[:,c].astype(float))
        q=np.percentile(v,[1,10,25,50,75,90,99])
        f+=list(q)+[v.mean(),v.std(),v.max(),np.mean(v>q[3]+1.0),np.mean(v>q[3]+2.5)]
    gaps=np.diff(d[:,0]).astype(float)
    f+=[len(d)/((d[-1,0]-d[0,0])/1e9), np.log(gaps.max()), np.mean(gaps>2*np.median(gaps))]
    return f
def windows(d,w):
    t=(d[:,0]-d[0,0])/1e9; n=int(t[-1]//w)
    return [d[(t>=i*w)&(t<(i+1)*w)] for i in range(n)]
