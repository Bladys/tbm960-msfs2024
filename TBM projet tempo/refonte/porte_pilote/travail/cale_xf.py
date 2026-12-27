# cale n330kt_XF_grand (780 x 1917) sur les points de notre encadrement, puis compare les lignes
import json, numpy as np
from scipy.optimize import least_squares
D=json.load(open("xf_points.json")); R=D["points"]; C={k:np.array(v) for k,v in D["courbes"].items()}
W,H=780,1917
PT=[("PP_PENE_AV_a",472,230),("PP_PENE_AV_b",413,310),("PP_PENE_AV_c",548,253),("PP_PENE_AV_d",483,330),("charn0_h_int",143,1140),("charn0_b_int",152,1227),("charn0_h_ext",92,1140),("charn0_b_ext",92,1222)]
X=np.array([R[n] for n,_,_ in PT]); Y=np.array([(u,v) for _,u,v in PT],float)
L=np.array([(380,345),(290,470),(215,610),(182,740),(170,860),(180,950),(215,1020),(250,1080),(263,1110),(272,1250),(284,1400),(298,1550),(305,1640),(322,1750),(355,1880)],float)   # bord de l'habillage clair puis gris
def proj(v,X):
    o,yaw,pit,rol,f=v[:3],v[3],v[4],v[5],v[6]; a=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)]); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); u=np.cross(r,a); c,s=np.cos(rol),np.sin(rol); r,u=r*c+u*s,u*c-r*s; d=X-o; z=d@a
    return np.stack([v[7]+f*(d@r)/z,v[8]-f*(d@u)/z],1),z
s=C["s"]; hab=C["hab0"]; k=s>89.5
def ligne(v,A,P):
    q,_=proj(v,A); u=np.interp(P[:,1],q[:,1],q[:,0]); return u-P[:,0]
best=None
for o in ((40,14,-140),(34,10,-130),(50,8,-135),(30,16,-135)):
    t=np.array([24,8,-117.])-o
    def e(v):
        q,z=proj(v,X); h,_=proj(v,hab[k]); i=np.argsort(h[:,1]); u=np.interp(L[:,1],h[i,1],h[i,0])-L[:,0]
        return np.r_[np.where((z>2)[:,None],(q-Y)/8,50).ravel(),u/10,v[5]*2,np.log(v[6]/3000)*.5,(v[7]-W/2)/2000,(v[8]-H/2)/2000]
    r=least_squares(e,[*o,np.arctan2(t[0],t[2]),np.arcsin(t[1]/np.linalg.norm(t)),0,3000,W/2,H/2],loss="soft_l1",x_scale=[5,5,5,.1,.1,.1,500,300,300],max_nfev=600)
    print(round(r.cost,2),np.round(r.x,2).tolist())
    if best is None or r.cost<best.cost: best=r
v=best.x; q,z=proj(v,X); print("ecarts",np.round(q-Y).tolist()); np.save("cam_xf.npy",v)
h,_=proj(v,hab[k]); i=np.argsort(h[:,1]); print("bord",np.round(np.interp(L[:,1],h[i,1],h[i,0])-L[:,0]).tolist())
# bord cabine du panneau clair : releve, et le notre (points 6..9 de la section)
E=np.array([(540,440),(440,520),(375,600),(355,720),(353,850),(365,1000),(395,1150),(430,1300),(460,1420),(482,1515),(520,1700),(560,1860)],float)
for n in range(3,10):
    h,_=proj(v,C["hab%d"%n][k]); i=np.argsort(h[:,1]); print("hab%d"%n,np.round(np.interp(E[:,1],h[i,1],h[i,0])-E[:,0]).tolist())
print("echelle px/in vers la platine", v[6]/proj(v,np.array([R["cordon"]]))[1])
for nom,u,w in (("platine h",285,1560),("platine b",290,1688),("trou cordon",340,1612),("bague",432,1580),("bloc h",380,1880)):
    # rayon -> profondeur a laquelle il coupe le plan moyen de la face (points 1..5)
    o,yaw,pit,rol,f=v[:3],v[3],v[4],v[5],v[6]; a=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),np.cos(yaw)*np.cos(pit)]); r=np.cross(a,(0,1.,0)); r/=np.linalg.norm(r); up=np.cross(r,a); c_,s_=np.cos(rol),np.sin(rol); r,up=r*c_+up*s_,up*c_-r*s_
    d=a+r*(u-v[7])/f-up*(w-v[8])/f; G=np.stack([C["hab%d"%n] for n in range(0,10)],1); pts=G.reshape(-1,3); t=((pts-o)@d)/(d@d); m=np.linalg.norm(o+t[:,None]*d-pts,axis=1); j=np.argsort(m)[:3]; print(nom,[(float(s[i//10]),int(i%10),round(float(m[i]),2),np.round(pts[i],2).tolist()) for i in j])
