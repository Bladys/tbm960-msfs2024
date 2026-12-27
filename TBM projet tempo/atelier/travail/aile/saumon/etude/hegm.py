# winglet DROIT de F-HEGM (TBM 910, 55 mm, 5D IV) retourne en miroir = aile gauche : camera, silhouette, marquage du cote droit
import sys, io, contextlib, math, json
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
E=sys.argv[2]; d=json.load(open(E+"/dh3d.json")); W,H=6720,4480; F0=55/36*6720; RF,OF=np.array(d["R_FEU"]),np.array(d["O_FEU"])
A=lambda X,Y: (X/.9, 2050+Y/.9); B=lambda X,Y: (3800+X/.7, 480+Y/.7); L=[]; P=[]; w=[]; nom=[]
def a(n,X,p,k=1.0): nom.append(n); L.append(np.asarray(X,float)); P.append(p); w.append(k)
a("vis haut",d["GLACE4"],A(1318,98)); a("vis bas",d["GLACE7"],A(1322,487))
for i,x in enumerate((1.90,2.25,2.60,2.95)):
    for j,(z,Y) in enumerate(((.324,(298,298,299,300)),(0,(330,330,331,331)),(-.324,(363,364,364,365)))): a("diode%d%d"%(i,j),RF@np.array([x,z,1.86+.11])+OF,A((1070,1100.5,1131.5,1162)[i],Y[i]),.6)
a("vis du bout",RF@np.array([3.73,0,2.06])+OF,A(1243,332))
S_=lambda q,f: pt(np.array([q]),np.array([f]))[0]
ql=265.9; a("meche basse",(pt(np.array([253.0]),np.array([float(np.ravel(S._long(np.array([253.0]))[1])[0])]))[0]),B(588,897),.12)
a("meche haute",(pt(np.array([265.2]),np.array([float(np.ravel(S._long(np.array([265.2]))[1])[0])]))[0]),B(912,152),.12)
L=np.array(L); P=np.array(P); w=np.array(w)
def cam(p,X): R=Ro.from_rotvec(p[3:6]).as_matrix(); q=(X-p[:3])@R.T; f=math.exp(p[6]); return np.c_[W/2+f*q[:,0]/q[:,2], H/2+f*q[:,1]/q[:,2]], q[:,2]
best=[]; C0=L.mean(0)
for lac in (20,40,60,75):
    for D in (120,200,320):
        s,c=math.sin(math.radians(lac)),math.cos(math.radians(lac)); pos=C0+D*np.array([s,.05,c]); z=C0-pos; z/=np.linalg.norm(z); x=np.cross(z,[0,1.0,0]); x/=np.linalg.norm(x); R=np.stack([x,np.cross(z,x),z]); p0=np.r_[pos,Ro.from_matrix(R).as_rotvec(),math.log(F0)]
        def fun(p): u,zz=cam(p,L); return np.r_[((u-P)*w[:,None]).ravel(),200*(p[6]-math.log(F0))]
        try: r=least_squares(fun,p0,x_scale=[30,30,30,.05,.05,.05,.02],loss="soft_l1",f_scale=4.0,max_nfev=600)
        except Exception: continue
        if (cam(r.x,L)[1]>0).all(): best.append((r.cost,r.x))
best.sort(key=lambda t:t[0]); p=best[0][1]; print("cout",[round(b[0],1) for b in best[:4]],"camera",p[:3].round(1).tolist(),"f",round(math.exp(p[6])),"attendu",round(F0)); u,zz=cam(p,L); pxin=math.exp(p[6])/zz.mean(); print("px par pouce %.1f"%pxin)
for n,x,y in zip(nom,u,P): print("  %-12s dx %.1f dy %.1f px"%(n,*(x-y)))
def leve(q,q0,v0):
    r=least_squares(lambda t: cam(p,pt(np.array([t[0]]),np.array([t[1]])))[0][0]-q,[q0,v0]); return r.x,pt(np.array([r.x[0]]),np.array([r.x[1]]))[0],np.abs(r.fun).max()
PTS=dict(T_g=(587,722),T_gb=(591,735),T_d=(464,776),pied_g=(551,803),pied_d=(533,810),B_hg=(458,783),B_bg=(467,840),B_hd=(325,840),B_bd=(337,890),M_hg=(302,850),M_bg=(326,903),M_hd=(177,905),M_bd=(195,957),n9_h=(330,912),n9_q=(345,960),n0_h=(160,985),n0_b=(180,1036),n0_hg=(210,958))
R={}
for k,(X,Y) in PTS.items(): t,Q,e_=leve(np.array(B(X,Y)),257.,6.); R[k]=Q; print(k,"q %.2f v %.2f err %.1f"%(t[0],t[1],e_),Q.round(2).tolist())
base=np.array([R[k] for k in ("pied_g","pied_d","B_bg","B_bd","M_bg","M_bd")]); haut=np.array([R[k] for k in ("T_g","T_d","B_hg","M_hg")]); n=np.linalg.svd(np.vstack([base,haut])-np.vstack([base,haut]).mean(0))[2][2]; n=n if n[0]>0 else -n; s=R["M_bd"]-R["pied_g"]; s=s-(s@n)*n; s/=np.linalg.norm(s); h=np.cross(s,n); h=h if h[1]>0 else -h
O=base.mean(0); X=lambda k:((R[k]-O)@s,(R[k]-O)@h)
print("sens de lecture (aile droite retournee) s",s.round(3).tolist(),"pente %.1f deg"%math.degrees(math.asin(s[1])))
for k in PTS: print("   %-6s le long %.2f  haut %.2f"%(k,*X(k)))
np.save(E+"/hegm.npy",p); J=json.load(open(E+"/photos_saumon.json",encoding="utf-8")); J["cameras"]["hegm"]=dict(f=math.exp(p[6]),w=W,h=H,R=Ro.from_rotvec(p[3:6]).as_matrix().tolist(),pos=p[:3].tolist()); J["vues"]["hegm"]=dict(photo="hegm",x0=0,y0=350,w=5600,h=2600,centre=[248,10,-155],large=40,etat=""); J["vues"]["hegm_haut"]=dict(photo="hegm",x0=3800,y0=420,w=1500,h=1750,centre=[250,14,-165],large=20,etat=""); json.dump(J,open(E+"/photos_saumon.json","w",encoding="utf-8"),ensure_ascii=False)
