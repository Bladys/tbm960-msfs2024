import numpy as np
from lm import least_squares
from ba import rot
from fba import FBA
Z=np.load('well/ba1.npz'); X=Z['X'];N=list(Z['N']);ci,pi,uv,keep=Z['ci'],Z['pi'],Z['uv'],Z['keep'];cams=Z['cams'];I=Z['I']
P={n:X[j] for j,n in enumerate(N)}; nk={n:int((keep&(pi==j)).sum()) for j,n in enumerate(N)}
def tf(p,x): return np.exp(p[0])*(rot(p[1:4])@np.asarray(x))+p[4:7]
u17=np.array([.292,0,-.956])
def fun(p,full=False):
    q=lambda n: tf(p,P[n]); r=[];lab=[]
    def add(l,v,s): v=np.atleast_1d(v); r.extend(v/s); lab.extend([(l,float(a),s) for a in v])
    for g in('gr1','gr2','gr3','gr6','gr8','gr9'): add(g+' z',q(g)[2],.025)
    add('aaC',q('aaC')-np.array([-.59,.135,1.295]),.03)
    add('gold',q('gold')-np.array([-.30,-.257,1.95]),.04)
    add('fkB',q('fkB')-np.array([-.30,0,1.06]),.035)
    for a,b in(('aa1','aa2'),('aa3','aa4'),('pA1','pA2'),('pA4','pA3'),('pB1','pB2'),('pB4','pB3'),('trn1','trn2')): add(a+'+'+b+' y',(q(a)+q(b))[1]/2,.025)
    cA=sum(q('pA%d'%k) for k in(1,2,3,4))/4; cB=sum(q('pB%d'%k) for k in(1,2,3,4))/4; d=cB-cA; d/=np.linalg.norm(d); add('strut dir',d-u17,.04)
    # hinge line right through (.07,-.379,2.076)
    H=np.array([q(n) for n in('hR0','hR1','hR2','hR3','hR4','hR5','hR6','hR7','hRm','rv1','rv2','rv3','rv4')]); c=H.mean(0); v=np.linalg.svd(H-c)[2][0]; v=v if v[0]>0 else -v; s=(.07-c[0])/v[0]; add('hingeR at x=.07 (y,z)',(c+s*v)[1:]-np.array([-.379,2.076]),.03)
    HL=np.array([q(n) for n in('hinL0','hinL1','hinL3')]); 
    for h in HL: s=(h[0]-c[0])/v[0]; m=c+s*v; add('hingeL sym y',h[1]+m[1],.04); add('hingeL sym z',h[2]-m[2],.04)
    return (np.array(r),lab) if full else np.array(r)
best=None; rng=np.random.default_rng(0)
A=np.array([P[n] for n in('aaC','gold','fkB','gr1','gr3','gr6','hR7')]); 
for k in range(60):
    w=rng.normal(size=3); w*=rng.uniform(0,np.pi)/np.linalg.norm(w); s0=np.log(.6/np.linalg.norm(P['aaC']-P['fkB'])*.5)
    p0=np.r_[s0,w,np.array([-.5,0,1.3])-np.exp(s0)*(rot(w)@P['aaC'])]
    s=least_squares(fun,p0,x_scale=[.2,.3,.3,.3,.5,.5,.5],loss='soft_l1',max_nfev=200)
    if best is None or s.cost<best.cost-1e-6: best=s; print(k,'cost %.2f'%s.cost,s.x.round(3))
p=best.x; r,lab=fun(p,True)
for l,v,s in lab: print('  %-22s %+.3f (sigma %.3f)'%(l,v,s))
Q={n:tf(p,x) for n,x in P.items()}
print('scale',np.exp(p[0]))
for n in N: print('%-6s k%2d  x %7.3f y %7.3f z %7.3f'%(n,nk[n],*Q[n]))
R=[rot(c[:3]) for c in cams]; C=np.array([tf(p,-r.T@c[3:]) for r,c in zip(R,cams)]); print('camera positions',C.round(2).tolist())
np.savez('well/al.npz',p=p,Q=np.array([Q[n] for n in N]),N=np.array(N),C=C)
