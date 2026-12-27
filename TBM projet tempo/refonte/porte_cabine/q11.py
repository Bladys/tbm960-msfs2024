# -*- coding: utf-8 -*-
"""Coin arriere bas : ou tombent nos points sur les deux photos (pixels des agrandissements z_ho1, z_dh1), et cotes utiles a la bande grise large.   bl q11.py"""
import sys, os, json
sys.dont_write_bytecode = True
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SF = os.path.join(R, "avion", "src", "fuselage")
for p in (os.path.dirname(SF), SF): sys.path.insert(0, p)
import pieces_fus_porte_cabine as M, mouvement_fus as MF
np.set_printoptions(precision=2, suppress=True, linewidth=220)
Mo = np.array(MF.etat(cabine=1.0)["PORTE_CABINE"], float); PH = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8"))
def proj(P, ph):
    q = PH["vues"][{"dh": "dh_cabine", "ho": "ho_cabine"}[ph]]; c = PH["cameras"][q["photo"]]; W = 1200; k = W / 1154; P = np.atleast_2d(np.asarray(P, float)); O = (np.c_[P, np.ones(len(P))] @ Mo.T)[:, :3]; p = (O - np.array(c["pos"])) @ np.array(c["R"]).T
    X, Y = c["w"] / 2 + c["f"] * p[:, 0] / p[:, 2], c["h"] / 2 + c["f"] * p[:, 1] / p[:, 2]; return np.stack([((X - q["x0"]) * W / q["w"] - int(300 * k)) * 3, (Y - q["y0"]) * W / q["w"] * 3], 1)
def dis(nom, P): print("%-34s ho %s   dh %s" % (nom, " ".join("(%.0f,%.0f)" % tuple(v) for v in proj(P, "ho")), " ".join("(%.0f,%.0f)" % tuple(v) for v in proj(P, "dh"))))
s = np.r_[np.linspace(M.lieu(-8, "ar"), M.lieu(-230, "ba"), 9)]; dis("bord de la tole, coin arriere", M.pts(s, 0, 0)); print("   y,a", M.pts(s, 0, 0)[:, 1:].tolist())
for a in M.A_CR:
    H, g = M.rep_crochet(a); dis("crochet %.1f : axe, attache, pied" % a, [(H @ [x, y, 0, 1])[:3] for x, y in ((0, 0), (.6, .1), (1.95, .34), (2.4, .6))])
for a in (-232.8, -234, -235.5, -236.5, -237.0, -237.5, -238.0):
    y0 = np.interp(a, M._b0a, M._JYP) if hasattr(M, "_JYP") else M._y_pli(a); px, bx = float(M._JX(np.array([a]))[0]), float(M._JB(np.array([a]))[0]); dis("a %.1f bande u 0, 2,95 ; pli, bas" % a, [M.le_bas(a, [(0, 0)])[0], M.le_bas(a, [(2.95, 0)])[0], (px, y0, a), (bx, M.Y_BAS, a)]); print("    H :", M.le_bas(a, [(0, 0), (2.95, 0)]).tolist(), "pli", (round(px, 2), round(float(y0), 2)), "bas", (round(bx, 2), M.Y_BAS), "plancher x %.2f y %.2f" % (float(M.XPL(a)), M.Y_PL), "arc au pli %.2f, au bas %.2f" % (float(M.y_arc(px, a)), float(M.y_arc(bx, a))))
for y in (8.5, 4, 0, -4, -8, -11, -12.5, -13.5, -14.4): a = float(M._a_ar(y)); dis("bord arriere y %.1f a %.2f" % (y, a), [(float(M.x_bosse(max(y, -14.4), a)), y, a)])
print("--- (s, e, d) au bas : b0, u .8, axe du crochet")
for a in (-200, -204, -207.7, -212, -217, -221.7, -227, -232.8, -235, -236.5, -237.5):
    S = [M.le_bas(a, [(0, 0)])[0], M.le_bas(a, [(.8, 0)])[0], M.piv_crochet(a), M.le_bas(a, [(-.16, -.12)])[0]]; q = [np.concatenate(M._sed([p])) for p in S]; print(a, " ".join("s %.2f e %.2f d %.2f |" % tuple(v) for v in q))
