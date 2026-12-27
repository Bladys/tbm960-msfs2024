import numpy as np
from lm import least_squares
from sfm_core import rot,B
K=dict(aaC=(785,960,-.61,.135,1.29),stL=(752,902,-.135,.13,1.47),gold=(847.5,770,-.27,-.257,1.94),fkB=(838.5,1013,-.31,0,1.05),aaH=(831,948.5,-.63,-.02,1.29),dRf=(858.5,827,.071,-.335,1.699),dLf=(681,884,.073,.337,1.690))
O=np.array([v[:2] for v in K.values()],float); X=np.array([v[2:] for v in K.values()],float)
hinge=[(1104.5,602.5),(1033,644.5),(976.5,682.5),(1156.5,560.5),(1250.6,502.9),(1380,423)]
Bb=np.array([[0,-1,0],[0,0,-1],[1,0,0.]])  # looking forward: cam x = -y(right side of aircraft), cam y=-z, cam z=+x
def proj(p,X,f,k1): P=(np.atleast_2d(X)-p[:3])@(rot(p[3:6])@Bb).T; x=P[:,:2]/P[:,2:]; r2=np.sum(x*x,1); return np.c_[960,540]+f*x*(1+k1*r2)[:,None],P[:,2]
def fun(q):
    p,f,k1=q[:6],q[6],q[7]; uv,z=proj(p,X,f,k1); r=[((uv-O)/12).ravel()]
    # hinge line : right side, y=-.385..-.41 going aft, z slope free q[8] (dz/dx), q[9] lateral slope
    s=np.linspace(-2.6,.0,60); H=np.c_[.07+s,-.385+q[9]*(-s)*-1,2.08+q[8]*s]; hv,hz=proj(p,H,f,k1); ok=hz>.05; hv=hv[ok]
    for h in hinge: d=hv-np.array(h); i=np.argmin(np.sum(d*d,1)); i=min(max(i,1),len(hv)-2); t=hv[i+1]-hv[i-1]; t/=np.linalg.norm(t)+1e-9; r.append([(d[i,0]*t[1]-d[i,1]*t[0])/12])
    r.append([(f-1200)/500,k1/.25,(q[8]-.05)/.05,q[9]/.03]); return np.concatenate(r)
best=None
for x0 in(-2.,-2.8,-3.6):
    for y0 in(-.2,.2,.5):
        for z0 in(1.,1.5,1.9):
            for pt in(0,-.3):
                s=least_squares(fun,[x0,y0,z0,pt,0,0,1200,0,.05,0],x_scale=[.3,.3,.3,.2,.2,.2,200,.1,.05,.03],loss='soft_l1',max_nfev=120)
                if best is None or s.cost<best.cost: best=s; print('cost %.2f'%s.cost,s.x.round(3))
np.save('well/resec.npy',best.x); p=best.x; print((proj(p[:6],X,p[6],p[7])[0]-O).round(1)); sd=np.sqrt(np.diag(best.cov)); print('sd',sd.round(3))
