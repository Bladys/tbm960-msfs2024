"""rentre.py : dessous de l'avion, train rentre (animations des trains au bout), pour juger l'ajustement des trappes"""
import time; t0 = time.time()
from rendu import *
def durees(m):
    d = Modele(PROJET + "model/TBM960_%s_LOD0.gltf" % m); j = d.j; o = {}
    for a in j["animations"]: o[a["name"]] = max(j["accessors"][s["input"]]["max"][0] for s in a["samplers"])
    return o
if __name__ == "__main__":
    for m in ("TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"): print(m, durees(m))
    MOD = ["FUSELAGE", "CAPOT", "AILE_GAUCHE", "AILE_DROITE", "TRAIN", "TRAIN_GAUCHE", "TRAIN_DROIT"]
    A, B = float(sys.argv[1]), float(sys.argv[2]); lv = None if "blanc" in sys.argv else "RAYSTUDIO_N530VX"
    S = Scene(MOD, dict(FUSELAGE={}, TRAIN=dict(TRAIN_AVANT=A), TRAIN_GAUCHE=dict(TRAIN_PRINCIPAL_G=B), TRAIN_DROIT=dict(TRAIN_PRINCIPAL_D=B)), livree=lv)
    V = dict(tout=((3.2, -5.2, -4.6), (0.6, -.4, -3.9), .62, (.5, -.6, .3)), princ=((2.2, -2.2, -5.4), (1.25, -.45, -4.3), .42, (.5, -.6, -.2)), avant=((.9, -1.9, -1.0), (0, -.55, -2.0), .42, (.5, -.6, .3)))
    for n in sys.argv[3].split(","):
        o, v, g, so = V[n]; rend(S, regarde(o, v, g), 1200, 800, W + "tr_%s%s.png" % (n, "_blanc" if lv is None else ""), soleil=so, mode="jeu", relief=True, ombres=False, ss=2); print(n, round(time.time() - t0, 1), flush=True)
