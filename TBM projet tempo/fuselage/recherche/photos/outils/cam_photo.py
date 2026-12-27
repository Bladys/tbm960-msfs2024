# Camera resection of a side photo of a real TBM 960, then door angles. Frame: X aft from nose tip, Y left, Z up (render attitude)
import numpy as np, sys
from scipy.optimize import least_squares
R=np.load(__file__.replace("cam_photo.py","cam_rendu.npy"))
def basis(yaw,pit,rol):
    r=np.array([1,0,0.]);u=np.array([0,0,1.]);w=np.array([0,-1,0.])
    c,s=np.cos(yaw),np.sin(yaw); r1=c*r-s*w; w1=c*w+s*r
    c,s=np.cos(pit),np.sin(pit); w2=c*w1+s*u; u2=c*u-s*w1
    c,s=np.cos(rol),np.sin(rol); return c*r1+s*u2, c*u2-s*r1, w2
def proj(P,C,yaw,pit,rol,f,cx,cy):
    r,u,w=basis(yaw,pit,rol); d=np.asarray(P,float)-C; z=d@w; return np.array([cx+f*(d@r)/z, cy-f*(d@u)/z])
def ray(x,y,C,yaw,pit,rol,f,cx,cy):
    r,u,w=basis(yaw,pit,rol); d=w+((x-cx)/f)*r+((cy-y)/f)*u; return C,d/np.linalg.norm(d)
def rend_Z(x,y,Y):
    C,d=ray(x,y,R[:3],R[3],R[4],0,R[5],1200,675); t=(Y-C[1])/d[1]; return (C+t*d)
zF=rend_Z(2205,536,2.46); zG=rend_Z(1172,586,6.41); zH=rend_Z(786.5,735,4.497)
print("from render: tailplane tip TE",zF.round(3)," winglet TE tip",zG.round(3)," pod nose",zH.round(3))
def solve(name,ctl,f0,sf,cx,cy,C0,yaw0):
    def res(p,full=False):
        C=p[:3]; e=[]
        for n,P,uv,sg in ctl:
            P=[p[7] if v=="zm" else p[8] if v=="zn" else v for v in P]
            q=proj(P,C,p[3],p[4],p[5],p[6],cx,cy); e.append((n,(q[0]-uv[0]),(q[1]-uv[1]),sg))
        if full: return e
        return np.array([v for n,a,b,s in e for v in (a/s,b/s)]+[(p[6]-f0)/sf,(p[7]+1.10)/0.25,(p[8]+1.10)/0.25])
    r=least_squares(res,[*C0,yaw0,0,0,f0,-1.1,-1.1],loss="soft_l1",x_scale=[1,1,1,.1,.1,.1,200,.1,.1],max_nfev=5000)
    p=r.x; print("\n==",name,"cost",round(r.cost,2)); print("camera X %.2f Y %.2f Z %.2f | yaw %.2f pitch %.2f roll %.2f deg | f %.0f px (nominal %.0f) | hub z main %.3f nose %.3f"%(*p[:3],*np.degrees(p[3:6]),p[6],f0,p[7],p[8]))
    for n,a,b,s in res(p,True): print("   %-22s dx %+6.1f dy %+6.1f px (tol %.0f)"%(n,a,b,s))
    J=r.jac; dof=max(1,J.shape[0]-J.shape[1]); cov=np.linalg.pinv(J.T@J)*max(1,2*r.cost/dof); return p,cov
if __name__=="__main__":
    W=3840; f0=33/36*W
    ctl=[("fin TE top",(10.63,0,2.69),(3342,494),5),("horn joint top",(9.99,0,2.69),(3200,484),5),("horn rear corner",(10.23,0,2.465),(3259,548),6),("horn front low",(9.86,0,2.475),(3174,540),6),("boot low front",(8.40,0,1.27),(2809,852),8),
         ("nose tip",(0,0,0),(303,1178),6),("window 1",(4.56,0.60,0.53),(1853,1016),6),("window 2",(5.17,0.60,0.52),(2034.2,1024.2),6),
         ("tailplane tip TE",(10.30,2.46,float(zF[2])),(3772.6,964),12),("winglet TE tip",(5.115,6.41,float(zG[2])),(3192.7,923.7),25),("pod nose",(3.335,4.497,float(zH[2])),(1789.8,1300),20),
         ("right main hub",(4.555,-1.87,"zm"),(1682.3,1457.9),10),("nose hub",(1.69,0.10,"zn"),(914.9,1565.2),12)]
    p,cov=solve("F-HAHF EB237651",ctl,f0,60,1920,1280,[6,12,0],0.0)
    np.save(__file__.replace("cam_photo.py","cam_hahf.npy"),p)
    print("1-sigma camera",np.sqrt(np.diag(cov))[:7].round(3))
