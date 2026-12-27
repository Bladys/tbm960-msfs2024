import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from cote_a_cote_outil import cote
O = MOI + "images/"; F = scene.charge(["FUSELAGE", "COCKPIT"], scene.FERME); F = [s for s in F if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]; peau = [i for i, s in enumerate(F) if s["noeud"] == "FUSELAGE_MESH" and s["mat"] in ("TBM960_FUSELAGE_AR", "TBM960_FUSELAGE_AV")]
V = {"joint sous l'issue de secours, z -4,46 a -4,95": ((-.05, .25, -4.45), (-.65, .14, -4.70), .16), "plafond, cote gauche, z -4,21": ((.12, .45, -4.45), (.29, .87, -4.21), .20), "plafond, cote droit, z -4,21": ((-.12, .45, -4.45), (-.29, .87, -4.21), .20), "accoudoir de paroi arriere droit": ((-.12, .22, -5.62), (-.60, .07, -5.67), .16)}
L = []
for t, (o, v, g) in V.items():
    im, Q, X = scene.rend(F, regarde(o, v, g), 560, 440, O + "tmp_eq.png", soleil=(.35, .8, .45)); a = np.asarray(Image.open(O + "tmp_eq.png").convert("RGB")).copy(); m = np.isin(Q, peau); print(t, int(m.sum()), "px", a[m].mean(0).round() if m.any() else ""); L.append((t, Image.fromarray(a)))
cote(L, O + "peau_visible.png", 440)
