# meme photo : vraie camera (pixels carres, centre de l'image) + ancrages mesures ailleurs, ponderes par leur erreur
import numpy as np
from scipy.optimize import least_squares
inch=0.0254
def rot(r):
    t=np.linalg.norm(r)
    if t<1e-12: return np.eye(3)
    k=r/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
te=lambda x:-182.0+3.5*(x-5.10)
gap=lambda x:-163.76+1.51*(x-5.10)   # corrigee de la parallaxe RIAT
def H(p):
    R=rot(p[:3]); K=np.array([[p[6]*1000,0,650],[0,p[6]*1000,433],[0,0,1]])
    return K@np.c_[R[:,0],R[:,1],p[3:6]]          # plan : X=(|x|-5.1) m, Y=(a+172)*inch m
def P(h,x,a):
    q=h@np.array([x-5.1,(a+172)*inch,1.]); return q[:2]/q[2]
def inv(hi,u,v):
    q=hi@np.array([u,v,1.]); return q[0]/q[2]+5.1,q[1]/q[2]/inch-172
def lig(p,q):
    p=np.array(p,float);q=np.array(q,float);d=(q-p)/np.linalg.norm(q-p); return p,np.array([-d[1],d[0]])
Lg=lig((258,221.5),(0,88)); Lt=lig((522,145),(357.5,0)); Lb=lig((437,137.5),(266,0)); Le=lig((264,224.5),(526.5,148.5))
def res(p,ci,co,plaque,guig,f0):
    h=H(p); hi=np.linalg.inv(h); r=[]
    r+=list((P(h,5.10,gap(5.10))-np.array([264,224.5]))/1.0); r+=list((P(h,5.10,te(5.10))-np.array([526.5,148.5]))/1.0)
    for x in (5.12,5.3,5.5):
        r.append((P(h,x,gap(x))-Lg[0])@Lg[1]/0.7); r.append((P(h,x,te(x))-Lt[0])@Lt[1]/0.7)
        r.append((P(h,x,te(x)+(ci+(co-ci)*(x-5.1))/25.4)-Lb[0])@Lb[1]/1.5)
    for uv in ((180,164),(240,147.5)): r.append((inv(hi,*uv)[0]-plaque)/0.015)
    r.append((inv(hi,300,169)[1]+170.6)/0.6)
    r.append((inv(hi,487,126)[0]-guig)/0.02)
    r.append((p[6]-f0)/0.35)
    return np.nan_to_num(np.array(r),nan=1e3,posinf=1e3,neginf=-1e3)
pts=[("trou 1 (ext. avant)",390.5,133.5),("trou 2 (int. avant)",375,162.2),("trou 3 (int. arriere)",432.5,165),("trou 4",450,147.5),("trou 5",451.5,162.3),
("ouverture : pointe avant",378.5,149.8),("ouverture : coin ext.",417,136.8),("ouverture : arr. ext.",431,146),("ouverture : arr. int.",428,160),("ouverture : coin int.",401,162.5),
("axe dore ext.",434,147),("axe dore int.",444,156),("guignol paroi ext. avant",440.5,136),("guignol paroi ext. arriere",482,121),("guignol bout arriere",492,130),("guignol paroi int. avant",449,162),
("plaque coin ext. arr.",259,143.5),("plaque coin int. arr.",331,191),("plaque coin ext. av.",166,168),("vis plaque a",174,170),("vis plaque b",205,155),("vis plaque c",246,147),("vis plaque d",294,171),("vis plaque e",324,190),("vis plaque f",296,206),("vis plaque g",248,211),
("rond noir 1",325,211),("rond noir 2",346,206)]
rng=np.random.default_rng(3); sols=[]
for ci,co in ((81,69),(84,72),(78,66)):
  for plaque in (5.255,5.27,5.285):
    best=None
    for k in range(60):
        r0=rng.normal(size=3); r0=r0/np.linalg.norm(r0)*rng.uniform(0.3,3.0)
        p0=np.r_[r0,rng.uniform(-0.8,0.3),rng.uniform(-0.8,0.3),rng.uniform(1.0,2.5),rng.uniform(0.7,1.6)]
        try: s=least_squares(res,p0,args=(ci,co,plaque,5.160,1.0),max_nfev=250)
        except Exception: continue
        if s.x[5]>0 and s.x[6]>0.3 and (best is None or s.cost<best.cost): best=s
    sols.append((best.cost,ci,co,plaque,best.x)); print("corde %d/%d plaque %.3f : cout %.2f focale %.0f px distance %.2f m"%(ci,co,plaque,best.cost,best.x[6]*1000,best.x[5]))
