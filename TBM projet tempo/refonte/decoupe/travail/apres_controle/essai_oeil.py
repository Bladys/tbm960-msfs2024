import sys, os, json
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; sys.path[:0]=[D+"/decoupe",D+"/avion/src",D+"/avion/src/fuselage"]
import numpy as np, collections, loin as LO, articulation_fus as AF, jeux_fus as JF
from modules_essai import module
g=np.load(D+"/decoupe/travail/geo.npz"); I=json.load(open(D+"/decoupe/travail/inventaire.json",encoding="utf-8")); PI=I["pieces"]; noms=g["noms"]
F=[dict(nom=str(n),atlas=PI[n]["props"]["atlas"],os=PI[n]["props"]["os"],modele=module(n,I)) for n in noms]
G=LO.Geo(F,g["P"],g["C"],g["N"].reshape(-1,9),g["U"].reshape(-1,6),g["Q"],g["vu"]); G.voile=np.array([str(n).startswith("GPU_CABLE") for n in noms])[G.Q]
print("cachees d'abord",(~G.vu).sum(),"X",G.X.min((0,1)),G.X.max((0,1)),flush=True); LO.OEIL=LO.OEIL[:int(sys.argv[1])]
v=LO.vus_par_un_oeil(G,AF.etat,JF.PERCE,D+"/avion/projet/model",D+"/decoupe/travail/tmp_images")&~G.vu; print("gardees",v.sum(),collections.Counter(G.modele[v]),"%.0f cm2"%(G.aire[v].sum()*1e4))
