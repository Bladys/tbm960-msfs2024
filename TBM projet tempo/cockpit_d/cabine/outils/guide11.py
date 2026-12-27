# Cale la photo de la page 11 du guide (LONDON, 1524 x 854, vers l'arriere) puis mesure la paroi gauche et controle les cotes de N960MR
import json, sys, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
from parois import maille, coupe
Z = K.Z; M2 = np.array(json.load(open(K.W + "mr_cam.json"))["M2"], float)
cen = lambda n: ((Z[n + "|v"].min(0) + Z[n + "|v"].max(0)) / 2).astype(float)
# point du modele ou de N960MR -> pixel lu ; poids
PT = [("bouche 1 D", (-7.25, 32.1, -184.4), (561, 30), 1), ("bouche 1 G", (7.25, 32.1, -184.4), (964, 30), 1), ("bouche 2 D", (-7.1, 30.9, -217.2), (679, 249), 1), ("bouche 2 G", (7.1, 30.9, -217.2), (846, 250), 1),
      ("PCD av haut", (-22.7, 17.1, -194.3), (319, 430), 1), ("PCD ar haut", (-22.7, 17.1, -199.75), (381, 428), 1), ("PCD ar bas", (-23.1, 13.4, -199.75), (376, 493), 1), ("PCD av bas", (-23.1, 13.4, -194.3), (309, 502), 1),
      ("trou 1", (-15.5, 29.3, -182.1), (293, 74), 1), ("trou 2", (-16.7, 28.3, -182.1), (257, 103), 1),
      ("trappe D av ext", (-16.6, 27.4, -208.2), (535, 263), .7), ("trappe D ar ext", (-16.6, 27.4, -216.5), (565, 283), .7), ("trappe D ar int", (-11.5, 30.5, -216.5), (618, 249), .7), ("trappe D av int", (-11.5, 30.5, -208.2), (596, 225), .7),
      ("patte R3", (-22.3, 13.8, -207.4), (411, 456), 1), ("patte R4", (-22.3, 12.9, -232.2), (543, 437), 1), ("gobelet D", (-21.05, 9.45, -208.3), (470, 520), .7),
      ("CLOSE DOOR", (22.8, 15.6, -191.2), (1253, 460), 1)]
P = np.array([p[1] for p in PT]); U = np.array([p[2] for p in PT], float); w = np.array([p[3] for p in PT])[:, None]
def cam(q): return np.r_[q[:6], q[6], 762., q[7], q[8], q[9]]
f = lambda q: np.r_[((K.proj(cam(q), P)[0] - U) * w).ravel(), q[8] * 3, q[9] * 3]
best = None
for a0 in (-150., -160., -168.):
    for y0 in (12., 18.):
        for foc in (450., 600., 800.):
            r = least_squares(f, np.r_[0., y0, a0, M2[3:6], foc, 427., 0., 0.], loss="soft_l1", f_scale=2., x_scale=np.r_[1, 1, 1, .02, .02, .02, 10, 5, .01, .01], max_nfev=400)
            if best is None or r.cost < best.cost: best = r
c = cam(best.x); json.dump(c.tolist(), open(K.W + "g11_cam.json", "w")); E = K.proj(c, P)[0] - U
if __name__ == "__main__":
    print("cout %.1f  camera" % best.cost, c.round(3)); [print("  %-18s %5.1f %5.1f px" % (p[0], *e)) for p, e in zip(PT, E)]
    MB = maille("CABINE_MUR_BAS_G"); MH = maille("CABINE_GARNI_HAUT_G")
    def q(uv, m): r = coupe(c, np.array(uv, float), m); return None if r is None else np.array(r).round(1).tolist()
    def X(uv, x): d = K.rayon(c, np.array(uv, float))[0]; return (c[:3] + d * ((x - c[0]) / d[0])).round(1).tolist()
    print("controle : bouche 3", K.proj(c, np.array([[-6.35, 29.9, -233.], [6.35, 29.9, -233.]]))[0].round(0).tolist(), "lu (704,299) (821,299)")
    print("controle : poignee de porte", X((1008, 490), 21.5), X((1083, 498), 21.5), "attendu a -220.9 y 10.8 et a -208.2 y 11.8")
    print("trappe G", {n: q(uv, MH) for n, uv in {"ar int": (1013, 130), "av int": (1095, 46), "av ext": (1214, 115), "ar ext": (1105, 187)}.items()})
    for n, uv in {"gobelet volet haut ar": (1162, 586), "volet haut av": (1233, 609), "volet bas ar": (1160, 634), "volet bas av": (1232, 659), "creux haut ar": (1178, 583), "creux haut av": (1234, 598), "defense de fumer": (1336, 653), "fumer bord ar": (1322, 645), "fumer bord av": (1350, 662), "fumer haut": (1332, 637), "fumer bas": (1341, 670),
                  "joint vertical haut": (1137, 576), "joint vertical bas": (1139, 664), "couture horiz. 1": (1200, 698), "couture horiz. 2": (1300, 732), "couture horiz. 3": (1355, 763), "accoudoir pointe ar": (1213, 710), "accoudoir milieu": (1265, 748), "accoudoir av": (1320, 787), "jonc bas av": (1392, 650), "jonc bas ar": (1160, 575)}.items():
        print("  %-24s mur %s   plan x 21.5 %s" % (n, q(uv, MB), X(uv, 21.5)))
    print("escalier replie, plan x 21 :", {n: X(uv, 21.) for n, uv in {"limon ar haut": (1002, 557), "limon av haut": (1095, 612), "limon av bas": (1100, 795), "platine poignee av": (1075, 626), "platine poignee ar": (1052, 612), "etiquette bas": (1000, 778)}.items()})