T={}
for c,ci,co,pl,p in sols:
    hi=np.linalg.inv(H(p))
    for n,u,v in pts:
        x,a=inv(hi,u,v); T.setdefault(n,[]).append((x,a,(a-te(x))*25.4))
for n,_,_ in pts:
    A=np.array(T[n]); m=A.mean(0); e=(A.max(0)-A.min(0))/2
    print("%-28s |x| %.3f +-%.3f m  a %.1f in  %4.0f +-%.0f mm devant le bord de fuite"%(n,m[0],e[0],m[1],m[2],e[2]))
print("==== volume du guignol (hauteur Z sous la peau, mm)")
def P3(p,x,a,z):
    R=rot(p[:3]); K=np.array([[p[6]*1000,0,650],[0,p[6]*1000,433],[0,0,1]])
    q=K@(R@np.array([x-5.1,(a+172)*inch,z])+p[3:6]); return q[:2]/q[2]
from scipy.optimize import fsolve
def aZ(p,x,uv):
    s=least_squares(lambda q:P3(p,x,q[0],q[1])-np.array(uv),[-179.,0.02]); return s.x,np.abs(s.fun).max()
ext=[("bord bas paroi ext. avant",(445,150)),("bord bas paroi ext. milieu",(465,138.5)),("bord bas paroi ext. arriere",(483,127)),("bas de l'oreille ext.",(433,154.5)),("avant de l'oreille ext.",(428.5,149)),("axe dore ext.",(434,147)),("haut de l'oreille ext.",(437,140))]
out={}
for c,ci,co,pl,p in sols:
    hi=np.linalg.inv(H(p)); R=rot(p[:3]); C=-R.T@p[3:6]
    out.setdefault("camera",[]).append((C[0]+5.1,C[1]/inch-172,C[2]*1000))
    xw=np.mean([inv(hi,440.5,136)[0],inv(hi,482,121)[0]])
    out.setdefault("paroi ext. |x|",[]).append((xw,0,0))
    for n,uv in ext:
        (a,z),e=aZ(p,xw,uv); out.setdefault(n,[]).append(((a-te(xw))*25.4,z*1000,e))
    # axe interieur : meme a et meme Z que l'axe exterieur, x inconnu
    (a0,z0),_=aZ(p,xw,(434,147))
    s=least_squares(lambda q:P3(p,q[0],a0,z0)-np.array([444,156]),[xw-0.03]); out.setdefault("axe dore int. |x| si meme axe",[]).append((s.x[0],(xw-s.x[0])*1000,np.abs(s.fun).max()))
    # bord bas de la paroi interieure : meme hauteur que l'exterieure au meme a
    for n,uv,ref in (("bord bas paroi int. avant",(449,162),None),("bord bas paroi int. milieu",(470,148),None),("bord bas paroi int. arr.",(488,136),None)):
        def f(q):
            # hauteur lineaire de la paroi ext. entre avant et arriere
            (af,zf),_=aZ(p,xw,(445,150)); (ar,zr),_=aZ(p,xw,(483,127))
            z=zf+(zr-zf)*(q[1]-af)/(ar-af); return P3(p,q[0],q[1],z)-np.array(uv)
        s=least_squares(f,[xw-0.025,-179.]); out.setdefault(n,[]).append((s.x[0],(xw-s.x[0])*1000,(s.x[1]-te(s.x[0]))*25.4))
for n,v in out.items():
    v=np.array(v); print("%-32s"%n, np.round(v.mean(0),3), "+-",np.round((v.max(0)-v.min(0))/2,3))
print("==== ferrure interieure : points situes dans un plan |x| = constante (a en pouces, Z mm vers le bas)")
for xp in (5.00,5.03,5.06,5.09):
    print("plan |x| = %.2f m"%xp)
    for n,uv in (("boulon 305,230",(305.5,230)),("boulon 317,224",(317,224)),("boulon 337,220",(337,220)),("boulon 318,238",(318.5,238.5)),("boulon 286,239",(286,239)),("boulon 270,236",(270,236)),("rond noir 1",(325,211)),("rond noir 2",(346,206))):
        L=[]
        for c,ci,co,pl,p in sols:
            (a,z),e=aZ(p,xp,uv); L.append((a,z*1000,e))
        L=np.array(L); m=L.mean(0); s=(L.max(0)-L.min(0))/2
        print("   %-16s a %.2f +-%.2f in   Z %.0f +-%.0f mm   (residu %.1f px)"%(n,m[0],s[0],m[1],s[1],m[2]))
