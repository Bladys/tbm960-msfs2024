"""is the flap of the RIAT 700A retracted ? compare the aileron trailing edge with the flap trailing edge, in the solution of the 'cotes' topic (read only)"""
import sys; sys.dont_write_bytecode=True
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; sys.path.insert(0,C)
import numpy as np, riat as R, aile_off as A
x=np.load(C+'riat_cam2.npy'); e=R.res(x,True)
for k in e:
    if k!='racine BA': print(k,'mean %.1f px sd %.1f'%(np.mean(e[k]),np.std(e[k])))
cam=x[:7]; z0,fg,fd=x[7:10]
def zi(ar,y,fl): return R.zinf(ar,y,z0,fl)
def aft(uv,sg,fl,dz=0.):
    # intersection with the horizontal strip at the trailing edge height : solve (arm,Y) with z = zq - ... on the lower skin extended
    q=np.array([5.8,sg*3.]);
    for _ in range(40):
        def f(q):
            y=abs(q[1]); z=R.zq(y,z0,fl)-np.sin(np.radians(2))*(q[0]-A.LE(y)-.25*A.c(y))+dz; return R.proj(cam,[[q[0],q[1],z]])[0]-uv
        r=f(q); J=np.stack([(f(q+[1e-3,0])-r)/1e-3,(f(q+[0,1e-3])-r)/1e-3],1); q=q-np.linalg.solve(J,r)
        if abs(r).max()<1e-3: break
    return q
for k,(n,sg,P) in R.L.items():
    if n!='TE': continue
    fl=fg if sg<0 else fd; Q=np.array([aft(p,sg,fl) for p in P[::max(1,len(P)//12)]]); y=abs(Q[:,1]); d=Q[:,0]-A.TE(y)
    print(k,'|Y|',np.round(y,2).tolist()); print('     arm - official TE (mm)',np.round(1000*d).astype(int).tolist())
