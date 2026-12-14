"""Causal, joint-shared 10 ms angle extrapolation. No trajectory is split."""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
import csv,json,hashlib
from pathlib import Path
import numpy as np
out=Path("six/results")
records=json.loads(Path("six/manifest.json").read_text())
header=[kind+"_"+j for kind in ("ang","vel","torq") for j in ("s0","s1","e0","e1","w0","w1","w2")]
def read(item):
    p=Path("build/six")/item["file"]
    assert hashlib.sha256(p.read_bytes()).hexdigest()==item["sha256"]
    with p.open() as f: assert f.readline().split()==header
    x=np.loadtxt(p,skiprows=1)
    assert x.shape[1]==21 and np.isfinite(x).all()
    q=x[:,:7]
    # SDK angular units sanity check with a 40 ms centred difference.
    corr=np.corrcoef((q[20:]-q[:-20]).ravel(),x[10:-10,7:14].ravel())[0,1]
    slope=np.sum((q[20:]-q[:-20])*x[10:-10,7:14])/np.sum(x[10:-10,7:14]**2)
    i=np.arange(20,len(q)-5,5)
    X=np.stack([(q[i]-q[i-lag]).ravel() for lag in [5,10,15,20]],axis=1)
    y=(q[i+5]-q[i]).ravel()
    return X,y,len(q),round(float(corr),4),round(float(slope),6)

assert len({r["sha256"] for r in records})==len(records)==8
train=[r for r in records if r["split"]=="train"]
test=[r for r in records if r["split"]=="test"]
assert len(train)==6 and len(test)==2
assert all(("p60_t140" in r["file"])==(r in test) for r in records)
A=np.eye(4)*.0001
b=np.zeros(4)
for r in train:
    X,y,*_=read(r)
    A+=X.T@X
    b+=X.T@y
w=np.linalg.solve(A,b)
(out/"predictor.json").write_text(json.dumps(dict(lag_samples=[5,10,15,20],horizon_samples=5,
    ridge=.0001,weights=w.tolist(),training=[r["file"] for r in train]),indent=2)+"\n")
print("weights",w)
with (out/"measurements.csv").open("w",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["trajectory","split","samples","joint_predictions","velocity_corr","window_s","hold_mrad","linear_mrad","ridge_mrad"])
    for r in train+test:
        X,y,n,c,t=read(r)
        result=[r["file"],r["split"],n,len(y),c,t]+[round(float(np.sqrt(np.mean((y-h)**2))*1000),6) for h in (0,X[:,0],X@w)]
        print(result)
        writer.writerow(result)
