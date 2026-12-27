import numpy as np
from scipy.optimize import least_squares
K=np.sqrt(1/3); A8=np.sqrt(2/3); t=np.deg2rad(30); u=np.array([np.cos(t),-np.sin(t)]); n=np.array([np.sin(t),np.cos(t)])
S=37.34
ar=lambda x,y: np.array([255+x/3,155+y/3]); av=lambda x,y: np.array([80+x/3,220+y/3])
# plan de joint, demi-moyeu arriere : 10 trous de boulons
B=np.array([ar(*p) for p in [(365,162),(719,366),(909,635),(1019,1087),(946,1302),(660,1378),(425,1242),(138,837),(66,537),(175,212)]])
def modele(p,m=5):
    c,R,d,t0=p[:2],p[2],p[3],p[4]
    th=[]
    for k in range(5): th+= [t0-72*k*np.pi/180-d, t0-72*k*np.pi/180-(np.deg2rad(72)-d)]
    th=np.array(th); return c+R*(np.cos(th)[:,None]*n+np.sin(th)[:,None]*K*u)
best=None
for t0 in np.arange(-180,180,12):
    r=least_squares(lambda p:(modele(p)-B).ravel(),[430,400,230,np.deg2rad(12),np.deg2rad(t0)])
    if best is None or r.cost<best.cost: best=r
p=best.x; c0=p[:2]; print("boulons: centre plan de joint",c0.round(1),"R",(p[2]/S).round(3),"in  delta",np.rad2deg(p[3]).round(2),"th0",np.rad2deg(p[4]).round(1),"ecart max px",np.abs(best.fun).max().round(2))
th_int=[(np.rad2deg(p[4])-72*k) for k in range(5)]; print("directions inter-pales",np.round([((a+180)%360)-180 for a in th_int],1))
def plan(q,c=c0): d=np.asarray(q,float)-c; r=np.hypot(d@n,(d@u)/K)/S; a=np.arctan2((d@u)/K,d@n); return r,a
c_tr=np.array([504.0,373.7]); print("profondeur plan de joint -> face interne bride (in)",(((c_tr-c0)@u)/A8/S).round(2),"ecart n",((c_tr-c0)@n).round(1))
# avant
F=np.array([av(*q) for q in [(362,147),(710,350),(898,612),(1004,1059),(932,1271),(655,1350),(420,1220),(127,810),(176,197)]])
def mod2(q):
    c,t0=q[:2],q[2]; th=[]
    for k in range(5): th+= [t0-72*k*np.pi/180-p[3], t0-72*k*np.pi/180-(np.deg2rad(72)-p[3])]
    th=np.array(th); X=c+p[2]*(np.cos(th)[:,None]*n+np.sin(th)[:,None]*K*u); return X[[0,1,2,3,4,5,6,7,9]]
b2=None
for t0 in np.arange(-180,180,12):
    r=least_squares(lambda q:(mod2(q)-F).ravel(),[260,470,np.deg2rad(t0)])
    if b2 is None or r.cost<b2.cost: b2=r
cb=b2.x[:2]; print("avant: centre plan d'appui des boulons",cb.round(1),"th0",np.rad2deg(b2.x[2]).round(1),"ecart",np.abs(b2.fun).max().round(2))
fa=np.array([219.6,493.6]); print("distance face avant -> appui boulons (in)",(((cb-fa)@u)/A8/S).round(2),"n",((cb-fa)@n).round(1))
# polygone de joint, terre du haut-gauche, exprime dans le repere de la pale voisine
poly=[(137,222),(140,195),(165,170),(190,180),(215,200),(250,207),(290,203),(320,180),(335,145),(345,122),(365,120),(395,145),(403,165),(400,185),(392,190),(395,212),(400,228),(385,230),(380,215),(350,205),(342,218),(345,232),(335,265),(333,320),(357,340),(357,370),(327,340),(327,320),(290,290),(275,262),(255,258),(232,240),(222,245),(228,256),(205,278),(190,272),(197,258),(175,248),(165,235)]
mid=None
P=[plan(ar(*q)) for q in poly]; am=np.angle(np.mean([np.exp(1j*a) for r,a in P])); 
ti=min([np.deg2rad(a) for a in th_int],key=lambda a:abs(np.angle(np.exp(1j*(a-am))))); print("terre A autour de",np.rad2deg(ti).round(1))
for s,nom in ((-1,"pale cote -36"),(1,"pale cote +36")):
    ab=ti+s*np.deg2rad(36); print(nom,"(radial le long de la pale, lateral) :"); print("  ",[(round(r*np.cos(a-ab),2),round(abs(r*np.sin(a-ab)),2)) for r,a in P])
np.savez("/tmp/x.npz") if False else None
# faces des alveoles : trous d'equilibrage
def fit_paire(pts,nom,sgn):
    pts=[np.asarray(q) for q in pts]; res=None
    for k in range(5):
        ab=ti+np.deg2rad(36+72*k)
        f=lambda q: np.concatenate([ (c0+S*A8*q[0]*u+S*((q[1]*np.cos(ab)-w*np.sin(ab))*n+(q[1]*np.sin(ab)+w*np.cos(ab))*K*u))-pp for pp,w in zip(pts,(q[2],-q[2]))])
        for w0 in (2,-2):
            r=least_squares(f,[sgn*1.0,6,w0])
            if res is None or r.cost<res[0].cost: res=(r,k)
    print(nom,"recul axial",res[0].x[0].round(2),"rayon face",res[0].x[1].round(2),"lateral",abs(res[0].x[2]).round(2),"ecart px",np.abs(res[0].fun).max().round(2))
fit_paire([ar(505,91),ar(779,249)],"trous equilibrage AR haut",1); fit_paire([ar(1051,634),ar(1135,984)],"trous equilibrage AR droite",1)
# raccords de graissage : meme rayon et recul dans deux directions
G=[ar(875,520),ar(1003,1194)]
res=None
for k in range(5):
    ab=[ti+np.deg2rad(72*k),ti+np.deg2rad(72*(k-1))]
    f=lambda q: np.concatenate([(c0+S*A8*q[0]*u+S*q[1]*(np.cos(a)*n+np.sin(a)*K*u))-g for a,g in zip(ab,G)])
    r=least_squares(f,[1,5]); 
    if res is None or r.cost<res.cost: res=r
print("raccords AR: recul",res.x[0].round(2),"rayon",res.x[1].round(2),"ecart",np.abs(res.fun).max().round(2))
