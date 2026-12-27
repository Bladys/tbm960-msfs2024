# Profondeur des pattes de teinte (M3 + M4, meme avion) et controle sur le guide et F-HAHF
import json, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from table import tri, C
Z = K.Z; g = np.array(json.load(open(K.W + "g11_cam.json"))); h = np.array(json.load(open(K.W + "cabine_cam.json"))["EB237652"])
OB = {"R2": {"M4": (265.5, 242), "M3": (392, 183)}, "R3": {"M4": (520.5, 241), "M3": (541, 219)}, "R4": {"M4": (789, 243), "M3": (777.5, 275)}}
LU = {"R3": (411, 456), "R4": (543, 437)}
def b(n): v = Z[n + "|v"]; return np.stack([v.min(0), v.max(0)], 1).round(1).tolist()
for n, o in OB.items():
    p, e = tri(o, (-23., 14., -200.)); print(n, "patte x %.1f y %.1f a %.1f (ecart %.1f px)" % (*p, e), "| modele patte", b("ETIQUETTE_PAVE_" + n), "| verre", b("VITRE_HUBLOT_" + n), "| guide", K.proj(g, p[None])[0][0].round(0), "lu", LU.get(n))
