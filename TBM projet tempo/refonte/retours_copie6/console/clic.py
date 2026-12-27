import sys,json; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"refonte/avion/src",T+"cockpit_d/socle"]
import numpy as np, gltf_np as G, repere as R; B=R.PLANS["bandeau"]
m=json.load(open(T+"cockpit_d/zones/console/sortie/mouvements.json",encoding="utf-8")); r={x["noeud"]:x for x in json.load(open(T+"cockpit_d/integration/travail/jeu/mouvements.json",encoding="utf-8")) if x.get("zone")=="console"}
d=[x["noeud"] for x in m if {k:v for k,v in r.get(x["noeud"],{}).items() if k!="zone"}!=x]; print("mouvements console :",len(m),"exportes",len(r),"differents",d,"manquants",set(r)-{x["noeud"] for x in m})
g=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf")
for mo in g.morceaux():
    no,(i,k),mat,X,I=mo; v=str(g.N[i].get("name"))
    if "LOGEMENT" in v+str(no) or "LOGEMENT" in str(mat.get("name")): q=np.array([B.uv(p) for p in X/.0254]); print(no,v,mat.get("name"),"min",q.min(0).round(1),"max",q.max(0).round(1),len(I))
c=np.load(T+"refonte/retours_copie6/console/essai/casier.npz")["P"].reshape(-1,3)/.0254; q=np.array([B.uv(p) for p in c]); print("casier neuf min",q.min(0).round(1),"max",q.max(0).round(1))
