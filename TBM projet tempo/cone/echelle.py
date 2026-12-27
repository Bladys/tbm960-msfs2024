import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
D=sys.argv[1]; REF=sys.argv[2]
ST=np.array([0,0.01,0.03,0.07,0.14,0.25,0.40,0.55,0.70,0.85,1.0])
p=np.load(D+"/fit.npy"); f1=np.exp(p[0]); L=np.exp(p[7]); PH=p[8]; dv=p[9]; a1,a2=p[10],p[11]; q=p[12:]
r=np.concatenate([[0],np.cumsum(np.exp(q))]); r/=r[-1]; PR=PchipInterpolator(np.sqrt(ST)*np.sqrt(L),r)
C=lambda P: np.stack([151.35+0.6*np.array(P,float)[:,0],56.76+0.6*np.array(P,float)[:,1]],1)
vis=C([(801,579),(846,631),(876,685),(897,752)])
sil=C([(205,755),(250,710),(300,666),(373,619),(401,600),(447,571.7),(500,551.5),(550,534),(580,524.5),(600,519)])
bord=C([(790,565),(830,595),(860,630),(880,665),(895,705),(902.5,750)])
BA=C([(60.7,136.7),(58.7,160),(58.3,180),(60.7,200),(66,220),(73.3,240),(84.3,260),(98.3,280),(114,300),(130,320),(148.3,340),(175,360),(193,380),(211.7,401.7),(231.7,420),(253.3,441.7),(273.3,461.7),(336.7,521.7),(360,545),(380,568),(401,599)])
BF=C([(164,136.7),(173.3,151.7),(185.7,170),(203.3,196.7),(220,223.3),(240,256.7),(260,291.7),(280,325),(300,356.7),(320,388.3),(340,416.7),(360,445),(380,476.7),(400,508.3),(420,541.7),(433,556.7)])
SA=C([(80,117.3),(100,117.7),(120,120),(140,122.3),(155,125)])
fin_bouclier=C([(178.3,358.3)])
c25=[np.array(x) for x in json.load(open(REF+"/contour_25.json"))]
def cm(chs):
    P=np.concatenate([c25[i] for i in chs]); st=(488.8-P[:,1])/8.795; x=(P[:,0]-141.75)/8.795; o=np.argsort(st); return st[o],x[o]
stA,xA=cm([0,35,43,1]); stF,xF=cm([42,62])
P=c25[44]; stS,xS=(488.8-P[:,1])/8.795,(P[:,0]-141.75)/8.795
print("bord d'attaque stations",stA.min().round(2),stA.max().round(2)," fuite",stF.min().round(2),stF.max().round(2)," saumon",stS.round(2).min(),stS.round(2).max())
cx,cy=504.5,283.8
def proj(X,f,rv,t): Y=Rot.from_rotvec(rv).apply(X)+t; return np.stack([cx+f*Y[:,0]/Y[:,2],cy+f*Y[:,1]/Y[:,2]],1)
def dist(pts,poly):
    A=poly[:-1]; AB=poly[1:]-A; L2=(AB**2).sum(1)+1e-12
    t=np.clip(((pts[:,None]-A)*AB).sum(2)/L2,0,1); Dv=pts[:,None]-(A+t[...,None]*AB); d2=(Dv**2).sum(2); i=d2.argmin(1); k=np.arange(len(pts))
    n=np.stack([-AB[i][:,1],AB[i][:,0]],1)/np.sqrt(L2[i])[:,None]; return (Dv[k,i]*n).sum(1)
def silh(f,rv,t,n=120):
    u=np.linspace(0.05,1,n)*np.sqrt(L); s=u*u; r=PR(u); dr=PR(u,1)/(2*u); Cc=-Rot.from_rotvec(rv).inv().apply(t); a=L-s
    k=(r+dr*(a-Cc[0]))/np.hypot(Cc[1],Cc[2]); ok=np.abs(k)<=1; ph=np.arctan2(Cc[2],Cc[1]); al=np.arccos(np.clip(k,-1,1)); o=[]
    for sg in (1,-1): th=ph+sg*al; o.append(proj(np.stack([a,r*np.cos(th),r*np.sin(th)],1)[ok],f,rv,t))
    return o
