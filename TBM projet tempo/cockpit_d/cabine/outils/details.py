import json, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from mesures import C, S, surA, surX, surY, dos
from parois import maille, coupe
F = json.load(open(K.W + "cabine_cam.json")); print([k for k in F][:6])
CF = {k: np.array(v) for k, v in F.items() if isinstance(v, list) and len(v) == 11}
def m(k, uv): return (CF[k], np.array(uv, float)) if k in CF else (np.array(C[k]), np.array(uv, float) / S)
def pl(k, uv, n, p):
    c, u = m(k, uv); d = K.rayon(c, u)[0]; n = np.array(n, float); return c[:3] + d * (np.dot(np.array(p) - c[:3], n) / np.dot(d, n))
def d(a, b): return round(float(np.linalg.norm(np.array(a) - np.array(b))) * 25.4)
print("gobelet, diametre mm :", d(surY("M1", (1397, 704), 9.44), surY("M1", (1479, 704), 9.44)), d(surY("M3", (983, 498), 9.44), surY("M3", (1033, 503), 9.44)), d(surY("M4", (978, 567), 9.44), surY("M4", (1043, 567), 9.44)))
print("bouche av D, anneau mm (M2) :", d(surY("M2", (724, 303), 32.0), surY("M2", (815, 300), 32.0)), " (M1)", d(surY("M1", (1040, 216), 32.0), surY("M1", (1108, 218), 32.0)))
print("bouche ar D, anneau mm (M1) :", d(surY("M1", (1168, 85), 30.9), surY("M1", (1315, 105), 30.9)), "G", d(surY("M1", (612, 105), 30.9), surY("M1", (758, 95), 30.9)))
print("spot rond D (M2) :", d(surY("M2", (470, 148), 32.7), surY("M2", (675, 146), 32.7)), "anneau clair", d(surY("M2", (478, 150), 32.7), surY("M2", (665, 147), 32.7)), "centre noir", d(surY("M2", (508, 148), 32.7), surY("M2", (636, 148), 32.7)))
A = maille("CABINE_ARCHE", "CABINE_GARNI_HAUT_G", "CABINE_GARNI_HAUT_D", "CABINE_PLAFOND", "CABINE_SOUTE_PAROI")
for n, k, uv in [("objet noir sur l'arche G haut", "M2", (1090, 452)), ("objet noir sur l'arche G bas", "M2", (1110, 497)), ("creux D sur l'arche", "M2", (808, 425)), ("creux G", "M2", (1070, 418)), ("arche bord int. haut", "M2", (945, 397)), ("arche bord int. D", "M2", (760, 480)), ("arche bord int. G", "M2", (1130, 480)), ("bouche soute D", "M2", (877, 387)), ("bouche soute G", "M2", (1010, 387)), ("bas du ruban D", "M2", (853, 390)), ("bas du ruban G", "M2", (1033, 388))]:
    p = coupe(*m(k, uv), A); print("  %-32s %s" % (n, None if p is None else p.round(1)))
print("commande de teinte, largeur x hauteur mm (x -22.6) :", {w: (d(surX("M4", a, -22.3), surX("M4", b, -22.3)), d(surX("M4", h, -22.3), surX("M4", a, -22.3)), ((surX("M4", a, -22.3) + surX("M4", b, -22.3)) / 2).round(1).tolist()) for w, a, b, h in [("R2", (467, 472), (543, 472), (505, 448)), ("R3", (951, 472), (1028, 472), (990, 446)), ("R4", (1457, 474), (1541, 474), (1500, 448))]})
print("ecran PCD, zone allumee :", d(surX("M4", (727, 420), -22.6), surX("M4", (820, 420), -22.6)), "x", d(surX("M4", (775, 420), -22.6), surX("M4", (775, 475), -23.0)))
print("accoudoir de paroi interm. D (M3 / M1) :", [surX(k, uv, -22.).round(1)[[1, 2]].tolist() for k, uv in (("M1", (1228, 592)), ("M1", (1330, 690)), ("M4", (640, 685)), ("M4", (230, 675)))], "arriere D :", [surX(k, uv, -21.8).round(1)[[1, 2]].tolist() for k, uv in (("M3", (1113, 620)), ("M3", (1425, 735)), ("M4", (1245, 688)), ("M4", (1500, 688)))])
print("creux de prise sous l'accoudoir, arriere D (M4) :", [surX("M4", uv, -22.).round(1)[[1, 2]].tolist() for uv in ((1275, 705), (1390, 705), (1390, 785), (1382, 735))], "interm. (M4)", [surX("M4", uv, -22.3).round(1)[[1, 2]].tolist() for uv in ((410, 690), (660, 700), (450, 795), (455, 758))])
print("fixation basse interm. (M1) : pieds", [surY("M1", uv, -15.6).round(1)[[0, 2]].tolist() for uv in ((700, 960), (915, 960), (1005, 960), (1240, 960))], "sacoche", [surA("M1", uv, -190.).round(1)[[0, 1]].tolist() for uv in ((735, 865), (860, 865), (735, 910), (1058, 860), (1190, 860), (1190, 910))])
print("accoudoir couloir interm. (M1, releve) :", [dos("M1", uv).round(1).tolist() for uv in ((915, 475), (925, 640), (993, 475), (985, 640))])
