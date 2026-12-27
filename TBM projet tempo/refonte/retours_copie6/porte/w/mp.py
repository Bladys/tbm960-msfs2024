import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
P="cockpit_d/integration/final/projet/model/TBM960_%s_LOD0.gltf"
M=G.Modele(P%"PORTES"); an=[a for a in M.j["animations"] if a["name"]=="PORTE_PILOTE"][0]; fin=max(float(M.lit(s["input"]).max()) for s in an["samplers"]); print("fin",fin, sorted({M.j["nodes"][c["target"]["node"]]["name"] for c in an["channels"]}))
for t in (0,.05,.1,.15,.2,.25,.3,.4,.5,.6,.7,.8,.9,1.):
    r=[]
    for n,k,mat,X,I in M.morceaux({"PORTE_PILOTE":t*fin}):
        if n in("MP_BAS_MESH","MP_HAUT_MESH") and "COUTURES" not in mat["name"] and "BANDES" not in mat["name"]: r.append((n[:7],X.min(0).round(3).tolist(),X.max(0).round(3).tolist()))
        if n=="PORTE_PILOTE_MESH" and "OUVRANTS" in mat["name"]: r.append(("porte",X.min(0).round(2).tolist(),X.max(0).round(2).tolist()))
    print(t,r)
