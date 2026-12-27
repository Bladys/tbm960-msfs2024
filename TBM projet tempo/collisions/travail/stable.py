# les volumes sont-ils les memes, releves sur les sources ou sur des modeles qui contiennent deja des volumes ? et d'un calcul a l'autre ?
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, volumes as v
def tous(): v.SUR.clear(); v.PANNEAUX.clear(); return {(m, x["nom"]): x for m in v.CONNUS for x in v.volumes(m, [n["name"] for n in v.lu(m).N if not n["name"].startswith("TBM960_COL_")])}
A = tous(); v.MODELES = "H:/TBM 980/TBM 960/TBM projet tempo/collisions/essai"; B = tous()
print(len(A), "volumes ; memes noms", A.keys() == B.keys(), "; memes faces", all(np.array_equal(A[k]["F"], B[k]["F"]) for k in A), "; ecart maximal des sommets (po)", max(np.abs(A[k]["V"] - B[k]["V"]).max() for k in A))
