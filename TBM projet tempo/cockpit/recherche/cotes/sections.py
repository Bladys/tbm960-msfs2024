# -*- coding: utf-8 -*-
"""Coupes de l'interieur deja modelise : largeurs et hauteurs libres tous les 5 pouces, pieces d'enveloppe seules, plus la peau de reference"""
import sys, json, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/fuselage")
import surface_fuselage as S, cotes_fuselage as F
Z = np.load("interieur.npz"); inv = {p["nom"]: p for p in json.load(open("inventaire_pieces.json", encoding="utf-8"))}
ENV = [n for n in inv if n in ("CABINE_GARNI_HAUT_G", "CABINE_GARNI_HAUT_D", "CABINE_MUR_BAS_G", "CABINE_MUR_BAS_D", "CABINE_PAROIS_POSTE", "CABINE_PLAFOND", "CABINE_PLANCHER", "CABINE_TABLETTES", "CABINE_ARCHE", "CABINE_ACCOUDOIR_DROIT", "PP_ACCOUDOIR", "PP_GARNITURE_BAS", "PP_GARNITURE_HAUT", "PP_HABILLAGE_CLAIR", "PP_HABILLAGE_GRIS", "PP_CADRE", "PP_SEUIL", "VITRE_DROITE", "VITRE_PILOTE", "VITRE_PB_G", "VITRE_PB_D", "VITRE_DROITE_CADRE_INT", "VITRE_PILOTE_CADRE_INT", "VITRE_PB_CADRE_INT", "VITRE_PB_MONTANT_INT", "VITRE_PB_COUVRE_JOINT") or n.startswith(("PC_GARNI", "PC_HABILL", "VITRE_HUBLOT", "VITRE_F", "VITRE_R", "ISSUE_GARNI", "PC_TOLE", "PC_SEUIL"))]
G = {n: (Z[n + "|v"].astype(float), Z[n + "|i"]) for n in ENV}
def coupe(a):
    L = []
    for n, (V, I) in G.items():
        T = V[I]; z = T[:, :, 2] - a; m = (z.min(1) < 0) & (z.max(1) > 0)
        for t, q in zip(T[m], z[m]):
            P = []
            for i in range(3):
                j = (i + 1) % 3
                if q[i] * q[j] < 0: k = q[i] / (q[i] - q[j]); P.append(t[i] + k * (t[j] - t[i]))
            if len(P) == 2: L.append((n, P[0][0], P[0][1], P[1][0], P[1][1]))
    return L
def horiz(L, y, x0=0.0):
    b = {1: (99., None), -1: (99., None)}
    for n, x1, y1, x2, y2 in L:
        if (y1 - y) * (y2 - y) < 0:
            x = x1 + (y - y1) / (y2 - y1) * (x2 - x1)
            for s in (1, -1):
                if (x - x0) * s > 0 and abs(x - x0) < b[s][0]: b[s] = (abs(x - x0), n)
    return b
def vert(L, x, y0=5.0):
    h = (99., None); d = (-99., None)
    for n, x1, y1, x2, y2 in L:
        if (x1 - x) * (x2 - x) < 0:
            y = y1 + (x - x1) / (x2 - x1) * (y2 - y1)
            if y > y0 and y < h[0]: h = (y, n)
            if y < y0 and y > d[0]: d = (y, n)
    return h, d
if __name__ == "__main__":
    print(ENV); R = []
    HY = (-14.5, -10., -5., 0., 5., 10., 15., 20., 25.2, 30.)
    for a in np.arange(-90, -241, -5.0):
        L = coupe(a + .013); th = np.linspace(0, np.pi, 721); P = S.point(th, np.full(721, a)); r = dict(a=float(a), bras_m=round(float(F.arm(a)), 3), peau_demi_largeur=round(float(P[:, 0].max()), 2), peau_y_largeur=round(float(P[P[:, 0].argmax(), 1]), 1), peau_toit=round(float(P[0, 1]), 2), peau_ventre=round(float(P[-1, 1]), 2))
        PI = S.point(th, np.full(721, a), -2.6); r["garniture_theorique_demi_largeur"] = round(float(PI[:, 0].max()), 2)
        for y in HY:
            b = horiz(L, y); r["g_%g" % y] = [round(b[1][0], 1), b[1][1]] if b[1][1] else None; r["d_%g" % y] = [round(b[-1][0], 1), b[-1][1]] if b[-1][1] else None
        for x in (0.5, 11.4, -11.4, 15.0, 18.0):
            h, d = vert(L, x); r["haut_x%g" % x] = [round(h[0], 1), h[1]] if h[1] else None; r["bas_x%g" % x] = [round(d[0], 1), d[1]] if d[1] else None
        R.append(r)
    json.dump(R, open("sections.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    f = lambda v: "%5s" % (v[0] if v else "--")
    print("a     | demi-largeur gauche aux hauteurs", HY); 
    for r in R: print("%6.0f %.3f peau %5.2f toit %5.2f ventre %6.2f |" % (r["a"], r["bras_m"], r["peau_demi_largeur"], r["peau_toit"], r["peau_ventre"]), " ".join(f(r["g_%g" % y]) for y in HY), "| D", " ".join(f(r["d_%g" % y]) for y in HY), "| haut", " ".join(f(r["haut_x%g" % x]) for x in (0.5, 11.4, -11.4, 15, 18)), "| bas", " ".join(f(r["bas_x%g" % x]) for x in (0.5, 11.4, -11.4, 15, 18)))
