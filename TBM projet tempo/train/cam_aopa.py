# Calage de la photo de face AOPA (TBM 960 MY2024) sur les points connus de la jambe, puis lecture de points nouveaux.
import json,math,sys,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
C0=np.array([4043/2,6061/2])
RL,LL_,BO=(1.9126,5.304,2.2627),(1.942,.786,2.509),(0,.755,3.281)
FIXE={"rouge d":((-1.889,6.819,3.027),(1641.3,3676.4),1),"rouge g":((1.889,6.819,3.027),(2182.9,3666.2),1),"boulon bas pointe":((-.70,8.445,2.909),(1834.8,3455.3),2),
      "phare c":((1.701,11.222,4.613),(2167.6,2985),1.5)}
TOUR={"rouge c":((0,6.817,3.176),(1926.5,3638.6),1.5)}
GLIS={"pied d":((-1.942,.786,2.509),(1616,4712),3),"pied g":((1.942,.786,2.509),(2228,4712),3),"oval":((0,.755,3.281),(1919.3,4629.6),4)}
def ry(d,p): c,s=math.cos(d),math.sin(d); return np.array([c*p[0]+s*p[2],p[1],-s*p[0]+c*p[2]])
def proj(v,P): Y=Rot.from_rotvec(v[1:4]).apply(np.atleast_2d(P))+v[4:7]; return Y[:,:2]/Y[:,2:]*v[0]*1000+C0
def res(v,brut=False):
    r={}
    for n,(p,m,s) in FIXE.items(): r[n]=(proj(v,p)[0]-m)/(1 if brut else s)
    for n,(p,m,s) in TOUR.items(): r[n]=(proj(v,ry(v[7],p))[0]-m)/(1 if brut else s)
    for n,(p,m,s) in GLIS.items(): r[n]=(proj(v,ry(v[7],np.array(p)+[0,v[8],0]))[0]-m)/(1 if brut else s)
    # demi-largeur du phare : anneau du collier
    c=np.array(FIXE["phare c"][0]); R=2.5
    for n,d,m in(("phare g",(R,0,0),2508),("phare d",(-R,0,0),1828)):
        e=(proj(v,c+np.array(d))[0][0]-m)/(1 if brut else 6); r[n]=np.array([e,0])
    if brut: return r
    return np.concatenate(list(r.values())+[[ (v[7])/.15,(v[8])/1.0]])
best=None
for f in (6,10,15,20):
    for D in (40,60,90,130):
        for el in (-10,0,10):
            for az in (-10,0,10):
                a,e=math.radians(az),math.radians(el); dirc=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]); cib=np.array([0,6.,2.]); pos=cib+dirc*D
                z=(cib-pos)/D; x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.array([x,y,z])
                try: s=least_squares(res,np.r_[f,Rot.from_matrix(M).as_rotvec(),-M@pos,0,0],x_scale=[2,.1,.1,.1,3,3,20,.1,.5],loss="soft_l1",max_nfev=300)
                except Exception: continue
                if best is None or s.cost<best.cost: best=s
v=best.x; R_=Rot.from_rotvec(v[1:4]); cam=-R_.inv().apply(v[4:7])
if __name__=="__main__":
    print("cout %.1f focale %.0f px, camera %s, braquage %.1f deg, glissement %.2f in"%(best.cost,v[0]*1000,np.round(cam,1),math.degrees(v[7]),v[8]))
    print({n:tuple(float(q) for q in np.round(e,1)) for n,e in res(v,True).items()})
    json.dump(list(map(float,v)),open("cam_aopa.json","w"))
def plan(m,axe,val):
    d=R_.inv().apply(np.r_[(np.asarray(m,float)-C0)/(v[0]*1000),1.0]); t=(val-cam[axe])/d[axe]; return cam+t*d
