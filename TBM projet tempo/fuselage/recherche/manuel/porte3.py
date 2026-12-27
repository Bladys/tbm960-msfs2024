import numpy as np, sys
from scipy.optimize import least_squares
src=open('porte.py').read()
a=src.index('# --- fuselage section'); b=src.index('win=None'); exec(src[a:b])
aft_in=np.array([(118.65,147.11),(120.31,151.55),(121.71,156.09),(122.61,160.6),(123.16,165.19),(123.52,169.36),(123.77,175.35),(123.79,181.44),(123.66,187.52),(123.28,192.78),(122.5,198.01)])
# window outline: straight sides and extremes read from the vector list (bbox 52.45,184.97 - 68.62,208.90)
win=np.array([(55.17,188.75),(57.8,187.12),(60.48,185.5),(62.08,184.97),(63.88,185.5),(65.41,188.0)])
def dist(pts,C):
    A=C[:-1]; D=C[1:]-A; LL=np.maximum((D**2).sum(1),1e-12)
    t=np.clip(((pts[:,None]-A[None])*D[None]).sum(2)/LL,0,1)
    q=A[None]+D[None]*t[...,None]
    return np.sqrt(((pts[:,None]-q)**2).sum(2)).min(1)
def geom(Xf,zt,W,H):
    z=np.linspace(zt,zt-H,40)
    F=np.c_[np.full(40,Xf),Yc(z,Xf),z]; A=np.c_[np.full(40,Xf+W),Yc(z,Xf+W),z]
    x=np.linspace(Xf,Xf+W,12); T=np.c_[x,Yc(np.full(12,zt),x),np.full(12,zt)]
    w,h,r=.13,.155,.06; q=[]
    for cx,cz,a0 in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for t in np.radians(np.linspace(a0,a0+90,6)): q.append((5.785+cx+r*np.cos(t),cz+r*np.sin(t)+.60))
    q=np.array(q+[q[0]]); return F,A,T,np.c_[q[:,0],Yc(q[:,1],q[:,0]),q[:,1]]
def fit(af,free):
    def R_(p):
        W,H=(p[8],p[9]) if free else (1.08,1.19)
        c=[proj(p,g) for g in geom(p[6],p[7],W,H)]
        return np.r_[dist(fwd,c[0]),dist(af,c[1]),dist(top,c[2]),dist(win,c[3])]
    lo=[50,np.radians(30),np.radians(15),np.radians(-8),-60,100,5.85,.78]+([.9,1.0] if free else []); hi=[90,np.radians(65),np.radians(50),np.radians(8),200,400,6.25,.985]+([1.35,1.4] if free else [])
    best=None
    for S0,a0,e0 in ((69,48,32.8),(66,52,30),(72,45,36)):
        p0=np.array([S0,np.radians(a0),np.radians(e0),0.0,0,0,6.055,.91]+([1.08,1.19] if free else []))
        q=proj(p0,np.array([[5.785,Yc(.6,5.785),.6]]))[0]; p0[4]=60.5-q[0]; p0[5]=196.9-q[1]
        s=least_squares(R_,p0,bounds=(lo,hi),x_scale=([10,.2,.2,.05,10,10,.1,.1]+([.1,.1] if free else [])),max_nfev=150)
        if best is None or s.cost<best.cost: best=s
    p=best.x; R=R_(p); W,H=(p[8],p[9]) if free else (1.08,1.19)
    print('S %.2f pt/m  a %.1f  e %.1f  roll %.2f  Xf %.3f  Xr %.3f  ztop %.3f  zsill %.3f'%(p[0],np.degrees(p[1]),np.degrees(p[2]),np.degrees(p[3]),p[6],p[6]+W,p[7],p[7]-H),end='  ')
    n=np.cumsum([len(fwd),len(af),len(top),len(win)])
    print(' '.join('%s %.2f/%.2f pt'%(nm,np.sqrt((R[i:j]**2).mean()),R[i:j].max()) for nm,i,j in zip(('fwd','aft','top','win'),np.r_[0,n[:-1]],n)),flush=True)
    return p
import time; t=time.time()
print('outer aft line, fixed size'); pa=fit(aft,False)
print('inner aft line, fixed size'); pb=fit(aft_in,False)
print('inner, free size'); pc=fit(aft_in,True)
np.save('porte_pa.npy',pa); np.save('porte_pb.npy',pb); print('time',time.time()-t)
