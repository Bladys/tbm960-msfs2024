# version 2 : surface reelle de l'aile (profil RA 16-43/13.3-43 du sujet "cotes"), centre optique libre sur la vue recadree
import sys; sys.dont_write_bytecode=True
import numpy as np, runpy
from scipy.optimize import least_squares
sys.path.insert(0,r"H:\TBM 980\TBM 960\TBM projet tempo\ailes\recherche\cotes")
import aile_off as ao
arm=lambda a:(43.25-a)*.0254
def zu0(X,y):
    (xu,zu),_=ao.section(abs(y)); return np.interp(X,xu,zu)
ZQ=1.4397-zu0(arm(-178.17),4.4)      # calage en hauteur sur N2PD (bord arriere du capotage fixe a 4.4 m)
zu=lambda X,y:zu0(X,y)+ZQ
if __name__=="__main__": print("ZQ %.4f ; Z extrados a 4.4 m : bras 5.0 %.3f ; 5.5 %.3f ; 5.60 %.3f"%(ZQ,zu(5.0,4.4),zu(5.5,4.4),zu(5.6,4.4)))
W6,H6,W5,H5=1920,1279,3488,2128
def rot(a):
    y,p,r=a; f=np.array([np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)])
    rr=np.cross(f,[-np.sin(p)*np.cos(y),-np.sin(p)*np.sin(y),np.cos(p)]); rr/=np.linalg.norm(rr)
    u=np.cross(rr,f); c,s=np.cos(r),np.sin(r); return np.array([c*rr+s*u,-s*rr+c*u,f])
def proj(p,X,W,H):   # p : pos3, ang3, f/W, cx/W, cy/W
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; u=d[:,:2]/d[:,2:3]
    return np.c_[W/2+W*p[7]+p[6]*W*u[:,0],H/2+W*p[8]-p[6]*W*u[:,1]]
LE=lambda y:float(ao.LE(y))
def zle(y):
    (xu,z),_=ao.section(abs(y)); return z[np.argmin(xu)]+ZQ
def nu(a,y,dz=0): return (arm(a),y,float(zu(arm(a),y))+dz)
P={
 "nez":((.575,0,1.372),(1471.1,155.5),(1041.2,638.5),(.02,.01,.03)),
 "pointe queue":((11.311,0,2.346),(1003.5,936.),(3220.5,1449.),(.02,.01,.03)),
 "derive coin":((10.7,0,4.2),None,(3356.5,834.),(.25,.01,.2)),
 "aile BF G":((arm(-178.5),-6.084,1.594),(794.7,235.2),(438.,1671.),(.015,.015,.02)),
 "aile BF D":((arm(-178.5),6.084,1.594),(1759.4,784.8),(2569.5,578.),(.015,.015,.02)),
 "ail av ext G":(nu(-165.0,-6.084),(810.9,211.6),(385.6,1602.9),(.015,.015,.02)),
 "ail av ext D":(nu(-165.0,6.084),(1771.3,757.),None,(.015,.015,.02)),
 "ail av int G":(nu(-167.1,-5.10),(883.8,261.8),(684.,1495.5),(.015,.015,.02)),
 "ail av int D":(nu(-167.1,5.10),(1681.5,715.3),None,(.015,.015,.02)),
 "ail BF int G":((arm(-182.0),-5.10,1.452),(864.9,288.2),(742.,1568.),(.015,.015,.03)),
 "ail BF int D":((arm(-182.0),5.10,1.452),(1666.6,746.8),(2473.6,660.),(.015,.015,.03)),
 "cloison ar G":(nu(-178.9,-3.684),(975.7,347.3),(1084.,1399.3),(.015,.02,.02)),
 "cloison ar D":(nu(-178.9,3.684),(1548.9,674.),(2294.6,760.),(.015,.02,.02)),
 "winglet ar G":((5.8,-6.41,2.2),(761.7,214.),None,(.3,.03,.3)),
 "winglet ar D":((5.8,6.41,2.2),(1799.,806.),(2651.5,467.),(.3,.03,.3)),
}
OMB={"derive coin":((139.,1214.),5.),"winglet ar G":((367.,396.),3.),"winglet ar D":((1315.,967.5),3.)}
N=list(P); X0=np.array([P[n][0] for n in N],float); SG=np.array([P[n][3] for n in N])
def soleil(az,el): return np.array([np.cos(el)*np.cos(az),-np.cos(el)*np.sin(az),-np.sin(el)])
def res(q,full=False):
    c6,c5=q[:9],q[9:18]; az,el,dz,tg=q[18:22]; X=q[22:].reshape(-1,3); r=list(((X-X0)/SG).ravel()); inf=[]
    a=proj(c6,X,W6,H6); b=proj(c5,X,W5,H5)
    for i,n in enumerate(N):
        for uv,pr,nom,s in ((P[n][1],a[i],"v6",.5),(P[n][2],b[i],"v5",.8)):
            if uv is not None: d=pr-np.array(uv); r+=list(d/s); inf.append((n,nom,d))
    s=soleil(az,el)
    for n,(uv,sg) in OMB.items():
        Q=X[N.index(n)]; t=(Q[2]-dz-tg*(Q[0]-5.2))/(-s[2]+tg*s[0]); d=proj(c6,(Q+t*s)[None],W6,H6)[0]-np.array(uv); r+=list(d/sg); inf.append((n,"ombre v6",d))
    r+=[dz/.03,tg/.01,(c6[6]-.778)/.01,c6[7]/.01,c6[8]/.01,c5[7]/.15,c5[8]/.15]
    return (np.array(r),inf) if full else np.array(r)
if __name__=="__main__":
    q0=np.r_[[10.97,-.32,17.97],np.radians([216.7,-80.1,-5.5]),.778,0,0,[12.38,-9.09,8.13],np.radians([128.2,-31.9,6.]),.929,0,0,np.radians([40,22]),0,0,X0.ravel()]
    s=least_squares(res,q0,x_scale=np.maximum(abs(q0),.05),max_nfev=6000)
    r,inf=res(s.x,True); q=s.x; J=s.jac; sd=np.sqrt(np.diag(np.linalg.pinv(J.T@J)))
    print("chi2 %.1f pour %d residus, %d inconnues"%((r**2).sum(),len(r),len(q)))
    print("camera 6",np.round(q[:3],2),np.round(np.degrees(q[3:6]),1),"f/W %.3f centre %s"%(q[6],np.round(q[7:9],3))); print("camera 5",np.round(q[9:12],2),np.round(np.degrees(q[12:15]),1),"f/W %.3f centre %s"%(q[15],np.round(q[16:18],3)))
    print("soleil : azimut %.1f deg a droite du nez (sd %.1f), hauteur %.1f deg (sd %.1f) ; sol dz %.3f, pente %.2f deg"%(np.degrees(q[18]),np.degrees(sd[18]),np.degrees(q[19]),np.degrees(sd[19]),q[20],np.degrees(q[21])))
    for n,v,d in inf: print("  %-16s %-9s %6.1f %6.1f px"%(n,v,*d))
    X=q[22:].reshape(-1,3)
    for i,n in enumerate(N): print("  %-16s ecart 3D cm %s  position %s"%(n,np.round((X[i]-X0[i])*100,1),np.round(X[i],3)))
    np.savez(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_dga_cam.npz",q=q)
