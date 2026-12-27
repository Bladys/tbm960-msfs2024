import numpy as np, sys
from lm import least_squares
from ba import rot,logR
src=sys.argv[1] if len(sys.argv)>1 else 'well/ba1.npz'
Z=np.load(src); X=Z['X'];N=list(Z['N']);ci,pi,keep=Z['ci'],Z['pi'],Z['keep'];cams=Z['cams']
i0=10; R0=rot(cams[i0][:3]); t0=cams[i0][3:]; X=(X@R0.T+t0)      # camera frame of t=410
P={n:X[j] for j,n in enumerate(N)}; nk={n:int((keep&(pi==j)).sum()) for j,n in enumerate(N)}
med=np.median([x[2] for x in X]); 
def umeyama(A,B):
    ma,mb=A.mean(0),B.mean(0); a,b=A-ma,B-mb; U,S,V=np.linalg.svd(b.T@a/len(A)); D=np.diag([1,1,np.sign(np.linalg.det(U@V))]); R=U@D@V; s=np.trace(np.diag(S)@D)/np.mean(np.sum(a*a,1)); return s,R,mb-s*R@ma
K0=dict(aaC=(-.59,.135,1.295),gold=(-.30,-.257,1.95),fkB=(-.30,0,1.06),stL=(-.135,.13,1.47),aaH=(-.62,-.02,1.29))
s,R,t=umeyama(np.array([P[n] for n in K0]),np.array(list(K0.values()))); print('umeyama scale',s,'resid',(s*(R@np.array([P[n] for n in K0]).T).T+t-np.array(list(K0.values()))).round(3).tolist())
def tf(p,x): return np.exp(p[0])*(rot(p[1:4])@np.asarray(x))+p[4:7]
u17=np.array([.292,0,-.956])
def fun(p,full=False):
    q=lambda n: tf(p,P[n]); r=[];lab=[]
    def add(l,v,s_): v=np.atleast_1d(v); r.extend(v/s_); lab.extend([(l,float(a),s_) for a in v])
    for g in('gr1','gr2','gr3','gr6','gr8','gr9'): add(g+' z',q(g)[2],.03)
    add('aaC',q('aaC')-np.array([-.59,.135,1.295]),.03); add('gold',q('gold')-np.array([-.30,-.257,1.95]),.04); add('fkB',q('fkB')-np.array([-.30,0,1.06]),.035); add('stL',q('stL')-np.array([-.135,.13,1.47]),.04)
    for a,b in(('aa1','aa2'),('aa3','aa4'),('pA1','pA2'),('pA4','pA3'),('pB1','pB2'),('pB4','pB3')): add(a+'+'+b+' y',(q(a)+q(b))[1]/2,.025)
    cA=sum(q('pA%d'%k) for k in(1,2,3,4))/4; cB=sum(q('pB%d'%k) for k in(1,2,3,4))/4; d=cB-cA; d/=np.linalg.norm(d); add('strut dir',d-u17,.05)
    H=np.array([q(n) for n in('hR0','hR1','hR2','hR3','hR4','hR5','hR6','hR7','hRm','rv1','rv2','rv3','rv4')]); c=H.mean(0); v=np.linalg.svd(H-c)[2][0]; v=v if v[0]>0 else -v; s_=(.07-c[0])/v[0]; add('hingeR at x=.07 (y,z)',(c+s_*v)[1:]-np.array([-.379,2.076]),.03)
    for h in('hinL0','hinL1','hinL3'): h=q(h); s_=(h[0]-c[0])/v[0]; m=c+s_*v; add('hingeL sym y',h[1]+m[1],.04); add('hingeL sym z',h[2]-m[2],.04)
    return (np.array(r),lab,v) if full else np.array(r)
p0=np.r_[np.log(s),logR(R),t]; best=least_squares(fun,p0,x_scale=[.05,.05,.05,.05,.1,.1,.1],loss='soft_l1',max_nfev=300); p=best.x
r,lab,v=fun(p,True); print('cost %.2f'%best.cost,'scale %.4f (umeyama %.4f)'%(np.exp(p[0]),s)); print(' | '.join('%s %+.3f'%(l,a) for l,a,s_ in lab)); print('hinge dir',v.round(3))
Q={n:tf(p,x) for n,x in P.items()}
for n in N: print('%-6s k%2d  x %7.3f y %7.3f z %7.3f'%(n,nk[n],*Q[n]))
C=[]
for c in cams: r_=rot(c[:3]); w=-r_.T@c[3:]; C.append(tf(p,R0@w+t0))
print('camera',np.array(C).round(2).tolist())
np.savez('well/al.npz',p=p,Q=np.array([Q[n] for n in N]),N=np.array(N),C=np.array(C))
