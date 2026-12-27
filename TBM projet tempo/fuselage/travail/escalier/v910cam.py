# camera de v910_marche.jpg (TBM 910, image de video 1080x1920, recadrage a 230;1019 agrandi 3,4 fois), calee sur le marchepied deploye du module
import sys, math, numpy as np; sys.path.insert(0,"."); from pj import *
from scipy.optimize import least_squares
CX,CY=(540-230)*3.4,(960-1019)*3.4
_dj=lambda b:np.array([-math.sin(math.radians(b)),-math.cos(math.radians(b))]); _nj=lambda b:np.array([math.cos(math.radians(b)),-math.sin(math.radians(b))])
C2,B2J,B3J,PLI,L3J,HJ=.90,1.5,20.3,4.66,5.50,.78
J0=np.array([-C2,-1.2]); J1=J0+_dj(B2J)*(PLI-1.2)/math.cos(math.radians(B2J)); J2=J1+_dj(B3J)*L3J; d3,n3=_dj(B3J),_nj(B3J); d2,n2=_dj(B2J),_nj(B2J); m=_nj((B2J+B3J)/2)*HJ/math.cos(math.radians((B3J-B2J)/2))
def Rm(r):
    az,el,ro=r; f=np.array([-math.cos(el)*math.cos(az),-math.sin(el),math.cos(el)*math.sin(az)]); rt=np.cross(f,(0,1,0)); rt/=np.linalg.norm(rt); up=np.cross(rt,f); c,s=math.cos(ro),math.sin(ro)
    return np.array([c*rt+s*up,s*rt-c*up,f])
def pr(q,X): Y=(np.atleast_2d(X)-q[:3])@Rm(q[3:6]).T; return np.stack([CX+q[6]*Y[:,0]/Y[:,2],CY+q[6]*Y[:,1]/Y[:,2]],1)
bout=J2+.36*d3
PT=[(mt([-.37,-10.86,2.3325]),(413,358),5),(mt([-.37,-10.86,1.7775]),(452,356),5),
    (jb([*(bout+n3*HJ),2.895]),(428,1702),6),(jb([*(bout+n3*HJ),2.395]),(467,1700),6),(jb([*(bout+n3*HJ),-2.395]),(816,1637),6),(jb([*(bout+n3*HJ),-2.895]),(851,1632),6),
    (jb([*(J1+m),-2.395]),(780,1136),6),(jb([*(J1+m),-2.895]),(809,1126),6)]
A=K.MP_A; NZ=np.array([A[0]+3.03,-10.90]); nez=lambda z,a:F.applique(K.MP_T,(NZ[0]+.35*math.cos(math.radians(a)),NZ[1]+.35*math.sin(math.radians(a)),z))
# lignes : (point a, point b dans H, [(x,y)...], sigma)
xq=lambda y,z: jb([*(J0+d2*(-1.2-y)/math.cos(math.radians(B2J))+n2*HJ),z])
LG=[(xq(-2,2.895),xq(-4.4,2.895),[(400,940),(404,1040),(407,1100)],4),(xq(-2,2.395),xq(-4.4,2.395),[(433,940),(438,1040),(441,1100)],4),
    (xq(-2,-2.395),xq(-4.4,-2.395),[(759,940),(768,1020),(775,1090)],4),(xq(-2,-2.895),xq(-4.4,-2.895),[(793,940),(802,1020),(808,1090)],4),
    (jb([*(J1+m+d3*.6),2.895]),jb([*(J1+m+d3*4.5),2.895]),[(422,1420),(424,1500)],4),(jb([*(J1+m+d3*.6),2.395]),jb([*(J1+m+d3*4.5),2.395]),[(455,1420),(458,1500)],5),
    (jb([*(J1+m+d3*.6),-2.395]),jb([*(J1+m+d3*4.5),-2.395]),[(797,1420),(805,1500)],5),(jb([*(J1+m+d3*.6),-2.895]),jb([*(J1+m+d3*4.5),-2.895]),[(829,1420),(836,1500)],5),
    (mt([-.37,-9.8,2.3325]),mt([-.37,-3,2.3325]),[(415,420),(419,520)],5),(mt([-.37,-9.8,-2.3325]),mt([-.37,-3,-2.3325]),[(752,440)],5)]
def res(q,tout=False):
    R=[(pr(q,X)[0]-np.array(p))/s for X,p,s in PT]
    for a,b,P,s in LG:
        u,v=pr(q,np.array([a,b])); R.append(np.array([(x-(u[0]+(y-u[1])*(v[0]-u[0])/(v[1]-u[1])))/s for x,y in P]))
    n=pr(q,np.array([nez(-2.3445,30),nez(1.7655,30)])); R.append((n-np.array([(757,360),(452,384)])).ravel()/np.array([5,8,5,8])); R.append([(q[6]-2350)/150]); return R if tout else np.concatenate([np.ravel(x) for x in R])
if __name__=="__main__":
    B=None
    for az in (-.6,-.3,0,.3,.6):
        for el in (.1,.35,.6):
            for D in (25,40,60):
                f=np.array([-math.cos(el)*math.cos(az),-math.sin(el),math.cos(el)*math.sin(az)]); c=np.array([27,-20,-121.])-f*D
                try: r=least_squares(res,np.r_[c,az,el,0,2350],loss="soft_l1",x_scale=np.r_[10,10,10,.1,.1,.1,500],max_nfev=300)
                except Exception: continue
                if B is None or r.cost<B.cost: B=r
    q=B.x; np.save("cam_v910.npy",q); print("cout %.1f pos %s az %.1f el %.1f ro %.1f f %.0f"%(B.cost,np.round(q[:3],1),*np.degrees(q[3:6]),q[6]))
    for x in res(q,True): print(np.round(x,1),end=" ")
    print()
