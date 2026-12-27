# densite (px/mm, mediane ponderee par l'aire) et couleur moyenne de l'albedo par (module, matiere, groupe de noeuds)
import sys,re,numpy as np
from PIL import Image
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene
import os
S=Scene(["COCKPIT","CABINE","PORTES"],{},livree=None,niveau=0,dossier=PR+"model")
cache={}
def tex(u):
    if u not in cache:
        n=os.path.basename(u)
        f=None
        for d in [PR+"texture/",PR+"model/"+os.path.dirname(u)+"/"]:
            for c in [n,n+".png",n.replace(".dds",".png")]:
                if os.path.exists(d+c): f=d+c;break
            if f:break
        cache[u]=None if f is None else np.asarray(Image.open(f).convert("RGB"))
    return cache[u]
G={}
for p in S.pieces:
    n=p["noeud"]
    if p["module"]=="PORTES" and n not in ("ESCALIER_MESH","ESC_MARCHE_BAS_MESH","ESC_MARCHE_MI_MESH"): continue
    g=re.match(r"(SIE_\d+|DIS|PAL|SUP|CEN|GAU|DRO|CON|VOL|SOL)",n); key=(g.group(1) if g else n, p["mat"])
    s=slice(p["deb"],p["deb"]+p["n"]); A=S.A[s]; d=S.dens[s]; uv=S.U[s].mean(1); im=tex(p["alb"]) if p["alb"] else None
    if im is None: col=None; px=None
    else:
        h,w=im.shape[:2]; col=im[((uv[:,1]%1)*h).astype(int)%h,((uv[:,0]%1)*w).astype(int)%w]; px=d*np.sqrt(w*h)/1000
    G.setdefault(key,[]).append((A,px,col,p["alb"]))
for k,v in sorted(G.items()):
    A=np.concatenate([x[0] for x in v])
    if v[0][1] is None: print(k,"sans albedo  aire %.3f"%A.sum()); continue
    px=np.concatenate([x[1] for x in v]); C=np.concatenate([x[2] for x in v]); o=np.argsort(px); c=np.cumsum(A[o]); med=px[o][np.searchsorted(c,c[-1]*.5)]; p10=px[o][np.searchsorted(c,c[-1]*.1)]
    C_=C; print("std",np.round(C.std(0),1),end=" "); print(k[0],k[1],"aire %.3f m2  px/mm med %.2f p10 %.2f  rgb %s"%(A.sum(),med,p10,(C*A[:,None]).sum(0).astype(float)//A.sum()), os.path.basename(v[0][3]))
