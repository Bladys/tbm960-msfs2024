"""camera reelle de la photo de face AOPA (perspective) : points du fuselage, de la queue et des roues ; repere bras m, Y droite +, Z au-dessus du sol du plan"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, aile_off as A
from scipy.optimize import least_squares
OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; W,H=6590,4472
Q={'pneu D bas':((5.19,1.94,.0),(.02,.008,.012),(2763,2734),1.5),'pneu G bas':((5.19,-1.94,.0),(.02,.008,.012),(3886,2749),1.5),'pneu AV bas':((2.28,0,.0),(.02,.01,.012),(3310,2750),1.5),
 'derive sommet':((11.0,0,4.350),(.15,.01,.012),(3361,1627),2),'plan fixe D':((10.55,2.494,2.478),(.15,.006,.02),(2655,2127),2),'plan fixe G':((10.55,-2.494,2.478),(.15,.006,.02),(4051,2151),2),
 'casserole axe':((1.15,0,1.499),(.08,.01,.015),(3309,2332),2.5),'winglet D':((5.60,6.4165,2.15),(.05,.004,.30),(1468.5,2149),1.5),'winglet G':((5.60,-6.4165,2.15),(.05,.004,.30),(5194.5,2199),1.5)}
K=list(Q); PR=np.array([Q[k][0] for k in K]); SG=np.array([Q[k][1] for k in K]); UV=np.array([Q[k][2] for k in K],float); PS=np.array([Q[k][3] for k in K])
def rot(a):
    yaw,pit,rol=a; f=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
# regard vers +bras (vers la queue), droite de l'image = r = f x z ; f=+bras, z up : r = (0*1-0*0, 0*0-1*1,0) = -Y : la gauche de l'avion est bien a droite de l'image
def proj(p,X):
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6]); return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
def res(x):
    X=x[7:].reshape(-1,3); return np.r_[((X-PR)/SG).ravel(),((proj(x[:7],X)-UV)/PS[:,None]).ravel(),(x[2]-1.7)/1.0,x[1]/3.]
def resoudre():
    b=None
    for D in (40,70,110,160):
        F=D/(3.4439e-3); x0=np.r_[[5.2-D,0,1.6],0,0,np.radians(.77),np.log(F),PR.ravel()]; s=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.02),max_nfev=4000)
        if b is None or s.cost<b.cost: b=s
    return b
if __name__=='__main__':
    s=resoudre(); x=s.x; np.save(OUT+'face_cam.npy',x); sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac))); X=x[7:].reshape(-1,3)
    print('chi2 %.1f'%(2*s.cost),'camera bras %.1f (%.1f) y %.2f (%.2f) z %.2f (%.2f) yaw %.2f tangage %.2f (%.2f) roulis %.2f f %.0f'%(x[0],sd[0],x[1],sd[1],x[2],sd[2],*np.degrees([x[3],x[4],sd[4],x[5]]),np.exp(x[6])))
    for k,q,a,b,e in zip(K,X,proj(x[:7],X),UV,sd[7:].reshape(-1,3)): print('  %-14s bras %.3f y %.3f z %.3f (+-%.3f)  px %.1f %.1f'%(k,*q,e[2],*(a-b)))
