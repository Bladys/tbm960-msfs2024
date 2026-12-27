import sys, numpy as np, importlib.util
from scipy.optimize import least_squares
B=sys.argv[1]
def load(n):
    sp=importlib.util.spec_from_file_location(n,B+'/'+n+'.py'); m=importlib.util.module_from_spec(sp); sys.argv=[n,B]; sp.loader.exec_module(m); return m
c3=load('camera_rendu3'); c2=c3.c2; top,lo=c2.top,c2.lo
np.set_printoptions(suppress=True,precision=3,linewidth=190); R=[]
rng=np.random.default_rng(1)
for f in (1600,1700,1750,1800,1850,1866.7,1900,1950,2000,2050,2100,2200):
    n,c=[s for s in c3.pose(f) if s[0][2]>0 and s[0][0]>0][0]
    def res(q):
        v=c3.params(f,n,c,*q); pol=[p for p in c2.silh(v) if len(p)>3]
        if not pol: return np.full(len(top)+len(lo),50.)
        e2=np.min([c2.dist(top,p) for p in pol],axis=0); e3=np.clip(np.min([c2.dist(lo,p) for p in pol],axis=0),0,5)*.3
        return np.r_[e2,e3]
    best=None
    for k in range(10):
        q0=np.array([rng.uniform(5.3,5.8),rng.uniform(-3.4,-2.),rng.uniform(5.2,6.8),rng.uniform(2.1,3.),rng.uniform(4.5,6.8)])
        s=least_squares(res,q0,bounds=([4,-5,4,1.8,3],[7,0,8,5,8]),x_scale=[.2,.3,.4,.4,.4],loss='soft_l1',max_nfev=120)
        if best is None or s.cost<best.cost: best=s
    v=c3.params(f,n,c,*best.x); r=res(best.x); R.append((best.cost,v))
    print(f,'al %.2f be %.2f'%(np.degrees(v[4]),np.degrees(v[5])),'cout %.2f'%best.cost,'rms haut %.2f bas %.2f'%(np.sqrt((r[:len(top)]**2).mean()),np.sqrt((r[len(top):]**2).mean())/.3),'R,zr,W,n,rm',best.x,'u,v,zw',v[1:4],flush=True)
R.sort(key=lambda t:t[0]); np.save(B+'/cam_rendu4.npy',R[0][1])
