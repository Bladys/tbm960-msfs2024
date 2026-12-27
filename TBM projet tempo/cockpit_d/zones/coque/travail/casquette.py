# -*- coding: utf-8 -*-
"""casquette.py : casquette en similicuir noir (levre, joues, bosse HOMESAFE), capot du montant central, volume arriere provisoire."""
from porte import *
LEV = np.array([(0, 22.005, -119.45), (2.1, 22.005, -119.45), (4.2, 22.005, -119.45), (6.5, 21.99, -119.50), (9.4, 21.94, -119.60), (11.6, 21.75, -119.80), (13.2, 21.35, -119.90), (14.5, 20.69, -119.80), (15.8, 20.08, -119.60), (17.2, 19.72, -119.60), (18.7, 19.38, -119.50), (19.9, 18.95, -119.35), (20.7, 18.31, -118.75), (21.16, 17.68, -118.10), (21.66, 17.18, -117.36), (22.24, 16.74, -116.25), (22.66, 16.18, -115.34), (22.84, 15.45, -114.99), (22.76, 14.50, -114.96), (22.60, 13.30, -114.92), (22.43, 12.42, -114.80), (22.33, 11.98, -114.56), (22.32, 11.75, -114.16), (22.38, 11.66, -113.60)])      # arete du bourrelet : levre mesuree (faits_cotes), puis joue mesuree en croisant les photos D et A
_COL = np.array([(19.22, 18.27), (19.78, 17.95), (20.62, 17.28), (21.30, 16.44), (21.72, 15.58), (22.02, 14.66), (22.17, 13.80), (22.29, 12.95), (22.37, 12.30), (22.41, 11.95), (22.43, 11.76), (22.44, 11.66)])      # bord de la joue sur la tole des colonnes (photo D, deux cotes)
def _contact():
    """bord de la casquette sur la planche : 0,5 mm au-dessus du bandeau (contour ecrit par planche_centre), puis sur la tole noire des colonnes"""
    import json; q = np.array(json.load(open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/sortie/contours.json", encoding="utf-8"))["bandeau_haut_pli"], float); q = q[(q[:, 0] > -.01)]; q = q[np.argsort(q[:, 0])]; q = q[q[:, 1] > 18.45]; x = np.array([0, 2.1, 4.2, 6.5, 9.29, 11.35, 12.80, 13.95, 14.95, 16.05, 17.30, 18.46]); y = np.interp(x, q[:, 0], q[:, 1]); sl = np.gradient(y, x); n = np.stack([-sl, np.ones(len(x))], 1); n /= np.linalg.norm(n, axis=1)[:, None]; A = np.c_[x + n[:, 0] * np.where(x > 15.5, .055, .03), y + n[:, 1] * np.where(x > 15.5, .055, .03), np.interp(x, q[:, 0], q[:, 2]) + .015]
    c = _COL; B = np.c_[c, -113.12 + .1078 * (c[:, 1] - 13.52) + np.interp(c[:, 0], [19.22, 19.78, 20.62, 21.3], [-.06, -.05, -.02, -.005])]; return np.r_[A, B]
CON = _contact()
BOR = np.array([(0, 18.98, -97.75), (2.07, 18.98, -97.83), (4.6, 18.92, -98.0), (7.3, 18.70, -98.09), (10.6, 18.23, -98.27), (13.2, 17.71, -98.68), (15.41, 17.19, -99.28), (17.6, 16.76, -100.12), (18.9, 16.56, -100.95), (19.9, 16.38, -101.65), (20.73, 16.24, -102.34)])      # bord avant, contre la glace
R_BOU = .15                                                                                                          # rayon du bourrelet : 7 a 8 mm d'epaisseur (photo A)
def casquette():
    from petits import touche, tris_de
    n = len(LEV); t = unit(np.gradient(LEV, axis=0)); w = CON - LEV; av = np.array([0, 0, 1.0]); f = np.interp(np.arange(n), [18, 23], [0, 1])[:, None]; inn = w * [1, 1, 0]; tp = t * [1, 1, 0]; tp = tp / np.maximum(np.linalg.norm(tp, axis=1), 1e-6)[:, None]; inn = unit(inn - (inn * tp).sum(1)[:, None] * tp); inn[19:] = unit(np.array([(-1, .12, 0), (-1, .15, 0), (-.97, .24, 0), (-.93, .36, 0), (-.9, .42, 0)]))
    o = unit(w * [.35, .35, 1]); o = unit(o - (o * inn).sum(1)[:, None] * inn); o = unit(o * (1 - f) + np.array([0, 1.0, .25]) * f); r = R_BOU * np.interp(np.arange(n), [0, 20, 23], [1, 1, .55])[:, None]; con = CON.copy(); F_ = LEV + inn * 2 * r + o * .16; cav = -inn * .055 * np.minimum(np.linalg.norm(con - F_, axis=1), 2.2)[:, None]; col = np.arange(n) >= 12; dos = np.where(col[:, None], con - inn * .16 * [1, 1, 0] - np.outer(inn[:, 1], [0, 0, .1078]) * .16, con + av * .55 - inn * .02)
    for k in (10, 11): dos[k, 2] = -113.12 + .1078 * (dos[k, 1] - 13.52) - (-.03 if k == 10 else -.035)      # au bout du bandeau, la doublure va jusqu'a la structure (demande de planche_centre)
    L = [dos, con, con * .66 + F_ * .34 + cav * .8, con * .30 + F_ * .70 + cav * .8, F_, LEV + inn * 1.62 * r - o * .78 * r, LEV + inn * .92 * r - o * 1.0 * r, LEV + inn * .26 * r - o * .62 * r, LEV.copy(), LEV + o * .42 - inn * .012]
    T = tris_de([m for m in noyau.NAPPES if m.noeud == "COQ_PLAFOND" and m.ile in ("pb_M",)] + [m for m in noyau.NAPPES if m.noeud == "COQ_PAROI_G" and m.ile == "entourage_porte"]); B = [p for p in BOR]
    B += [np.array(p) for p in ((21.72, 16.74, -105.2), (22.80, 16.88, -108.6), (23.00, 16.98, -111.6))]      # bord contre la glace laterale basse du pare-brise (2 a 3 mm devant)
    for y, a in ((16.92, -113.6),):
        h, _ = touche(T, np.array([19.0, y, a]), np.array([1.0, 0, 0])); h = np.array([21.50, 16.34, a]) if h is None else h; B.append(h - [.02, 0, 0]); print("bord de casquette contre la garniture", h.round(2))
    for k in range(len(B), n): B.append(LEV[k] + o[k] * .75 - inn[k] * .05)
    B = np.array(B); d = B - LEV; fl = np.interp(np.arange(n), [0, 8, 11, 14, 15, 23], [.62, .60, .36, .10, 0, 0]); up = np.array([0, 1.0, 0])
    for q in (.14, .34, .62, 1.0): L.append(LEV + d * q + up * (fl * 4 * q * (1 - q))[:, None] * .9)
    G = np.stack(L, 1); su = [1] * 4 + [3] * 5 + [2] * 4 + [3] * 5 + [2] * (n - 19); g = grille("COQ_CASQUETTE", "casquette", G, "casquette", su=su, sv=[1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1], vers=(0, 0, 1)); oriente(g, lambda P: P - np.array([0, 19.5, -112.])); m = miroir(g); bavette(g)
    # bosse de HOMESAFE
    pl = np.array([(2.433, 22.03), (2.433, 22.25), (2.42, 22.46), (2.165, 22.60), (1.772, 22.82), (1.417, 23.02), (1.063, 23.19), (.709, 23.30), (.354, 23.355), (0, 23.37)]); pl = np.r_[pl, pl[-2::-1] * [-1, 1]]; tr = rentre(np.r_[pl, [[0, 22.03]]], .157)[:-1]; tr[[0, -1], 1] = 22.0; bo = rentre(np.r_[pl, [[0, 22.03]]], -.04)[:-1]; bo[[0, -1], 1] = 22.0; b2 = rentre(np.r_[pl, [[0, 22.03]]], -.11)[:-1]; b2[[0, -1], 1] = 22.0
    hu = np.array([(4.75, 21.98), (4.2, 22.06), (3.6, 22.22), (2.75, 22.66), (2.2, 22.92), (1.8, 23.12), (1.35, 23.33), (.9, 23.49), (.45, 23.585), (0, 23.62)]); hu = np.r_[hu, hu[-2::-1] * [-1, 1]]; b2[0], b2[-1] = (2.9, 21.99), (-2.9, 21.99); z = lambda P, a: np.c_[P, np.full(len(P), a)]
    dessus = lambda P, a, k: np.c_[P[:, 0], (ys := np.interp(a, [-119.45, -110.4, -98], [21.97, 21.42, 19.0]) - .0004 * P[:, 0] ** 2 - .05) + np.maximum(P[:, 1] - 21.98, 0) * k, np.full(len(P), a)]
    L = [z(tr, -118.3), z(tr, -119.215), z(bo, -119.215), z(bo, -119.33), z(b2, -119.385), z(b2 * .55 + hu * .45, -119.36), z(hu, -119.12), z(hu + [0, -.02], -118.5), dessus(hu, -116.5, .86), dessus(hu, -113.6, .42), dessus(hu, -110.4, .0)]
    h = grille("COQ_CASQUETTE", "bosse", np.stack(L, 1), "casquette", cv=(1, 2, 3), cu=(2, 16), vers=(0, 1, -.3)); return g, h
VER = np.array([(0, 19.72, -97.50), (2.07, 19.44, -97.12), (4.6, 19.14, -97.03), (7.3, 18.73, -97.23), (10.6, 18.07, -97.73), (13.2, 17.55, -98.32), (15.41, 17.07, -98.88), (17.6, 16.58, -99.62), (19.2, 16.21, -100.31), (20.51, 15.90, -101.07), (21.91, 15.49, -102.33), (23.52, 15.05, -105.2), (24.29, 15.17, -108.6), (23.42, 16.62, -111.4), (22.72, 16.90, -113.4)])      # bas de la face interieure du pare-brise, a chaque station du bord avant
def bavette(g):
    """toile noire qui part du bord avant de la casquette et descend contre le verre jusque sous le bas du pare-brise : de dehors, on ne voit plus la planche par-dessous"""
    S_ = VER + np.array([unit([-p[0] * .5, -9.0, -4.0]) for p in VER]) * np.interp(np.arange(15), [0, 8, 10, 12, 13, 14], [0, 0, .33, .30, .06, .0])[:, None] + np.interp(np.arange(15), [0, 8, 10], [1, 1, 0])[:, None] * [0, -.15, .22]; t = np.arange(15.0); sp = PchipInterpolator(t, S_, axis=0); ve = float(g.V[-1])
    # au milieu, le bord de la toile passe devant le chant bas du verre
    def f(U, V): U, V = np.asarray(U, float), np.asarray(V, float); E = g.f(U, np.array([ve]))[:, 0]; Q = sp(np.clip(U, 0, 14)); return E[:, None] + (Q - E)[:, None] * V[None, :, None]
    b = noyau.Nappe("COQ_CASQUETTE", "bavette", f, g.U[g.U <= 14.0 + 1e-9], np.array([0, 1.0]), "noir_mat", vers=(0, 60, -40)); miroir(b)
    # envers de la peau du dessus : vu par-dessus le bandeau, sous la casquette ; sans lui le jeu montre le dehors
    def e(U, V): P = g.f(np.asarray(U, float), np.asarray(V, float)); D = np.stack([np.zeros(len(U)), np.full(len(U), -.09), np.full(len(U), -.03)], 1); D[:, 0] = -np.clip((P[:, 0, 0] - 17) / 4, 0, 1) * .09; return P + D[:, None]
    c = noyau.Nappe("COQ_CASQUETTE", "envers", e, g.U, np.array([10.45, 11.0, 12.0, ve]), "noir_mat", vers=(0, -20, -125)); miroir(c); return b
def capot_montant():
    """capot noir gaine sur la moitie haute du montant central : face plane, largeurs relevees sur la photo D, haut coupe par la surface claire du plafond"""
    import lit_photo as LP; from petits import touche, tris_de
    T = tris_de([n for n in noyau.NAPPES if n.noeud == "COQ_PLAFOND" and n.ile.startswith(("bloc_av", "pb"))]); e = 3.125; yy = [150.0, 158.9, 178, 196.7, 219, 241, 263, 285.6, 303, 312.0, 318.0, 321.5]; xa = [764.0, 764.4, 766.6, 768.9, 771.0, 773.3, 775.7, 778.2, 780.0, 781.2, 783.4, 788.5]; xb = [832.6, 832.9, 833.4, 833.3, 831.6, 829.6, 827.0, 824.4, 822.3, 821.1, 818.9, 813.8]
    o, D_ = LP.rayon("D", [(799 * e, 150.0 * e)]); Ph, _ = touche(T, o, D_[0]); Pb = LP.surf("D", [(801 * e, 316 * e)], -3.12)[0]; Ph = Ph * [0, 1, 1]; Pb = Pb * [0, 1, 1]; dl = unit(Pb - Ph); n = unit(np.cross([1.0, 0, 0], dl)); n = n * (1 if n[1] > 0 else -1); G = []      # n : vers la peau
    for y, a, b in zip(yy, xa, xb):
        P = LP.plan_("D", [(a * e, y * e), (b * e, y * e)], Ph, n); w = abs(P[1, 0] - P[0, 0]) / 2; c = np.array([0, *P.mean(0)[1:]]); s = []
        for x, k in ((w + .26, 1.0), (w + .20, .5), (w + .07, .045), (w - .07, .004), (w - .40, 0), (0, 0)):
            q = c + [x, 0, 0]; r, _ = touche(T, q - n * 1.5, n); h = max(0.0, float((r - q) @ n)) if r is not None else .9; t = max(h - .01, 0) * k + (.0 if k else 0); s.append(q + n * (t if k == 1.0 else min(t, h - .012) if h > .03 else max(h - .012, -.01)))
        s = np.array(s); G.append(np.r_[s, s[-2::-1] * [-1, 1, 1]])
    bas_ = G[-1].copy(); bas_[:, 0] *= .97; r = [touche(T, q - n * 1.0, n)[0] for q in bas_]; bas_ = np.array([(q if t is None else t - n * .012) for q, t in zip(bas_, r)]) + dl * .05; bas_[:, 0] = G[-1][:, 0] * .97; G.append(bas_); g = grille("COQ_CAPOT_MONTANT", "capot", np.array(G), "casquette", sv=[1, 1, 2, 1, 2, 2, 1, 2, 1, 1], vers=(0, 20, -150)); CAP.update(Ph=Ph, Pb=Pb, n=n); return g
CAP = {}
def arriere():
    """volume provisoire qui ferme la vue vers l'arriere"""
    a = np.array([A_PLAF_AR, -180, -205, -230, -246.0]); th = np.r_[np.linspace(-1, 1, 25)]; P0 = []
    yb = np.array([Y_PL, -10, -4, 2, 8, 12, 18, 23, 27, 30.0, 31.5, 32.2]); x_ = np.array([21.3, 21.75, 22.1, 22.6, 23.6, 23.35, 22.4, 20.7, 17.6, 12.9, 8.5, 0]); C = np.c_[x_, yb]; C = np.r_[C, C[-2::-1] * [-1, 1]]
    G = np.array([[[x, y, q] for x, y in C] for q in (A_PLAF_AR + .02, -190, -218, -246.0)]); grille("COQ_ARRIERE_PROVISOIRE", "arriere", G, "provisoire", du=True, dv=True, vers=(0, 8, -200)); yc_ = np.array([Y_PL, -10, -4, 2, 8, 12, 18, 23, Y_BANDE]); xc_ = np.interp(yc_, yb, x_)
    for c in (1, -1): grille("COQ_ARRIERE_PROVISOIRE", "arriere_cote%+d" % c, np.array([[[c * x, y, q] for x, y in zip(xc_, yc_)] for q in (A_AR + .02, A_PLAF_AR + .02)]), "provisoire", du=True, dv=True, vers=(0, 8, -160))
    s = np.array([[[x, Y_PL, q] for x in (-21.3, 0, 21.3)] for q in (A_AR + 0, -200, -246.0)]); grille("COQ_ARRIERE_PROVISOIRE", "arriere_sol", s, "moquette", du=True, dv=True, vers=(0, 1, 0))
    F_ = np.stack([C[:12], C[:11:-1][:12] if False else np.c_[-C[:12, 0], C[:12, 1]]], 1); F3 = np.concatenate([F_, np.full((12, 2, 1), -246.0)], 2); grille("COQ_ARRIERE_PROVISOIRE", "arriere_fond", F3[:-1], "provisoire", du=True, dv=True, vers=(0, 0, 1)); t = F3[-2:]; 
def tout(): r = casquette(); capot_montant(); arriere(); return r
if __name__ == "__main__":
    import apercu as A; import haut, bas, porte; haut.tout(); bas.tout(); porte.tout(); tout(); N = noyau.NAPPES; d = {}
    for n in N: d[n.noeud] = d.get(n.noeud, 0) + n.tris
    print(sum(d.values()), d); A.vues(N, ["photoD", "oeil", "casq"], "images/v5_")
