# pinhole model of the N960AH side photograph (ah4) ; lat positive = left side of the aircraft (toward the camera)
import numpy as np
from scipy.optimize import least_squares, brentq
pts=[('spinner tip',0.54,0,97,1),('nose wheel',2.275,0.05,453.5,1),('RIGHT main wheel hub',5.190,-1.84,968.3,1),
     ('C1 line',3.000,0.55,610.5,1),('GPU latch',2.900,0.45,588,1),('strake rear',4.080,0.462,834,1),('roof XPDR',4.908,0,987.5,1)]
def proj(p,a,l):
    x0,ac,d,f,psi=p
    return x0+f*np.tan(np.arctan2(a-ac,d-l)-psi)
def fit(P,psi_free=False):
    best=None
    for ac in (1.5,2.5,4.0):
        for d in (7,12,20):
            fun=(lambda p:[w*(proj(np.r_[p,0.0],a,l)-x) for n,a,l,x,w in P])
            s=least_squares(fun,[453.5+205*(ac-2.275),ac,d,205*d])
            if best is None or s.cost<best.cost: best=s
    return np.r_[best.x,0.0],best.fun
p,r=fit(pts)
print('x0,ac,d,f =',np.round(p[:4],3),'px/m at centreline',round(p[3]/p[2],1))
for q,e in zip(pts,r): print('  %-22s residual %.1f px'%(q[0],e))
def lat(p,x,a): return brentq(lambda l:proj(p,a,l)-x,-1.5,1.5)
def arm(p,x,l): return brentq(lambda a:proj(p,a,l)-x,0,9)
print('near blade root centre 808.3 at arm 3.961 -> lat',round(lat(p,808.3,3.961),3),' far 790.5 ->',round(lat(p,790.5,3.961),3))
print('COM3 base centre 752.5 on centreline -> arm',round(arm(p,752.5,0),3),' rod end 826 ->',round(arm(p,826,0),3))
print('polished plate / jack symbol 617 lat .5 -> arm',round(arm(p,617,0.5),3))
rng=np.random.default_rng(1); L=[];R=[];C=[]
for k in range(300):
    Q=[(n,a+rng.normal(0,.015),l+rng.normal(0,.03),x+rng.normal(0,1.2),w) for n,a,l,x,w in pts]
    try:
        q,_=fit(Q); L.append(lat(q,808.3+rng.normal(0,1),3.961)); R.append(lat(q,790.5+rng.normal(0,1),3.961)); C.append(arm(q,752.5+rng.normal(0,1),0))
    except Exception as e: pass
print('MC near %.3f +/- %.3f  far %.3f +/- %.3f  COM3 %.3f +/- %.3f (n=%d)'%(np.median(L),np.std(L),np.median(R),np.std(R),np.median(C),np.std(C),len(L)))
