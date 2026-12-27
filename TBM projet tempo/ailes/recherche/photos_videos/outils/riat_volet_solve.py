"""RIAT 700A : solve again the camera with the flap angle left free (one angle per wing) ; proves whether the flap was at UP (0) or TO (10)
 same data as riat2.py of the 'cotes' topic (read only), only the flap trailing edge is rotated about the axis arm = 5.7339-.0630|Y| , z = TE level - .217 c"""
import sys; sys.dont_write_bytecode=True
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; O='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/'; sys.path.insert(0,C)
import numpy as np, riat as R, riat2 as R2, aile_off as A
from scipy.optimize import least_squares
def zte(y,z0,fl): return R.zq(y,z0,fl)-np.sin(np.radians(2))*.75*A.c(y)
def axe(sg,z0,fl):
    P=[np.array([5.7339-.0630*y,sg*y,zte(y,z0,fl)-.217*A.c(y)]) for y in (.85,5.06)]; u=P[1]-P[0]; return P[0],u/np.linalg.norm(u)
def tourne(X,sg,z0,fl,d):
    """flap down by d degrees"""
    p,u=axe(sg,z0,fl); u=u*sg; v=np.atleast_2d(X)-p; a=np.radians(d); r=v*np.cos(a)+np.cross(u,v)*np.sin(a)+np.outer(v@u,u)*(1-np.cos(a)); return r+p
VOL=('G_BF2','G_BF3','D_BF','D_BF2')
def res(x,tout=False):
    y0=x[:-2]; cam=y0[:7]; z0,fg,fd=y0[7:10]; dg,dd=x[-2:]; X=y0[10:].reshape(-1,3); r=[((X-R.PR)/R.SG).ravel(),((R.proj(cam,X)-R.UV)/R.PS[:,None]).ravel(),[(y0[6]-np.log(58240.))/.03]]; e={}
    for k,(n,sg,P) in R.L.items():
        Y=np.linspace(.9,6.0,2) if k not in VOL else np.array([1.,4.9]); ar=A.LE(Y) if n=='LE' else A.TE(Y); fl=fg if sg<0 else fd
        z=[(R.zq(y,z0,fl)+np.sin(np.radians(2))*.25*A.c(y) if n=='LE' else zte(y,z0,fl)) for y in Y]; Q=np.c_[ar,sg*Y,z]
        if k in VOL: Q=tourne(Q,sg,z0,fl,dg if sg<0 else dd)
        q=R.proj(cam,Q); t=q[1]-q[0]; t/=np.linalg.norm(t); m=(P-q[0])@np.array([-t[1],t[0]]); e[k]=m; r.append(m/1.5/np.sqrt(len(m)/8))
    r.append([(z0-1.0)/.08,(fg-.05)/.1,(fd-.05)/.1])
    for f,y,dz,uv,s in R2.JT:
        ar=A.LE(y)+f*A.c(y); Q=np.array([[ar,-y,R.zinf(ar,y,z0,fg)+dz],[ar,-y-.1,R.zinf(ar,y+.1,z0,fg)+dz],[ar+.1,-y,R.zinf(ar+.1,y,z0,fg)+dz]]); q=R.proj(cam,Q); J=np.stack([(q[1]-q[0])/.1,(q[2]-q[0])/.1],1); d=np.linalg.solve(J,np.array(uv)-q[0]); r.append([d[0]/s])
    return e if tout else np.concatenate([np.ravel(q) for q in r])
if __name__=='__main__':
    x0=np.load(C+'riat_cam2.npy')
    for fixe in (0.,10.,None):
        if fixe is None: f=res; s=np.r_[x0,5.,5.]; sc=np.r_[np.maximum(np.abs(x0),.05),5,5]; q=least_squares(f,s,x_scale=sc,loss='soft_l1',f_scale=2.,max_nfev=400); x=q.x
        else: f=lambda v:res(np.r_[v,fixe,fixe]); q=least_squares(f,x0,x_scale=np.maximum(np.abs(x0),.05),loss='soft_l1',f_scale=2.,max_nfev=400); x=np.r_[q.x,fixe,fixe]
        e=res(x,True); print('flap angle fixed at',fixe,': cost %.2f'%q.cost,'angles L %.1f R %.1f'%tuple(x[-2:]),'z0 flex',np.round(x[7:10],3),{k:round(float(np.mean(v)),1) for k,v in e.items()})
        if fixe is None:
            s_=np.sqrt(np.abs(np.diag(np.linalg.pinv(q.jac.T@q.jac)))); print('   sigma of the two angles',np.round(s_[-2:],1)); np.save(O+'riat_cam_volet_libre.npy',x)
        elif fixe==10.: np.save(O+'riat_cam_volet10.npy',x)
