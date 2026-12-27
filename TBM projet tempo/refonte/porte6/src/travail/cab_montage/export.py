import sys, json, numpy as np, os
os.environ["ESSAI"]="apres"; E="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail/cab_montage/"; sys.path.insert(0,E); sys.dont_write_bytecode=True
import montage, rendu
S=rendu.Scene(["FUSELAGE","PORTES","CABINE","COCKPIT","TABLETTE"],{},livree=None,niveau=0,saute=("IMMAT","GPU_CABLE","CABLE_PP","TAB_ZONE"))
m=[dict(module=p["module"],noeud=p["noeud"],mat=p["mat"],g=p.get("groupe") or (p["noeud"][:-5] if p["module"]=="PORTES" and p["noeud"].endswith("_MESH") else p["noeud"] if p["module"]=="PORTES" else "FUSELAGE"),neuf=p["mat"].startswith("NEUF_"),src=p.get("src",""),deux=bool(p["deux"]),cat=p["cat"]) for p in S.pieces]
np.savez(E+"apres.npz",P=S.P,M=S.M,meta=json.dumps(m)); print(len(S.P), sorted({x["noeud"] for x in m if any(k in x["noeud"] for k in ("TAB","GAU_034","MASQUE","SOLEIL","PARE","PSO"))}))
