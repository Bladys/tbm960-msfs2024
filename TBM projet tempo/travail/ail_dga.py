# TBM 940 DGA 1372 : deux vues de dessus (drone). Cameras + soleil, puis hauteur du bord arriere de l'aerofrein gauche par son ombre.
# repere : X = bras (m, vers l'arriere), Y = vers la DROITE de l'avion, Z = haut depuis le sol
import numpy as np, runpy
from scipy.optimize import least_squares
m=runpy.run_path(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_angles.py",run_name="x")
at,arm=m["at"],m["arm"]
# altitudes lues sur N2PD (meme voilure)
zBFs=.5*(at((505.5,1995.5),1,-6.084)[2]+at((5426,1902.0),1,6.084)[2])
print("Z bord de fuite au raccord du saumon (N2PD) %.3f"%zBFs)
zcap=lambda y:1.4397+(abs(y)-4.4)*np.tan(np.radians(6.21))
W6,H6,W5,H5=1920,1279,3488,2128
def rot(a):
    # yaw autour de Z, pitch, roll ; camera regardant vers le bas quand pitch=-90
    y,p,r=a; f=np.array([np.cos(p)*np.cos(y),np.cos(p)*np.sin(y),np.sin(p)])
    h=np.array([-np.sin(y),np.cos(y),0.]); rr=-h  # droite
    rr=np.cross(f,[-np.sin(p)*np.cos(y)*-1*0-np.sin(p)*np.cos(y),-np.sin(p)*np.sin(y),np.cos(p)]); rr/=np.linalg.norm(rr)
    u=np.cross(rr,f); c,s=np.cos(r),np.sin(r)
    return np.array([c*rr+s*u,-s*rr+c*u,f])
def proj(p,X,W,H):
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T
    u=d[:,:2]/d[:,2:3]; k=1+p[7]*(u**2).sum(1,keepdims=True) if len(p)>7 else 1
    u=u*k
    return np.c_[W/2+p[6]*W*u[:,0],H/2-p[6]*W*u[:,1]]
z_ail_int=zcap(5.10)-.045   # bord de fuite de l'aileron a l'interieur (approx., 4,5 cm sous le capotage)
P={ # nom : (X,Y,Z), px vue 6, px vue 5, sigma m
 "nez":((.575,0,1.372),(1471.1,155.5),(1041.2,638.5),.02),
 "pointe queue":((11.311,0,2.346),(1003.5,936.),(3220.5,1449.),.02),
 "derive haut ar":((10.500,0,4.350),None,(3356.5,834.),.02),
 "stab BF G":((10.642,-2.280,2.420),(831.2,785.7),(2738.5,1718.5),.03),
 "stab BF D":((10.642,2.280,2.420),(1219.7,1022.8),(3393.,1090.),.03),
 "aile BF G":((arm(-178.5),-6.084,zBFs),(794.7,235.2),(438.,1671.),.015),
 "aile BF D":((arm(-178.5),6.084,zBFs),(1759.4,784.8),(2569.5,578.),.015),
 "ail av ext G":((arm(-165.0),-6.084,zcap(6.084)+.045),(810.9,211.6),(385.6,1602.9),.02),
 "ail av ext D":((arm(-165.0),6.084,zcap(6.084)+.045),(1771.3,757.),None,.02),
 "ail av int G":((arm(-167.1),-5.10,zcap(5.10)+.045),(883.8,261.8),(684.,1495.5),.02),
 "ail av int D":((arm(-167.1),5.10,zcap(5.10)+.045),(1681.5,715.3),None,.02),
 "ail BF int G":((arm(-182.0),-5.10,z_ail_int),(864.9,288.2),(742.,1568.),.02),
 "ail BF int D":((arm(-182.0),5.10,z_ail_int),(1666.6,746.8),(2473.6,660.),.02),
 "cloison ar G":((arm(-178.9),-3.684,zcap(3.684)),(975.7,347.3),(1084.,1399.3),.02),
 "cloison ar D":((arm(-178.9),3.684,zcap(3.684)),(1548.9,674.),(2294.6,760.),.02),
 "winglet ar G":((5.95,-6.41,2.35),(761.7,214.),None,.3),
 "winglet ar D":((5.95,6.41,2.35),(1799.,806.),(2651.5,467.),.3),
}
OMB={"derive haut ar":((139.,1214.),4.),"winglet ar G":((367.,396.),3.),"winglet ar D":((1315.,967.5),3.)}
N=list(P); X0=np.array([P[n][0] for n in N],float); SG=np.array([P[n][3] for n in N])
def res(q,full=False):
    c6,c5=q[:7],q[7:14]; az,el,dz,tg=q[14:18]; X=q[18:].reshape(-1,3); r=list(((X-X0)/SG[:,None]).ravel()); inf=[]
    a=proj(c6,X,W6,H6); b=proj(c5,X,W5,H5)
    for i,n in enumerate(N):
        for uv,pr,nom,s in ((P[n][1],a[i],"v6",.6),(P[n][2],b[i],"v5",1.0)):
            if uv is not None: d=pr-np.array(uv); r+=list(d/s); inf.append((n,nom,d))
    # soleil : az mesure depuis l'avant vers la droite, el ; direction de la lumiere (vers le bas)
    s=np.array([np.cos(el)*np.cos(az),-np.cos(el)*np.sin(az),-np.sin(el)])
    for n,(uv,sg) in OMB.items():
        Q=X[N.index(n)]; zs=dz+tg*(Q[0]-5.2); # sol : plan legerement incline dans le repere avion
        t=(Q[2]-dz-tg*(Q[0]-5.2))/(-s[2]+tg*s[0]) ; S=Q+t*s
        d=proj(c6,S[None],W6,H6)[0]-np.array(uv); r+=list(d/sg); inf.append((n,"ombre v6",d))
    r+=[dz/.04,tg/.012]
    return (np.array(r),inf) if full else np.array(r)
best=None
for y6 in np.radians([-150,-120,-90,-60,-30,0,30,60,90,120,150,180]):
  for p6 in np.radians([-88,-75]):
    q6=[6.,0,18,y6,p6,0,.75]
    X=X0
    def r6(c): 
        a=proj(c,X,W6,H6); return np.array([ (a[i]-P[n][1])/3 for i,n in enumerate(N) if P[n][1] is not None and P[n][3]<.1]).ravel()
    try: s=least_squares(r6,q6,x_scale=[1,1,1,.1,.1,.1,.1],max_nfev=400)
    except Exception: continue
    if s.x[2]>3 and (best is None or s.cost<best.cost): best=s
c6=best.x; print("vue 6 seule : cout %.2f camera %s  angles %s f/W %.3f"%(best.cost,np.round(c6[:3],2),np.round(np.degrees(c6[3:6]),1),c6[6]))
best=None
for y5 in np.radians([-60,-30,0,30,60,90,120,150,180,-90,-120,-150]):
  for p5 in np.radians([-30,-45]):
    q5=[8-10*np.cos(y5),-10*np.sin(y5),10,y5,p5,0,.75]
    def r5(c):
        a=proj(c,X0,W5,H5); return np.array([ (a[i]-P[n][2])/5 for i,n in enumerate(N) if P[n][2] is not None and P[n][3]<.1]).ravel()
    try: s=least_squares(r5,q5,x_scale=[1,1,1,.1,.1,.1,.1],max_nfev=400)
    except Exception: continue
    if s.x[2]>2 and (best is None or s.cost<best.cost): best=s
c5=best.x; print("vue 5 seule : cout %.2f camera %s  angles %s f/W %.3f"%(best.cost,np.round(c5[:3],2),np.round(np.degrees(c5[3:6]),1),c5[6]))
q0=np.r_[c6,c5,[np.radians(38),np.radians(21),0,0],X0.ravel()]
s=least_squares(res,q0,x_scale=np.maximum(abs(q0),.05),max_nfev=4000)
r,inf=res(s.x,True); q=s.x
J=s.jac; sd=np.sqrt(np.diag(np.linalg.pinv(J.T@J)))
print("chi2 %.1f pour %d residus, %d inconnues"%((r**2).sum(),len(r),len(q)))
print("camera 6",np.round(q[:3],2),np.round(np.degrees(q[3:6]),1),"f/W %.3f"%q[6]); print("camera 5",np.round(q[7:10],2),np.round(np.degrees(q[10:13]),1),"f/W %.3f"%q[13])
print("soleil : azimut %.1f deg a droite du nez (sd %.1f), hauteur %.1f deg (sd %.1f) ; sol dz %.3f, pente %.2f deg"%(np.degrees(q[14]),np.degrees(sd[14]),np.degrees(q[15]),np.degrees(sd[15]),q[16],np.degrees(q[17])))
for n,v,d in inf: print("  %-16s %-9s %6.1f %6.1f px"%(n,v,*d))
X=q[18:].reshape(-1,3)
for i,n in enumerate(N): print("  %-16s ecart 3D cm %s"%(n,np.round((X[i]-X0[i])*100,1)), np.round(X[i],3) if SG[i]>.1 else "")
np.savez(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_dga_cam.npz",q=q,X=X,noms=np.array(N))
