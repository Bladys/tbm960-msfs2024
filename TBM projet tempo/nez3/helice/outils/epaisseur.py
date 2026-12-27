import sys, importlib.util, numpy as np, math, re
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/"
def charge(p,n):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A=charge(W+"base/cotes.py","a"); B=charge(W+"helice/src/cotes.py","b")
def ep(C,r):
    ex,i=C.section(r,64); P=np.vstack([ex,i]); d=math.radians(float(C.vrillage(r))); y=-P[:,0]*math.sin(d)+P[:,1]*math.cos(d); return y.max()-y.min()
N=[7.0, 7.6, 8.5, 9.5, 10.5, 11.5, 12.5, 14.5, 16.5, 19.5, 22.5, 26.5, 30.5, 34.5, 38.5, 42.5, 45.5]
T=[1.0, 1.0, .885, .675, .492, .356, .270, .192, .152, .116, .094, .0745, .062, .054, .048, .044, .041]
f=lambda r: float(np.interp(r,[8.0,8.5,9.5,10.5,11.5,12.5,14.5,16.5,19.5,22.5],[1,.99,.95,.90,.86,.85,.88,.93,.98,1]))
cible={r:ep(A,r)*f(r) for r in N if 8<r<20}
for it in range(25):
    B.epaisseur=B._pchip(N,T); B._CORDES.clear()
    T=[t*(cible[r]/ep(B,r))**.8 if r in cible else t for r,t in zip(N,T)]
print([round(t,4) for t in T]); B.epaisseur=B._pchip(N,[round(t,3) if t>.1 else t for t in T]); B._CORDES.clear()
for r in (7.5,8,8.5,9,9.5,10,10.5,11,11.5,12,12.5,13,14,15,16,17,18,20,22): print("%5.1f  base %.2f  nouveau %.2f  %+.0f %%"%(r,ep(A,r),ep(B,r),100*(ep(B,r)/ep(A,r)-1)))
