# ajustement de faisceau : huit vues, piece de reference = attache gauche du modele (x > 0) ; photos "lh" retournees
import sys, json, math
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/outils")
from faisceau_att import *
V=list(OBS); alias=dict(AQ="A",AP="A",APi="A")
def uv(v,k): u=np.array(OBS[v][k],float); return np.array([W_-u[0],u[1]]) if v.startswith("lh") else u
f0=760.
# points de depart
P0={k:v.copy() for k,v in X0.items()}; A=P0.pop("A"); P0["RC"]=np.array([7.3,-20.81,-51.76]); P0["RF"]=np.array([6.5,-20.81,-51.76])
P0["AP"]=A+[-1.0,0,0]; P0["APi"]=A+[-.6,0,0]; P0["AQ"]=A+[1.0,0,0]
poses={}
for v in V:
    n=[k for k in OBS[v] if k in P0]; U=np.array([uv(v,k) for k in n]); P=np.array([P0[k] for k in n]); b=pose(n,P,U,f0,60,3); poses[v]=b[1]; print(v,n,"%.1f"%b[2])
def ray(v,k,f):                                                                    # demi-droite de vue dans le repere piece
    u=uv(v,k); R=Rot.from_rotvec(poses[v][:3]).as_matrix(); d=np.array([(u[0]-W_/2)/f,(u[1]-H_/2)/f,1.0]); return -R.T@poses[v][3:6], R.T@(d/np.linalg.norm(d))
def trie(k,f):
    M=np.zeros((3,3)); b=np.zeros(3); n=0
    for v in V:
        if k in OBS[v]: o,d=ray(v,k,f); Q=np.eye(3)-np.outer(d,d); M+=Q; b+=Q@o; n+=1
    return np.linalg.lstsq(M,b,rcond=None)[0] if n>1 else None
noms=sorted({k for v in V for k in OBS[v]})
for k in noms:
    if k not in P0:
        q=trie(k,f0); P0[k]=q if q is not None else A+[0,0,2.]
def emballe(P,f): return np.r_[[f],np.concatenate([poses[v] for v in V]),np.concatenate([P[k] for k in noms])]
ix={k:i for i,k in enumerate(noms)}; o0=1+6*len(V)
AXJ=np.array(K.dt(0,1,0))
prior={k:P0[k].copy() for k in noms}
def deballe(x): return x[0],{v:x[1+6*i:7+6*i] for i,v in enumerate(V)},{k:x[o0+3*ix[k]:o0+3*ix[k]+3] for k in noms}
def residus(x,poids=.02,detail=False):
    f,po,P=deballe(x); r=[]; D=[]
    for v in V:
        R=Rot.from_rotvec(po[v][:3]).as_matrix(); t=po[v][3:6]
        for k in OBS[v]:
            q=R@P[k]+t; z=max(q[2],1.0); u=uv(v,k); e=(f*q[0]/z+W_/2-u[0],f*q[1]/z+H_/2-u[1]); r+=e; D.append((v,k,*e))
    if detail: return D
    # jauge : quatre ancres faibles sur les cotes communes (centre d'anneau, bouts des pattes)
    for k,w in (("RC",1),("RF",1),("B",.3),("C",.3),("AP",.05),("AQ",.05)): r+=list(poids*w*(P[k]-prior[k])*10)
    r+=list(.5*(np.cross(P["Sa"]-P["Sb"],AXJ)))                                    # la douille est parallele a la jambe : fixe l orientation
    r.append((f-760)/400)
    return np.array(r)
x=emballe(P0,f0)
for tour in range(3):
    s=least_squares(residus,x,loss="soft_l1",f_scale=3 if tour else 8,x_scale="jac",max_nfev=3000); x=s.x; print("tour",tour,"cout",s.cost,"f",x[0])
f,po,P=deballe(x); D=residus(x,detail=True); e=np.array([(d[2],d[3]) for d in D]); print("eqm %.2f px sur %d points"%(math.sqrt((e**2).mean()*2),len(e)))
for d in sorted(D,key=lambda d:-math.hypot(d[2],d[3]))[:16]: print("  %-4s %-4s %6.1f %6.1f"%d)
Rm=(P["RF"]+P["RC"])/2
for k in noms: print("%-4s H (%7.2f %7.2f %7.2f)   nb %d"%(k,*P[k],sum(k in OBS[v] for v in V)))
json.dump(dict(f=float(f),poses={v:list(map(float,po[v])) for v in V},points={k:list(map(float,P[k])) for k in noms}),open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/faisceau_att.json","w"),indent=1)
L=lambda a,b: float(np.linalg.norm(P[a]-P[b]))
Am=(P["AP"]+P["AQ"])/2
print("anneau->B %.2f  anneau->C %.2f  anneau->A %.2f  douille %.2f  B-C %.2f"%(np.linalg.norm(P["B"]-Rm),np.linalg.norm(P["C"]-Rm),np.linalg.norm(Am-Rm),L("Sa","Sb"),L("B","C")))
