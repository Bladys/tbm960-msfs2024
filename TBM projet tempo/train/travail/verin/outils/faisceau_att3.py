# meme ajustement, echelle fixee par la douille (3,86 in), jauge : centre d'anneau, axe de la douille parallele a la jambe, orientation d'ensemble au mieux sur K
import sys, json, math
sys.dont_write_bytecode=True; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/travail/verin/outils")
from faisceau_att import *
J=json.load(open(W+"/train/travail/verin/faisceau_att.json")); V=list(OBS)
def uv(v,k): u=np.array(OBS[v][k],float); return np.array([W_-u[0],u[1]]) if v.startswith("lh") else u
P={k:np.array(p) for k,p in J["points"].items() if k!="LH"}; [OBS[v].pop("LH",None) for v in V]
s=3.86/np.linalg.norm(P["Sa"]-P["Sb"]); c0=(P["RC"]+P["RF"])/2; c1=np.array([6.9,-20.81,-51.76])
for k in P: P[k]=c1+(P[k]-c0)*s
poses={}
for v in V:
    q=np.array(J["poses"][v]); R=Rot.from_rotvec(q[:3]).as_matrix(); t=q[3:6]*s+R@(c0*s)-R@c1; poses[v]=np.r_[q[:3],t]                # x -> c0+(x-c1)/s
noms=sorted(P); ix={k:i for i,k in enumerate(noms)}; o0=2+6*len(V); AXJ=np.array(K.dt(0,1,0)); KA,KB,KC=(np.array(p) for p in (K.PATTE_A["chape"],K.PATTE_B["bout"],K.PATTE_C["bout"]))
FAR={("lh1","Sb"),("rh1","Sb"),("rh2","Sb"),("rh3","Sa"),("rh4","Sa"),("lh2","C"),("lh2","BS1"),("lh2","BS2"),("lh3","Sb")}                      # points lus sur une silhouette : poids reduit
u_=lambda v: v/np.linalg.norm(v)
def res(x,detail=False):
    f,k1=x[0],x[1]; r=[]; D=[]; Q={k:x[o0+3*ix[k]:o0+3*ix[k]+3] for k in noms}
    for i,v in enumerate(V):
        p=x[2+6*i:8+6*i]; R=Rot.from_rotvec(p[:3]).as_matrix()
        for k in OBS[v]:
            q=R@Q[k]+p[3:6]; z=max(q[2],1.0); a,b=q[0]/z,q[1]/z; g=1+k1*(a*a+b*b); w=.35 if (v,k) in FAR else 1.0; u=uv(v,k); e=(f*a*g+W_/2-u[0],f*b*g+H_/2-u[1]); r+=[w*e[0],w*e[1]]; D.append((v,k,*e))
    if detail: return D
    r+=list(3*((Q["RC"]+Q["RF"])/2-c1)); r.append(20*(np.linalg.norm(Q["Sa"]-Q["Sb"])-3.86)); r+=list(10*np.cross(u_(Q["Sa"]-Q["Sb"]),AXJ))
    A=(Q["AP"]+Q["AQ"])/2
    for q,kq in ((A,KA),(Q["B"],KB),(Q["C"],KC)): r+=list(.6*(u_(q-c1)-u_(kq-c1)))
    r+=[(f-900)/500,k1/.1]; return np.array(r)
x=np.r_[[J["f"],0.0],np.concatenate([poses[v] for v in V]),np.concatenate([P[k] for k in noms])]
for t in range(3): s_=least_squares(res,x,loss="soft_l1",f_scale=3,x_scale="jac",max_nfev=4000); x=s_.x; print("cout %.1f f %.0f k1 %.3f"%(s_.cost,x[0],x[1]))
D=res(x,True); e=np.array([d[2:] for d in D],float); print("eqm %.2f px"%math.sqrt((e**2).sum(1).mean()))
for d in sorted(D,key=lambda d:-math.hypot(d[2],d[3]))[:12]: print("  %-4s %-4s %6.1f %6.1f"%d)
Q={k:x[o0+3*ix[k]:o0+3*ix[k]+3] for k in noms}; C=np.linalg.pinv(s_.jac.T@s_.jac)*2*s_.cost/max(len(s_.fun)-len(x),1); sg=np.sqrt(np.diag(C))
for k in noms: i=o0+3*ix[k]; print("%-4s H (%7.2f %7.2f %7.2f) +- (%.2f %.2f %.2f)  T (%6.2f %6.2f %6.2f)  nb %d"%(k,*Q[k],*sg[i:i+3],*K.h(*Q[k]),sum(k in OBS[v] for v in V)))
A=(Q["AP"]+Q["AQ"])/2; L=lambda a: np.linalg.norm(a-c1)
print("anneau->A %.2f (K %.2f)  B %.2f (K %.2f)  C %.2f (K %.2f)"%(L(A),L(KA),L(Q["B"]),L(KB),L(Q["C"]),L(KC)))
json.dump(dict(f=float(x[0]),k1=float(x[1]),poses={v:list(map(float,x[2+6*i:8+6*i])) for i,v in enumerate(V)},points={k:list(map(float,Q[k])) for k in noms}),open(W+"/train/travail/verin/faisceau_att3.json","w"),indent=1)
