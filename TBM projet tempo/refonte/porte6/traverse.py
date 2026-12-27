# pour chaque point de jours.py : ce que le rayon oeil -> point traverse jusqu'au dehors (vitre = normal ; aucune vitre = vraie fente)
import sys,json,glob,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"; src=open("refonte/porte6/jours.py",encoding="utf-8").read(); i=src.index("TETES="); exec(src[i:src.index("\n",i)])
V,N=[],[]
for m in ("FUSELAGE","PORTES","CABINE","COCKPIT"):
    for n,k,mat,X,I in G.Modele(P%m).morceaux():
        if n.startswith("TBM960_COL") or "COLLISION" in n or "OCCULT" in n or "invisible" in str(mat.get("extensions","")) or mat["name"] in("CKP_PRISE","TBM960_ZONE_DE_CLIC"): continue
        T=X[I]; V.append(T); N+=[m[:3]+":"+n+"/"+mat["name"].replace("TBM960_","")]*len(T)
V=np.vstack(V); N=np.array(N); A,E,F_=V[:,0],V[:,1]-V[:,0],V[:,2]-V[:,0]; NR=np.cross(E,F_); res={}
for f in sorted(glob.glob("refonte/porte6/img/c6b/j_[012].json")):
    for x in json.load(open(f)):
        o=np.array(TETES[x["tete"]]); d=np.array(x["point"])-o; d/=np.linalg.norm(d); h=np.cross(d,F_); a=(E*h).sum(1); ok=abs(a)>1e-14; a=np.where(ok,a,1); s=o-A; u=(s*h).sum(1)/a; q=np.cross(s,E); v=(q@d)/a; t=(F_*q).sum(1)/a
        g=np.nonzero(ok&(u>=0)&(v>=0)&(u+v<=1)&(t>.01))[0]; g=g[np.argsort(t[g])]; L=[(N[k],float(t[k]),NR[k]@d<0) for k in g]; vit=[n for n,_,_ in L if "HUBLOTS" in n or "PARE_BRISE" in n or "VITRE" in n]; dev=[n for n,_,b in L if b]
        c="vitre" if vit and (not dev or all("VITRE" in n or "HUBLOTS" in n or "PARE_BRISE" in n for n in dev)) else "FENTE" if not dev else "bord"; res.setdefault(c,[]).append((x,L))
for c,l in res.items():
    print(c,len(l),"plus grande %.1f mm"%max(x["epais_mm"] for x,_ in l))
    if c!="vitre":
        for x,L in l: print("  ",x["epais_mm"],"x",x["long_mm"],x["tete"],x["dir"],x["point"],[(n,round(t,3),"dev" if b else "dos") for n,t,b in L][:6])
