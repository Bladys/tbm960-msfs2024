# line fits on the official TBM 700A/B and 850 top views (bitmap line art)
import numpy as np, sys, json
from PIL import Image
def load(fn,ymax):
    a=np.array(Image.open(fn).convert('L'))>127
    a=a.copy(); a[ymax:]=False
    return a
def runs(c):
    d=np.diff(np.concatenate([[0],c.astype(int),[0]]))
    s=np.nonzero(d==1)[0]; e=np.nonzero(d==-1)[0]-1
    return list(zip(s,e))
def track(a,x0,x1,y0,slope,tol,step=1,thick=(2,12)):
    """follow a near horizontal line from x0 to x1 starting near y0 with slope guess"""
    X=[];Y=[];T=[]
    for x in range(x0,x1,step):
        yg=y0+slope*(x-x0)
        lo=int(yg-tol);hi=int(yg+tol)
        best=None
        for s,e in runs(a[lo:hi,x]):
            t=e-s+1
            if thick[0]<=t<=thick[1]:
                c=lo+(s+e)/2
                if best is None or abs(c-yg)<abs(best[0]-yg): best=(c,t)
        if best: X.append(x);Y.append(best[0]);T.append(best[1])
    X=np.array(X,float);Y=np.array(Y);T=np.array(T)
    p=np.polyfit(X,Y,1)
    for _ in range(3):
        r=Y-np.polyval(p,X); k=np.abs(r)<max(2.5*r.std(),1.0); p=np.polyfit(X[k],Y[k],1)
    r=Y[k]-np.polyval(p,X[k])
    return p,r.std(),k.sum(),X.min(),X.max(),np.median(T)
if __name__=='__main__':
    fn=sys.argv[1]
    a=load(fn,int(sys.argv[2]))
    ys,xs=np.nonzero(a); print('bbox',xs.min(),xs.max(),ys.min(),ys.max())
    import itertools
