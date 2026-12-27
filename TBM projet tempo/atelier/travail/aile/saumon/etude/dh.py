# camera de la photo N960DH (3840 x 2560, sans donnees de prise de vue) : vis, coins du phare et diodes du feu
import sys, json, math, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
E=sys.argv[1]; d=json.load(open(E+"/dh3d.json")); W,H=3840,2560
RF,OF=np.array(d["R_FEU"]),np.array(d["O_FEU"]); print("vis",{k:np.round(v,2).tolist() for k,v in d.items() if k.startswith(("BORD","GLACE"))})
I=dict(BORD0=(3203.6,1361.8),BORD1=(3230,1339.4),GLACE0=(3256,1351.8),GLACE1=(3288.4,1331.4),GLACE2=(3362,1325.4),GLACE4=(3473,1327),GLACE7=(3473,1393.4),PHARE0=(3296.0,1350.6),PHARE1=(3363.5,1341.0),PHARE2=(3298.5,1401.8),PHARE3=(3370,1397.5))
L=np.array([d[k] for k in I]); P=np.array([I[k] for k in I],float)
def cam(p,X): R=Ro.from_rotvec(p[3:6]).as_matrix(); q=(X-p[:3])@R.T; f=math.exp(p[6]); return np.c_[W/2+f*q[:,0]/q[:,2], H/2+f*q[:,1]/q[:,2]], q[:,2]
best=[]; C0=L.mean(0)
for lac in (-40,-25,-10,5,20,35):
    for D in (180,300,450):
        for lf in (math.log(2800),math.log(4200),math.log(6500)):
            s,c=math.sin(math.radians(lac)),math.cos(math.radians(lac)); pos=C0+D*np.array([s,.05,c]); z=C0-pos; z/=np.linalg.norm(z); up=np.array([0,1.0,0]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x); R=np.stack([x,y,z]); f=math.exp(lf); v=np.array([P[:,0].mean()-W/2,P[:,1].mean()-H/2,f]); v/=np.linalg.norm(v); ax=np.cross([0,0,1.0],v); an=math.asin(np.linalg.norm(ax)); R=Ro.from_rotvec(ax/np.linalg.norm(ax)*an).as_matrix()@R
            p0=np.r_[pos,Ro.from_matrix(R).as_rotvec(),lf]
            def fun(p): u,zz=cam(p,L); return np.r_[(u-P).ravel(), 2*(p[6]-math.log(4000))]
            try: r=least_squares(fun,p0,x_scale=[30,30,30,.05,.05,.05,.2],loss="soft_l1",f_scale=1.5,max_nfev=400)
            except Exception: continue
            u,zz=cam(r.x,L)
            if (zz>0).all(): best.append((r.cost,tuple(np.round(r.x,3)),r.x))
best.sort(key=lambda t:t[0]); 
for b in best[:3]: print(round(b[0],2),b[1][:3],"f",round(math.exp(b[2][6])))
p=best[0][2]; u,_=cam(p,L)
for k,a,b in zip(I,u,P): print(k,"dx %.1f dy %.1f"%tuple(a-b))
J=json.load(open(E+"/photos_saumon.json",encoding="utf-8")); J["cameras"]["n960dh"]=dict(f=math.exp(p[6]),w=W,h=H,R=Ro.from_rotvec(p[3:6]).as_matrix().tolist(),pos=p[:3].tolist())
J["vues"]["dh_bout"]=dict(photo="n960dh",x0=3100,y0=1200,w=740,h=360,centre=[241,5,-140],large=30,etat=""); J["vues"]["dh_feux"]=dict(photo="n960dh",x0=3170,y0=1310,w=330,h=110,centre=[239,4,-138],large=14,etat="")
json.dump(J,open(E+"/photos_saumon.json","w",encoding="utf-8"),ensure_ascii=False); F=np.array(d["FEN"]); u,_=cam(p,F); print("fenetre : gauche %.1f droite %.1f haut %.1f bas %.1f"%(u[:,0].min(),u[:,0].max(),u[:,1].min(),u[:,1].max()),"photo 3243.5 3480.5 1328.5 1405.5")