s72=np.deg2rad(72); m1=PH+s72/2; thv=np.array([m1+a2,m1+a1,m1-a1,m1-a2]); rv_=float(PR(np.sqrt(L-dv)))
def pale(st,x,Rb,ab,b30,k1,k2,off,ech):
    rr=off+st*ech; z=(rr-30)/10; b=np.deg2rad(b30-(k1*z+k2*z*z)); th=PH+2*s72
    X=np.zeros((len(st),3)); X[:,0]=ab+x*np.sin(b); X[:,1]=rr*np.cos(th)-x*np.cos(b)*np.sin(th); X[:,2]=rr*np.sin(th)+x*np.cos(b)*np.cos(th); return X/Rb
def cam_res(c):
    f,rv,t=np.exp(c[0]),c[1:4],c[4:7]
    v=(proj(np.stack([np.full(4,dv),rv_*np.cos(thv),rv_*np.sin(thv)],1),f,rv,t)-vis).ravel()
    s=silh(f,rv,t); s=min(s,key=lambda q:np.abs(dist(sil,q)).sum()) if min(len(x) for x in s)>4 else None
    ds=dist(sil,s) if s is not None else np.full(len(sil),50.)
    th=np.linspace(-np.pi,np.pi,241); e=dist(bord,proj(np.stack([0*th,np.cos(th),np.sin(th)],1),f,rv,t))
    return v,ds,e
def tout(z,detail=False,off=None):
    c=z[:7]; Rb,ab,b30,k1,k2=z[7:12]; f,rv,t=np.exp(c[0]),c[1:4],c[4:7]; v,ds,e=cam_res(c)
    ech=(45.5-OFF)/44.0
    g=lambda st,x: proj(pale(st,x,Rb,ab,b30,k1,k2,OFF,ech),f,rv,t)
    da=dist(BA,g(stA,xA)); df=dist(BF,g(stF,xF)); dsa=dist(SA,g(stS,xS))
    if detail: return v,ds,e,da,df,dsa,g
    return np.concatenate([v*1.5,ds,e*0.4,da,df,dsa,[(c[0]-np.log(f1))/0.06],[(b30-86.1)/3],[(k2)/1.5]])
R0=Rot.from_rotvec(p[1:4]); t0=p[4:7]
OFF=2.5; best=None; rng=np.random.default_rng(3)
for e in range(40):
    Rr=Rot.from_euler('xyz',rng.uniform(-18,18,3),degrees=True)*R0; c0=np.concatenate([[np.log(f1)],Rr.as_rotvec(),t0+rng.uniform(-.8,.8,3)])
    try: r1=least_squares(lambda c:np.concatenate([*cam_res(c)[:2],0.4*cam_res(c)[2],[(c[0]-np.log(f1))/0.06]]),c0,loss='soft_l1',max_nfev=60)
    except Exception: continue
    if best is None or r1.cost<best.cost: best=r1
print("camera seule: cout",round(best.cost,2),"f",round(np.exp(best.x[0]),1))
for OFF in (2.3,2.5,2.7):
    z0=np.concatenate([best.x,[9.8,3.5,86,9,0]]); r2=least_squares(tout,z0,loss='soft_l1',max_nfev=200)
    v,ds,e,da,df,dsa,g=tout(r2.x,True); rms=lambda x:round(float(np.sqrt((x**2).mean())),2)
    print("\nOFF",OFF,"cout",round(r2.cost,2),"| R_base",round(r2.x[7],2),"in  D",round(2*r2.x[7],2),"L",round(L*r2.x[7],2),"in | axe pale/bord ar",round(r2.x[8],2),"| beta30",round(r2.x[9],1),"vrillage/10in",round(r2.x[10],2),round(r2.x[11],2),"| rms vis",rms(v),"cone",rms(ds),"BA",rms(da),"BF",rms(df),"saumon",rms(dsa),"f",round(np.exp(r2.x[0])))
    if OFF==2.5: np.save(D+"/fit2.npy",r2.x); print("  residus BA",da.round(1)); print("  residus BF",df.round(1)); print("  residus saumon",dsa.round(1)); sp=(488.8-306.4)/8.795; xs=np.interp(sp,stA,xA); print("  fin bouclier: modele",g(np.array([sp]),np.array([xs])).round(1),"mesure",fin_bouclier.round(1))
