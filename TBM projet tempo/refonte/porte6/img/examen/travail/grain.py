import sys,json,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene
for m in ["COCKPIT","CABINE"]:
    j=json.load(open(PR+"model/TBM960_%s_LOD0.gltf"%m)); E={x["name"]:x.get("extensions",{}).get("ASOBO_material_detail_map") for x in j["materials"]}
    S=Scene([m],{},livree=None,niveau=0,dossier=PR+"model")
    G={}
    for p in S.pieces:
        d=E.get(p["mat"])
        if not d: continue
        s=slice(p["deb"],p["deb"]+p["n"]); G.setdefault(p["mat"],[[],[],d]); G[p["mat"]][0].append(S.dens[s]); G[p["mat"]][1].append(S.A[s])
    for k,(a,b,d) in sorted(G.items()):
        a=np.concatenate(a); b=np.concatenate(b); o=np.argsort(a); c=np.cumsum(b[o]); q=[a[o][np.searchsorted(c,c[-1]*f)] for f in (.1,.5,.9)]
        print(m,k,"tuile du grain (mm) p10 %.0f med %.0f p90 %.0f ; force %.2f"%(*(1000/(v*d["UVScale"]) for v in q[::-1]),d.get("detailNormalTexture",{}).get("scale",1)))
