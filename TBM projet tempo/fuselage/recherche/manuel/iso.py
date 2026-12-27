import numpy as np
# cross-section: half width versus z (rel spinner axis), from the front view table
zz=np.array([1.01,0.957,0.913,0.869,0.825,0.781,0.737,0.693,0.649,0.605,0.561,0.517,0.473,0.429,0.385,0.0,-0.2])
hh=np.array([0.20,0.351,0.415,0.476,0.509,0.541,0.578,0.597,0.608,0.618,0.625,0.640,0.648,0.657,0.661,0.664,0.650])
Y=lambda z: np.interp(-z,-zz,hh)
W=[ # X,Y,Z , image
 (3.57,-0.02,0.50,345,662),(4.23,-0.02,0.885,492,498),(3.77,-0.59,0.45,265,600),(4.37,-0.47,0.78,432,441),
 (3.57,0.02,0.50,376,675),(4.23,0.02,0.885,515,512),(3.77,0.59,0.45,540,754),(4.37,0.47,0.78,642,560),
 (4.05,Y(0.33),0.33,605,750),(4.79,Y(0.44),0.44,770,620),(4.79,Y(0.735),0.735,745,528),(4.47,Y(0.735),0.735,665,570)]
W=np.array(W)
A=np.c_[W[:,:3],np.ones(len(W))]
cx,rx,_,_=np.linalg.lstsq(A,W[:,3],rcond=None); cy,ry,_,_=np.linalg.lstsq(A,W[:,4],rcond=None)
print('x',cx.round(1),'y',cy.round(1)); print('residuals',np.c_[A@cx-W[:,3],A@cy-W[:,4]].round(0).tolist())
from scipy.optimize import fsolve
def inv(u,v,side=-1):
    f=lambda p:[cx@np.array([p[0],side*Y(p[1]),p[1],1])-u, cy@np.array([p[0],side*Y(p[1]),p[1],1])-v]
    s,i,ok,m=fsolve(f,[5.7,0.5],full_output=True); return s.round(3),ok
for nm,u,v in (('exit top front',650,295),('exit top aft',785,220),('exit bottom front',627,407),('exit bottom front2',622,385),('exit bottom aft',735,368),('exit bottom aft2',752,345)):
    print(nm,inv(u,v))
