import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
IN=25.4; c=K.C("vitre_porte"); v=K.verre("vitre_porte"); po=K.C("porte_pilote")
lc=np.linspace(0,c.longueur_mm,1200,endpoint=False); S=K.point(c.a(lc)); lv=np.linspace(0,v.longueur_mm,1200,endpoint=False); G=K.exterieur(v.a(lv),12.0); PO=K.point(po.a(np.linspace(0,po.longueur_mm,1500,endpoint=False)))
xg=c.proche(K.vers_carte(G)[0])[0]          # x (abscisse S) des points de glace
C0=S.mean(0)
def proj(p,X,ce): q=R.from_rotvec(p[:3]).apply(X-C0)+[p[3],p[4],np.exp(p[5])]; return q[:,:2]/q[:,2:]*np.exp(p[6])+ce
def at(x): return G[np.argmin(abs(xg-x))], S[np.argmin(abs(lc-x))]
PH={
"F-HAHF":dict(ce=(1687,2998),f0=6000,G=[(760,905),(810,950),(850,1020),(875,1100),(898,1350),(920,1500),(945,1620),(993,1800),(1018,1900),(1045,2000),(1070,2110),(1095,2210),(1110,2300),(1105,2400)],S=[(610,1100),(590,1300),(583,1500),(585,1700),(600,1950),(700,2080),(830,2190),(920,2270),(1000,2350),(1100,2450)],P=[(1220,850),(1220,1200),(1240,1550),(1275,1900),(1300,2200),(1340,2500)],
   cr=[(1000,1545),(1050,1760)],lev=[(1035,1580),(1058,1750)],init=[("G",610,(830,985)),("G",80,(1100,2230)),("S",1165,(600,1950)),("S",60,(1100,2450)),("S",1000,(583,1500))]),
"N279SF":dict(ce=(575,323),f0=1000,G=[(291,55),(300,75),(320,118),(340,158),(360,190),(380,222),(400,250),(408,265),(408,285),(402,303)],S=[(219,43),(207,60),(200,85),(191,140),(189,200),(190,260)],P=[(378,35),(390,75),(410,125),(425,165),(441,200),(455,240)],
   cr=[(346,139),(366,180)],lev=[(346,139),(366,180)],init=[("G",610,(287,48)),("G",80,(402,253)),("S",1165,(190,320)),("S",900,(205,62)),("G",20,(400,308))])}
for nom,d in [(a,dict(b,f0=f)) for a,b in PH.items() if a=="F-HAHF" for f in (3500,5000,7000,10000)]:
    d["S"]=[(610,1100),(590,1300),(583,1500),(585,1700),(600,1950),(700,2080),(830,2190),(920,2270)]; d["init"]=[("G",610,(830,985)),("G",80,(1100,2230)),("G",345,(955,1660)),("S",1165,(600,1950)),("S",1000,(583,1500)),("S",1450,(920,2270))]
    best=None; ce=np.array(d["ce"],float); ini=[(at(x)[0 if k=="G" else 1],p) for k,x,p in d["init"]]; X=np.array([a for a,_ in ini]); Y=np.array([b for _,b in ini],float); rng=np.random.default_rng(1)
    for _ in range(60):
        p0=np.r_[R.random(random_state=int(rng.integers(1e9))).as_rotvec(),0,0,np.log(120),np.log(d["f0"])]
        r=least_squares(lambda p: np.r_[(proj(p,X,ce)-Y).ravel(),(p[6]-np.log(d["f0"]))*30],p0,max_nfev=300)
        if best is None or r.cost<best.cost: best=r
    def res(p):
        o=[]
        for k,Cc,w in (("G",G,1),("S",S,.7),("P",PO,.3)):
            q=proj(p,Cc,ce)
            for a in d[k]: o.append(w*np.sqrt(((q-a)**2).sum(1).min()))
        return np.r_[o,(p[6]-np.log(d["f0"]))*3]
    b=least_squares(res,best.x,max_nfev=600,loss="soft_l1",f_scale=8); p=b.x; e=res(p); print(nom,"init rms",np.sqrt(2*best.cost/10).round(1),"px ; ecarts G",e[:len(d["G"])].round(1),"S",(e[len(d["G"]):len(d["G"])+len(d["S"])]/.7).round(1),"P",(e[-1-len(d["P"]):-1]/.3).round(1),"f",np.exp(p[6]).round(),"dist po",np.exp(p[5]).round())
    # surface de l'ebrasement (x, u) projetee : ou tombe le creux
    import pieces6_prise as PR
    for nm,z in (("creux/ebrasement",.55),("levre, saillie 17",None)):
        xs=np.arange(250,600,1.0); Tt=PR._lit(xs); rr=PR._repere(Tt)
        L=PR._hermite(Tt,np.full(len(xs),z),rr) if z else rr[0]+(34*rr[1]-21*rr[2])/IN
        q=proj(p,L,ce); m=[xs[((q-a)**2).sum(1).argmin()] for a in (d["cr"] if z else d["lev"])]; print("   ",nm,"bouts x",m,"milieu %.0f longueur %.0f"%(np.mean(m),abs(m[1]-m[0])))
