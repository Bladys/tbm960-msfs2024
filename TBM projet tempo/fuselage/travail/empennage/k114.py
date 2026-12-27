# k114.py : profils de luminance le long de la corde, sur le dessus du plan (point (x, y_plan, a) projete), photo et rendu, vues g06 et g26 ; k114.py cote*x,a0,a1 ...
import json, sys, numpy as np
from sansblender import E
from PIL import Image
J=json.load(open("cams.json")); SRC=dict(g06="../../recherche/empennage/g960/p06_2.png",g26="../../recherche/empennage/g960/p26_2.png"); VU=dict(g06=("g06_tout",),g26=("g26_g","g26_d"))
def pr(n,P):
    c=J["cameras"][n]; q=(np.asarray(P,float)-c["pos"])@np.array(c["R"]).T; return np.stack([c["w"]/2+c["f"]*q[...,0]/q[...,2]+c["pp"][0],c["h"]/2+c["f"]*q[...,1]/q[...,2]+c["pp"][1]],-1)
def bil(A,x,y):
    x=np.clip(x-.5,0,A.shape[1]-1.01); y=np.clip(y-.5,0,A.shape[0]-1.01); i,j=x.astype(int),y.astype(int); s,t=(x-i),(y-j); return A[j,i]*(1-s)*(1-t)+A[j,i+1]*s*(1-t)+A[j+1,i]*(1-s)*t+A[j+1,i+1]*s*t
I={n:np.asarray(Image.open(SRC[n]).convert("L"),float) for n in SRC}
def rendu(n,p):
    for v in VU[n]:
        q=J["vues"][v]; x0,y0=q["x0"]+J["cameras"][n]["pp"][0],q["y0"]+J["cameras"][n]["pp"][1]
        if x0<=p[:,0].min() and p[:,0].max()<x0+q["w"] and y0<=p[:,1].min() and p[:,1].max()<y0+q["h"]:
            A=RR.setdefault(v,np.asarray(Image.open("vues/r_%s.png"%v).convert("L"),float)); k=A.shape[1]/q["w"]; return bil(A,(p[:,0]-x0)*k,(p[:,1]-y0)*k)
RR={}
def surf(x,a,de=0): return np.stack([np.sign(x)*np.abs(x)*np.ones_like(a),E.y_plan(abs(x),a,1),a],-1)
if __name__=="__main__":
    for s in sys.argv[1:]:
        x,a0,a1=(float(t) for t in s.split(",")); a=np.arange(a0,a1-.01,-.5)
        for n in SRC:
            p=pr(n,surf(x,a)); f=np.mean([bil(I[n],*(pr(n,surf(np.sign(x)*(abs(x)+d),a)).T)) for d in np.linspace(-1,1,5)],0); g=rendu(n,p)
            print(n,"x",x); print("  a     "," ".join("%6.1f"%t for t in a)); print("  photo "," ".join("%6.0f"%t for t in f)); 
            if g is not None: print("  rendu "," ".join("%6.0f"%t for t in g))
