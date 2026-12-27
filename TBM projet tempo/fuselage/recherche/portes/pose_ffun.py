import numpy as np, io, contextlib
from interieur import *
W,H=1080,1920
CF=np.array([(206.5,660),(202.5,700),(199.5,750),(198,800),(196.8,870),(196.6,940),(196.3,1000),(195.5,1030)]); CA=np.array([(581.7,640),(580.7,700),(579,750),(577.3,800),(574.3,850),(573.4,940),(571.8,1000)])
Y=lambda a,z:Ysec(a,z)*kY
ZS=(-.25,-.35,-.5,-.65,-.8,-.95)
def res(v,log=None,wb=1.):
    c=np.r_[v[:7],0,0]; r=[]
    def P(a,z,y=None): return proj(c,np.array([[a,Y(a,z) if y is None else y,z]]),W,H)[0]
    def add(n,e,s=1.5):
        r.append(e/s)
        if log is not None: log.append('%s %.1f'%(n,e))
    add('Wf',P(5.456,-.355)[0]-40); add('Wa',P(5.725,-.355)[0]-138.3); add('Wt',P(5.59,-.197)[1]-653); add('Wb',P(5.59,-.513)[1]-766.5)
    for z in ZS:
        u=P(5.900,z); add('F%.2f'%z,u[0]-np.interp(u[1],CF[:,1],CF[:,0]),2.); u=P(6.986,z); add('A%.2f'%z,u[0]-np.interp(u[1],CA[:,1],CA[:,0]),2.)
    add('sillF',P(6.03,-1.266)[1]-1055,2); add('sillA',P(6.85,-1.266)[1]-1047.7,2)
    u=P(v[7],-.754); add('btx',u[0]-686.2,2); add('bty',u[1]-877.3,3); r.append((v[7]-7.305)/.015*wb)
    return np.array(r)
def solve(wb=1.):
    b=None
    for x0 in (5.2,6.0,6.8):
        for d in (3.5,5.):
            for f in (1100,1500):
                R=look(np.array([x0,-d,-.8]),(6.9,0,-.95)); c0=np.r_[Rot.from_matrix(R).as_rotvec(),x0,-d,-.8,np.log(f/1000),7.305]
                try: r=least_squares(res,c0,x_scale=[.02]*3+[.2]*3+[.1,.01],loss='soft_l1',f_scale=2,max_nfev=300,kwargs=dict(wb=wb))
                except Exception: continue
                if b is None or r.cost<b.cost: b=r
    return b
if __name__=='__main__':
    for wb in (1.,.2):
        b=solve(wb); v=b.x; log=[]; res(v,log); C=np.linalg.pinv(b.jac.T@b.jac); sd=np.sqrt(np.diag(C)); print('cost %.2f cam arm %.2f left %.2f Z %.2f f %.0f  sd %.2f %.2f %.2f  button %.3f'%(b.cost,v[3],-v[4],v[5],np.exp(v[6])*1000,sd[3],sd[4],sd[5],v[7])); print('  ',' '.join(log)); c=np.r_[v[:7],0,0]
        if wb==1.: np.save('pose_ffun.npy',c)
        def at(u,a,n):
            p,d=ray(c,u,W,H); X=p+d*((a-p[0])/d[0]); return X
        def onleft(u,l):
            p,d=ray(c,u,W,H); return p+d*((l-p[1])/d[1])
        for l in (.60,.63,.66,.70): print('   string tops if left %.2f: fwd outer face arm %.3f, fwd inner %.3f, aft inner %.3f, aft outer face %.3f, Z %.3f'%(l,onleft((248.9,1035),l)[0],onleft((259.1,1035),l)[0],onleft((380.2,1037.5),l)[0],onleft((391.1,1037.5),l)[0],onleft((259,1035),l)[2]))
        # width of the stairs constant between top and lower end -> solve left of the lower end
        for lt in (.62,.66,.70):
            a1=onleft((248.9,1035),lt)[0]; a2=onleft((391.1,1037.5),lt)[0]; b1=at((238.,1181.8),a1,''); w=a2-a1
            g=lambda l:(onleft((388.8,1186),l)[0]-onleft((238.,1183),l)[0])-w
            L=np.linspace(.4,1.6,601); G=np.array([g(l) for l in L]); l0=L[np.argmin(abs(G))]; print('   top left %.2f width %.3f -> lower end: equal width at left %.3f, Z %.3f, arms %.3f %.3f'%(lt,w,l0,onleft((238.,1183),l0)[2],onleft((238.,1183),l0)[0],onleft((388.8,1186),l0)[0]))
