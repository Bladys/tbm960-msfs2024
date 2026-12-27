import numpy as np, json, sys
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rot
haut=np.array([[80,357],[100,335],[120,320.5],[140,306.5],[160,291.7],[180,277.3],[200,264],[220,252],[240,240],[260,229],[280,219.3],[300,210],[320,200],[340,191],[360,181.7],[380,175],[400,169.3],[420,164.3],[440,160],[460,156],[480,153.3]],float)
bas=np.array([[80,387],[90,397],[100,402.7],[120,412.7],[140,422.3],[160,430.7],[180,437.7],[200,444],[220,450.7],[240,456.7],[260,462.7],[280,468.3],[300,473.3],[320,477.3],[340,480.7],[360,484.3],[400,488.3],[440,490.3]],float)
pointe=np.array([76.0,373.0])
vis=np.array([[600.7,169.3],[631,196],[652.3,227.3],[669.7,269.3],[670.7,373.3],[654,414],[634,442.3]],float)
bord=np.array([[640,193],[660,224],[673.3,256.7],[678.3,276.7],[680,296.7],[678.3,363.3],[670,396.7],[651.7,430]],float)
cx,cy=504.5,283.8
ST=np.array([0,0.01,0.03,0.07,0.14,0.25,0.40,0.55,0.70,0.85,1.0])
def profil(q,L):
    r=np.concatenate([[0],np.cumsum(np.exp(q))]); r=r/r[-1]
    return PchipInterpolator(np.sqrt(ST)*np.sqrt(L), r)   # r fonction de sqrt(s)
def dec(p):
    d={}; d['f']=np.exp(p[0]); d['rv']=p[1:4]; d['t']=p[4:7]; d['L']=np.exp(p[7]); d['ph']=p[8]; d['d']=p[9]; d['a1']=p[10]; d['a2']=p[11]; d['q']=p[12:12+len(ST)-1]; return d
def proj(P,d):
    X=Rot.from_rotvec(d['rv']).apply(P)+d['t']; return np.stack([cx+d['f']*X[:,0]/X[:,2], cy+d['f']*X[:,1]/X[:,2]],1)
def sil(d,n=160):
    pr=profil(d['q'],d['L']); u=np.linspace(0.02,1,n)*np.sqrt(d['L']); s=u*u; r=pr(u); dr=pr(u,1)/(2*u)
    C=-Rot.from_rotvec(d['rv']).inv().apply(d['t']); Ca,Cs,Cu=C   # repere: a vers le nez, origine bord arriere
    a=d['L']-s; # dr/da = -dr/ds ; condition r + (dr/ds)*(a-Ca) = Cs cos + Cu sin
    k=(r+dr*(a-Ca))/np.hypot(Cs,Cu); ok=np.abs(k)<=1; ph=np.arctan2(Cu,Cs); al=np.arccos(np.clip(k,-1,1))
    out=[]
    for sg in (1,-1):
        th=ph+sg*al; out.append(proj(np.stack([a,r*np.cos(th),r*np.sin(th)],1)[ok],d))
    return out
def dist(pts,poly):
    A=poly[:-1]; B=poly[1:]; AB=B-A; L2=(AB**2).sum(1)+1e-12
    res=[]
    for p in pts:
        t=np.clip(((p-A)*AB).sum(1)/L2,0,1); Q=A+t[:,None]*AB; D=p-Q; i=np.argmin((D**2).sum(1)); n=np.array([-AB[i][1],AB[i][0]])/np.sqrt(L2[i]); res.append(D[i]@n if 0<t[i]<1 else np.hypot(*D[i]))
    return np.array(res)
def cercle(d,th,da,k=1.0):
    pr=profil(d['q'],d['L']); r=float(pr(np.sqrt(d['L']-da)))*k
    return proj(np.stack([np.full(len(th),da),r*np.cos(th),r*np.sin(th)],1),d)
def res(p,detail=False):
    d=dec(p); s1,s2=sil(d)
    if len(s1)<5 or len(s2)<5: return np.full(300,50.0)[:NR]
    if s1[:,1].mean()>s2[:,1].mean(): s1,s2=s2,s1
    h=dist(haut,s1); b=dist(bas,s2); tp=(proj(np.array([[d['L'],0,0]]),d)[0]-pointe)*0.5
    s72=np.deg2rad(72); m1=d['ph']+s72/2; m2=d['ph']-s72/2
    th=np.array([m1+d['a2'],m1+d['a1'],m1-d['a1'],m1-d['a2'],m2+d['a2'],m2+d['a1'],m2-d['a1']])
    v=(cercle(d,th,d['d'])-vis).ravel()
    e=dist(bord,cercle(d,np.linspace(-np.pi,np.pi,361),0.0))
    if detail: return h,b,tp,v,e
    q=d['q']; w=np.diff(ST); pente=np.exp(q)/np.exp(q).sum()/np.diff(np.sqrt(ST)); reg=0.6*np.diff(np.log(pente),2)
    prior=[(p[0]-np.log(760))/0.35*0.3]
    return np.concatenate([h,b,tp,v,e,reg,prior])
best=None
rng=np.random.default_rng(1)
for essai in range(60):
    az=np.deg2rad(rng.uniform(25,60)); el=np.deg2rad(rng.uniform(-5,20)); D=rng.uniform(4,9); f=rng.uniform(450,1100)
    C=np.array([1.2+D*np.sin(az)*np.cos(el), D*np.cos(az)*np.cos(el), D*np.sin(el)])  # a, cote, haut
    cible=np.array([1.2,0,0]); z=cible-C; z/=np.linalg.norm(z); up=np.array([0,0,1.0]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x)
    M=np.stack([x,y,z]); t=-M@C
    if (M@np.array([1,0,0]))[0]>0: # nez doit etre a gauche
        C[1]*=-1; z=cible-C; z/=np.linalg.norm(z); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.stack([x,y,z]); t=-M@C
    rv=Rot.from_matrix(M).as_rotvec()
    vers=np.arctan2(C[2],C[1])
    q0=np.log(np.diff(np.sqrt(ST))*np.linspace(1.3,0.5,len(ST)-1))
    p0=np.concatenate([[np.log(f)],rv,t,[np.log(2.8)],[vers+rng.uniform(-.4,.4)],[0.1],[np.deg2rad(7)],[np.deg2rad(20)],q0])
    NR=len(res(p0)) if True else 0
    try: r=least_squares(res,p0,method='trf',loss='soft_l1',f_scale=1.5,max_nfev=300)
    except Exception as e: continue
    if best is None or r.cost<best.cost: best=r; print(essai,"cout",round(r.cost,2),"f",round(np.exp(r.x[0])),"L/R",round(np.exp(r.x[7]),3))
d=dec(best.x); h,b,tp,v,e=res(best.x,True)
print("rms haut %.2f bas %.2f vis %.2f bord %.2f"%tuple(np.sqrt((x**2).mean()) for x in (h,b,v,e)))
print("L/D",round(d['L']/2,3),"dist vis/bord",round(d['d'],3),"angles vis",np.rad2deg([d['a1'],d['a2']]).round(2))
pr=profil(d['q'],d['L'])
for s in (0.005,0.01,0.02,0.05,0.1,0.15,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1.0): print("s/L %.3f r/R %.4f"%(s,pr(np.sqrt(s*d['L']))))
C=-Rot.from_rotvec(d['rv']).inv().apply(d['t']); print("camera",C.round(2))
np.save(sys.argv[1]+"/fit.npy",best.x)
