import numpy as np
from pose_ffun import *
import pose4 as q
def res2(v,log=None,wb=1.,sphi=2.):
    c=np.r_[v[:7],0,0]; r=[]
    def P(a,z,y=None): return proj(c,np.array([[a,Y(a,z) if y is None else y,z]]),W,H)[0]
    def add(n,e,s=2.):
        r.append(e/s)
        if log is not None: log.append('%s %.1f'%(n,e))
    add('Wf',P(5.456,-.355)[0]-40); add('Wa',P(5.725,-.355)[0]-138.3); add('Wt',P(5.59,-.197)[1]-653); add('Wb',P(5.59,-.513)[1]-766.5)
    for z in ZS:
        u=P(5.900,z); add('F%.2f'%z,u[0]-np.interp(u[1],CF[:,1],CF[:,0]),2.5); u=P(6.986,z); add('A%.2f'%z,u[0]-np.interp(u[1],CA[:,1],CA[:,0]),2.5)
    add('sillF',P(6.03,-1.266)[1]-1055,3); add('sillA',P(6.85,-1.266)[1]-1047.7,3)
    u=P(v[7],-.754); add('btx',u[0]-686.2,2.5); add('bty',u[1]-877.3,3); r.append((v[7]-7.305)/.015*wb)
    o=dict(phi=v[8],dyb=0,kY=kY); d=lambda a,z:proj(c,np.array([q.cabin(a,z,o)]),W,H)[0]
    u=d(5.905,-1.262); add('DFx',u[0]-140.5,3); add('DFy',u[1]-297.5,3); u=d(6.983,-1.262); add('DAx',u[0]-612,3); add('DAy',u[1]-373,3)
    for a,x,y in ((6.187,266,334),(6.532,414,366),(6.824,541,390)): u=d(a,-1.245); add('hook%.1f'%a,u[0]-x,4)
    r.append((v[8]-np.radians(107.2))/np.radians(sphi)); return np.array(r)
def solve2(**k):
    b=None
    for x0 in (5.8,6.5,7.2):
        for d in (3.5,5.):
            for f in (1100,1500):
                R=look(np.array([x0,-d,-.8]),(6.9,0,-.95)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),x0,-d,-.8,np.log(f/1000),7.305,1.87]
                r=least_squares(res2,c0,x_scale=[.02]*3+[.2]*3+[.1,.01,.03],loss='soft_l1',f_scale=2,max_nfev=300,kwargs=k)
                if b is None or r.cost<b.cost: b=r
    return b
if __name__=='__main__':
    for k in (dict(wb=1.,sphi=2.),dict(wb=.2,sphi=6.)):
        b=solve2(**k); v=b.x; log=[]; res2(v,log); C=np.linalg.pinv(b.jac.T@b.jac); sd=np.sqrt(np.diag(C)); print('cost %.2f cam arm %.2f left %.2f Z %.2f f %.0f  sd %.2f %.2f %.2f  button arm %.3f opening %.1f deg +-%.1f'%(b.cost,v[3],-v[4],v[5],np.exp(v[6])*1000,sd[3],sd[4],sd[5],v[7],np.degrees(v[8]),np.degrees(sd[8]))); print('  ',' '.join(log)); c=np.r_[v[:7],0,0]
        if k['wb']==1.: np.save('pose_ffun.npy',v)
        onleft=lambda u,l:(lambda p,d:p+d*((l-p[1])/d[1]))(*ray(c,u,W,H))
        for l in (.60,.65,.70): print('   string tops if left %.2f: fwd %.3f-%.3f, aft %.3f-%.3f, Z %.3f %.3f'%(l,onleft((248.9,1035),l)[0],onleft((259.1,1035),l)[0],onleft((380.2,1037.5),l)[0],onleft((391.1,1037.5),l)[0],onleft((254,1035),l)[2],onleft((386,1037.5),l)[2]))
        for l in (.8,.9,1.0,1.1): print('   string lower ends if left %.2f: fwd outer %.3f, aft outer %.3f, Z %.3f %.3f'%(l,onleft((238,1183),l)[0],onleft((388.8,1186),l)[0],onleft((238,1183),l)[2],onleft((388.8,1186),l)[2]))
        for l in (.9,1.0,1.1,1.2): print('   bottom nosing if left %.2f: arms %.3f %.3f Z %.3f %.3f length %.3f'%(l,onleft((247.7,1235.7),l)[0],onleft((375,1235.7),l)[0],onleft((247.7,1235.7),l)[2],onleft((375,1235.7),l)[2],np.linalg.norm(onleft((247.7,1235.7),l)-onleft((375,1235.7),l))))
        for l in (.7,.8,.9): print('   middle nosing if left %.2f: arms %.3f %.3f Z %.3f %.3f'%(l,onleft((254,1126),l)[0],onleft((379.5,1126),l)[0],onleft((254,1126),l)[2],onleft((379.5,1126),l)[2]))
