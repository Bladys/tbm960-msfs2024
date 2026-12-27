import json,sys,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
U=sys.argv[1]; H={k:np.array(v[3]) for k,v in json.load(open(U+"/mes/h_retro2.json")).items()}
ph={"A":(247,447),"B":(247,652),"C":(362,378),"D":(303,377),"E1":(634,128),"E2":(634,172),"F":(677,1086),"H":(603,503),"I1":(523,512),"I2":(535,567),"J":(178,1027),"K1":(188,871),"K2":(205,1186),
"O_haut":(507,697),"O_enc":(512,746),"O_bas":(582,1190),"O_m1":(480,973),"O_m2":(480,1062),"O_fer":(467,768)}
FIX=(sys.argv[2].split(",") if len(sys.argv)>2 else ["A","C","D","E1","E2","F","H","I1","I2"]); GL=["B","J","K1","K2"]; OB=[k for k in ph if k.startswith("O_")]; PP=np.array([108.4,650.7])
def cam(p,X):
    R=Ro.from_rotvec(p[:3]).as_matrix(); q=(X-np.array([79,-34,-158]))@R.T+p[3:6]; return PP+np.exp(p[6])*q[:,:2]/q[:,2:3]
X=np.array([H[k] for k in FIX+GL]); Y=np.array([ph[k] for k in FIX+GL],float); g=np.array([k in GL for k in FIX+GL])
def res(p): Z=X.copy(); Z[g,1]+=p[7]; return ((cam(p,Z)-Y)).ravel()
# depart : direction de vue du rendu
z=np.array([-.457,.03,.89]); z/=np.linalg.norm(z); x=np.cross([0,1,0],z); x/=np.linalg.norm(x); y=np.cross(z,x); R0=np.stack([x,-y,-z]); best=None
for D in (60,90,130):
    p0=np.r_[Ro.from_matrix(R0).as_rotvec(),[8,0,D],[np.log(33*D)],0]; s=least_squares(res,p0,x_scale="jac",max_nfev=4000); s=least_squares(res,s.x,x_scale="jac",loss="soft_l1",f_scale=5,max_nfev=4000)
    if best is None or s.cost<best.cost: best=s
p=best.x; r=res(p).reshape(-1,2); print("focale %.0f px, distance %.0f in, glissement des pieces coulissantes %.2f in, ecart moyen %.1f px max %.1f px"%(np.exp(p[6]),p[5],p[7],np.linalg.norm(r,axis=1).mean(),np.linalg.norm(r,axis=1).max()))
for k,e in zip(FIX+GL,r): print(k,np.round(e,1))
XO=np.array([H[k] for k in OB]); XO[:,1]+=p[7]; YO=np.array([ph[k] for k in OB],float); e0=cam(p,XO)-YO; print("porte basse, ecarts avant decalage (px) :",{k:list(np.round(v,1)) for k,v in zip(OB,e0)})
def r2(d): return (cam(p,XO+np.array([0,d[0],d[1]]))-YO).ravel()
t=least_squares(r2,[0,0],loss="soft_l1",f_scale=4); print("decalage de la porte basse qui recale la photo : dy %+.2f in, da %+.2f in ; reste %.1f px"%(t.x[0],t.x[1],np.abs(t.fun).mean()))
t1=least_squares(lambda d:(cam(p,XO+np.array([0,d[0],0]))-YO).ravel(),[0],loss="soft_l1",f_scale=4); print("decalage vertical seul : %+.2f in, reste %.1f px"%(t1.x[0],np.abs(t1.fun).mean()))
