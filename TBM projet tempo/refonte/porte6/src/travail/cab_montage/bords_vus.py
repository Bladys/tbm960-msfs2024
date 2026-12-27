# bl bords_vus.py : parmi les sommets de bord a plus de 4,5 degres (facettes.py) de la cabine, lesquels sont vus d'une tete ; et combien de triangles ne sont jamais vus de l'interieur
import bpy,json,numpy as np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from collections import defaultdict
E="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/cab_montage/"; A=np.load(E+"apres.npz"); P=A["P"]; M=A["M"]; me=json.loads(str(A["meta"])); inte=np.array([m["module"]!="FUSELAGE" or "INT" in m["mat"] or m["neuf"] or "PAROIS" in m["mat"] for m in me])
verre=np.array(["vitre" in m["mat"].lower() or "verre" in m["mat"].lower() or "GLAS" in m["mat"].upper() or "HUBLOT" in m["mat"].upper() or m["cat"] in ("verre",) for m in me]); k=~verre[M]; c=P.mean(1); k&=(np.abs(c[:,0])<.9)&(c[:,2]<-2.6)&(c[:,2]>-7.2); V=P[k].reshape(-1,3).astype(float); b=BVHTree.FromPolygons(V.tolist(),np.arange(len(V)).reshape(-1,3).tolist()); print("occulteurs",k.sum())
ded=[(x,y,z) for z in (-3.4,-3.62,-3.9,-4.2,-4.5,-4.8,-5.1,-5.4,-5.7,-5.95) for x,y in ((.32,.57),(-.32,.57),(0,.72),(.12,.35))]; deh=[(sx*2.2,y,z) for sx in (1,-1) for z in (-4.0,-4.8,-5.6) for y in (.35,1.0)]
def vu(p,Y):
    for y in Y:
        d=Vector(y)-Vector(p); L=d.length; d/=L
        if b.ray_cast(Vector(p)+d*.0004,d,L)[0] is None: return True
    return False
Z=np.load(E+"neuf.npz"); K=json.loads(str(Z["K"])); X=Z["P"]; I=Z["I"]; src=np.array([q["src"]=="cabine" for q in K])
tot=[0,0]
for n in sorted({q["nom"] for q in K if q["src"]=="cabine"}):
    g=np.isin(I,[j for j,q in enumerate(K) if q["nom"]==n]); x=X[g].reshape(-1,3).astype(float); u,inv=np.unique(np.round(x/2e-5).astype(np.int64),axis=0,return_inverse=True); W=np.zeros((len(u),3)); W[inv.ravel()]=x; T=inv.reshape(-1,3); e,cn=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0,return_counts=True); adj=defaultdict(list)
    for i,j in e[(cn==1)&(e[:,0]!=e[:,1])]: adj[i].append(j); adj[j].append(i)
    bad=[]
    for v,l in adj.items():
        if len(l)!=2: continue
        a,d=W[v]-W[l[0]],W[l[1]]-W[v]; la,ld=np.linalg.norm(a),np.linalg.norm(d)
        if min(la,ld)<2e-4: continue
        t=np.degrees(np.arccos(np.clip(a@d/la/ld,-1,1)))
        if 4.5<t<35 and max(la,ld)>.003: bad.append((v,t))
    if n=="CABINE_JOINTS" or n.startswith(("VITRE_HUBLOT","HUBLOT","CABINE_BOUCHES","CABINE_PLAFONN","CABINE_GARNI","CABINE_TRAPPES","ISSUE")):
        s=[(t,v) for v,t in bad if vu(W[v],ded)]; so=sum(vu(W[v],deh) for v,_ in bad) if n.startswith(("VITRE","HUBLOT")) else 0; m=max(s) if s else (0,0)
    else: s=so=m=None
    tr=X[g].astype(float); ct=tr.mean(1); nv=0
    for q in range(len(tr)):
        ps=[ct[q]]+[ct[q]*.25+tr[q][h]*.75 for h in range(3)]; nv+=not any(vu(p,ded) for p in ps)
    tot[0]+=len(tr); tot[1]+=nv; print("%-24s %5d tri dont jamais vus du dedans %5d | bords >4,5 deg %4d"%(n,len(tr),nv,len(bad)),"" if s is None else "vus %d (max %.1f a %s) ; du dehors %d"%(len(s),m[0],np.round(W[m[1]]/.0254,1) if s else "",so),flush=True)
print("total",tot)
