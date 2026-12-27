import sys; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"
for m in ("PORTES","FUSELAGE","COCKPIT"):
    M=G.Modele(P%m); print(m,[ (a["name"],len(a["channels"])) for a in M.j.get("animations",[]) if "PORTE" in a["name"] or "ESCAL" in a["name"] or "MARCHE" in a["name"] or "POIGN" in a["name"]][:20])
M=G.Modele(P%"PORTES"); 
for n,k,mat,X,I in M.morceaux():
    print(n,mat["name"],len(I),X[I].reshape(-1,3).min(0).round(3),X[I].reshape(-1,3).max(0).round(3))
