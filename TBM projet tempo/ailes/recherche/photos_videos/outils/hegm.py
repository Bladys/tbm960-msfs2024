"""camera of the F-HEGM photo (TBM 910, 5760x3840, 105 mm) from the boot screws of the LEFT wing ; frame: arm (aft), Y (left +), z up (quarter chord z=0 at Y=0, dihedral 6.5) ; wing = official planform + NACA 430 (cotes/aile_off.py, read only)"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/")
import numpy as np, aile_off as A
from scipy.optimize import least_squares
W,H=5760,3840; F0=105/36*5760
S=[(3.469,22.5,1765,6),(3.564,268,1738,3),(3.66,518,1711,3),(3.746,756,1685,3),(3.835,1003,1659,3),(3.921,1252,1631.5,3),(4.01,1513.5,1605,3),(4.725,3875.5,1358.5,2),(4.814,4203,1323,2),(4.902,4540.5,1288,2),(4.991,4887.5,1251.3,2),(5.09,5286,1211.7,2),(5.188,5699,1167.3,2)]
I=[(135.7,2241.5),(382.5,2219.5),(634,2193.5),(893.7,2168.5),(1156,2143.5),(3770,1887),(4104.5,1854),(4453.5,1820),(4811.7,1785.7),(5180,1750),(5562,1712)]
YS=np.array([s[0] for s in S]); UVS=np.array([s[1:3] for s in S],float); PS=np.array([s[3] for s in S],float); UVI=np.array(I)
YT=np.linspace(2.5,6.0,36); AR=np.linspace(-.004,1.0,1500); TS=[];TI=[]
for y in YT:
    (au,zu),(al,zl)=A.section(y,6.5,2.,0.,n=1201); i=au.argmin(); l0=min(au.min(),al.min())
    TS.append(np.interp(AR,(au[i:]-A.LE(y)),zu[i:],left=np.nan)); j=al.argmin(); TI.append(np.interp(AR,(al[j:]-A.LE(y)),zl[j:],left=np.nan))
TS=np.array(TS);TI=np.array(TI)
def z_sur(T,d,y):
    y=np.asarray(y,float); d=np.asarray(d,float); i=np.clip((y-2.5)/.1,0,34.999); i0=i.astype(int); a=i-i0; j=np.clip((d+.004)/(1.004)*1499,0,1498.99); j0=j.astype(int); b=j-j0
    g=lambda k:(1-b)*T[k,j0]+b*T[k,j0+1]; return (1-a)*g(i0)+a*g(i0+1)
def rot(a):
    yaw,pit,rol=a; f=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
M=np.diag([1.,-1.,1.])   # image is seen with Y left positive : arm aft, Y left, z up is LEFT-handed -> flip
def proj(p,X):
    d=((np.atleast_2d(X)-p[:3])@M)@rot(p[3:6]).T; F=F0*np.exp(p[6]); return np.c_[W/2+p[7]+F*d[:,0]/d[:,2],H/2+p[8]-F*d[:,1]/d[:,2]]
def pts(x):
    a0,b0=x[9:11]; ds=a0+.0203*YS-A.LE(YS); Xs=np.c_[a0+.0203*YS,YS,z_sur(TS,ds,YS)]; YI=x[12:12+len(I)]; Xi=np.c_[A.LE(YI)+b0,YI,z_sur(TI,np.full(len(YI),b0),YI)]; return Xs,Xi
def res(x):
    Xs,Xi=pts(x); return np.concatenate([((proj(x,Xs)-UVS)/PS[:,None]).ravel(),((proj(x,Xi)-UVI)/3.).ravel(),[x[6]/.015,x[7]/40,x[8]/40,(x[9]-4.425)/.015,(x[10]-.030)/.010]])
def resoudre(v=True):
    best=None; YI0=np.interp(UVI[:,0],UVS[:,0],YS)
    for th in np.radians((25,35,45,55,65)):
        for el in np.radians((-2,6,12)):
            D=3.6; c=np.array([4.42,4.4,.62])+D*np.array([-np.cos(th)*np.cos(el),np.sin(th)*np.cos(el),np.sin(el)]); yaw=th; pit=-el   # view aft (+arm) and inboard : in flipped frame y'=-Y so inboard = +y'
            x0=np.r_[c,yaw,pit,0,0,0,0,4.425,.030,0,YI0]; q=least_squares(res,x0,x_scale=np.r_[1,1,1,.1,.1,.1,.02,40,40,.02,.01,1,np.full(len(I),.1)],loss='soft_l1',f_scale=2.,max_nfev=300)
            if best is None or q.cost<best.cost: best=q
    x=best.x
    if v:
        Xs,Xi=pts(x); print('cost %.2f'%best.cost,'cam arm/Y/z',np.round(x[:3],3),'yaw pit rol',np.round(np.degrees(x[3:6]),2),'F %.0f (%.3f)'%(F0*np.exp(x[6]),np.exp(x[6])),'pp',np.round(x[7:9],1),'A0 %.4f dl %.4f'%(x[9],x[10]))
        print('dist to radome %.2f m'%np.linalg.norm(x[:3]-[4.3,4.52,.6])); print('upper res px',np.round(proj(x,Xs)-UVS,1).tolist()); print('lower res px',np.round(proj(x,Xi)-UVI,1).tolist()); print('lower screws Y',np.round(x[12:],3))
        J=best.jac; C=np.linalg.pinv(J.T@J); print('sd cam m',np.round(np.sqrt(np.diag(C))[:3],3),'ang deg',np.round(np.degrees(np.sqrt(np.diag(C))[3:6]),2))
    return x
def ray(x,uv):
    F=F0*np.exp(x[6]); uv=np.atleast_2d(uv).astype(float); d=np.c_[(uv[:,0]-W/2-x[7])/F,-(uv[:,1]-H/2-x[8])/F,np.ones(len(uv))]; return x[:3],(d@rot(x[3:6]))@M
if __name__=='__main__':
    x=resoudre(); np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam.npy',x)
