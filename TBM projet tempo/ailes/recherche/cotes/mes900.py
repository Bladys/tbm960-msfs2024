import numpy as np
from PIL import Image
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"
def load(p):
    a=np.array(Image.open(OUT+p).convert('L')).astype(float); return np.clip((a-90)/165.,0,1)
A=load('src_guide900_p30.png'); B=load('src_guide900_p31.png')
def track(I,x0,x1,p0,s0,h=2.2,horiz=True):
    """suit une ligne presque horizontale y=p0+s0*(x-x0) ; barycentre d'intensite dans +-h ; ajuste droite robuste"""
    X=[];Y=[]
    for x in range(int(x0),int(x1)+1):
        y=p0+s0*(x-x0); lo=max(0,int(np.floor(y-h))); hi=int(np.ceil(y+h))+1
        c=I[lo:hi,x] if horiz else I[x,lo:hi]
        if c.max()<.5: continue
        k=np.arange(lo,lo+len(c)); X.append(x); Y.append((k*c).sum()/c.sum())
    X=np.array(X,float);Y=np.array(Y); m=np.ones(len(X),bool)
    for _ in range(6):
        p=np.polyfit(X[m],Y[m],1); r=Y-np.polyval(p,X); s=max(r[m].std(),.15); m=np.abs(r)<2.5*s
    return p,r[m].std(),m.sum()
if __name__=="__main__":
    # rows/cols with long horizontal or vertical runs
    print(A.shape,B.shape)
    # vertical extents: tip points of top view
    ys,xs=np.where(A[300:500,:1010]>.5); print('dessus x min/max',xs.min(),xs.max(), 'at y',ys[xs==xs.min()]+300, ys[xs==xs.max()]+300)
