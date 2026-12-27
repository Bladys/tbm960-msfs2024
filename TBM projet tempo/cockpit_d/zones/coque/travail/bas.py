# -*- coding: utf-8 -*-
"""bas.py : flanc droit (creux, accoudoir, bas, niche de l'extincteur, logement des disjoncteurs), puits des pieds, plancher, cloison avant. Cote droit en x < 0."""
from haut import *
M_ = np.array([-1, 1, 1.0])
YC_D = [(-152.4, 1.2), (-147, 1.3), (-143.5, 1.62), (-140.75, 2.05), (-138.5, 2.55), (-136, 3.1), (-133.4, 3.65), (-131, 4.12), (-129, 4.42), (-127.6, 4.55), (-126.3, 4.5), (-124.9, 4.2), (-123.9, 3.8), (-122.6, 3.35), (-121.5, 3.1), (-120.45, 3.0), (-119.3, 3.11), (-118.2, 3.40), (-116.8, 3.75), (-115.3, 3.9)]      # crete de l'accoudoir droit
YB_D = [(-152.4, -.9), (-147, -.8), (-143.5, -.45), (-140.75, -.1), (-136, 1.0), (-131.6, 2.05), (-129.1, 2.5), (-127.6, 2.62), (-126.4, 2.45), (-125.2, 1.9), (-124.1, 1.42), (-121.5, 1.0), (-118.2, 1.1), (-115.3, 1.3)]      # dessous du boudin
XC_D = [(-152.4, 21.75), (-140.75, 21.5), (-136, 21.3), (-131, 21.12), (-124, 21.1), (-120, 21.0), (-118.2, 21.05), (-116.8, 21.50), (-115.3, 21.95)]
XR = [(-152.4, 23.72), (-146.5, 23.72), (-144.2, 23.80), (-142.4, 24.22), (-122.4, 24.25), (-120.9, 24.05), (-119.7, 23.55), (-118.6, 22.42), (-117.6, 21.55), (-116.7, 21.72), (-115.3, 22.28)]      # fond du creux, puis paroi avant ou se pose la bouche d'air
XW = lambda y: 22.55 - .0952 * (-2.1 - np.asarray(y, float))                                                           # bas du flanc : plan mesure de la plaque des disjoncteurs
def rangs_flanc(a, yc, yb, xc, xr):
    """section du flanc sous la limite claire, de haut en bas : (x, y) en valeurs absolues, un rang par colonne"""
    yl = y_limite(a); x0 = x_peau(yl, a, -1, d_limite(a)); b = np.clip((xr - xc) / 3.0, 0, 1); R = [(x0, yl), (x0 - .01, yl - .30), (x0 + (xr - x0) * .22, yl - .58), (x0 + (xr - x0) * .80, yl - .92), (xr, yl - 1.35)]
    ym = np.minimum(yc + 1.0, yl - 1.8); R += [(xr + .02, (yl - 1.35 + ym) / 2), (xr, ym), (xr - .14 * b, yc + .62), (xr - .55 * b - .02, yc + .34 * b + .28 * (1 - b)), ((xr + xc) / 2, yc + .20 * b + .12 * (1 - b)), (xc + .42, yc + .10), (xc + .16, yc), (xc + .02, yc - .24), (xc, yc - .62), (xc + .03, yb + .55), (xc + .16, yb + .18), (xc + .45, yb)]; return R
def grille_a(R, a, s=-1): return np.stack([np.stack([s * np.broadcast_to(x, a.shape), np.broadcast_to(y, a.shape), a], 1) for x, y in R], 1)
def flanc_droit():
    a = A_D; yc, yb, xc, xr = (pch(a, T_) for T_ in (YC_D, YB_D, XC_D, XR)); R = rangs_flanc(a, yc, yb, xc, xr); G = grille_a(R, a); v = (0, 6, -128); i0, i1 = 14, 18; n = len(a); ap_ = a_planche(G[n - 2, :, 1]); G[n - 2, :, 2] = ap_; G[n - 1, :, 2] = ap_ + .02; G[n - 1, :, 0] -= .55; G[n - 1, 9:, 0] = -XW(G[n - 1, 9:, 1]) - .1
    G[n - 1, :9, 0] = G[n - 2, :9, 0] - .30; G[n - 1, :9, 2] = np.maximum(G[n - 2, :9, 2] + .02, -114.46 + .1073 * G[n - 1, :9, 1] - .13)      # retour vers l'avant, jusqu'a la tole noire de planche_cotes : aucun regard ne passe entre le bord du flanc et la planche
    N = grille("COQ_PAROI_D", "flanc_d", G, "beige", vers=v, cv=(0,), trous=[(i0, i1, 2, 9)])
    q = G[n - 2, 9:]; c2 = q.copy(); c2[:, 0] = -np.maximum(pch(q[:, 1], XP), -q[:, 0] + .02); grille("COQ_PAROI_D", "boudin_bout", np.stack([q, c2], 1), "beige", du=True, dv=True, vers=(-10, 2, -100))      # bout avant du boudin
    # bouche d'air DRO_011 : trou rond dans la paroi avant du creux
    bague_ronde("COQ_PAROI_D", "flanc_d_bouche", N, (i0, i1, 2, 9), repere((-22.40, 5.37, -118.53), (.47, .38, -.795), (.861, 0, .509)), (1.36, 1.36), "beige", 5, [(-.06, -.12)])
    # bas du flanc : du dessous du boudin au plancher
    lb = [(xc + .45, yb), (XW(yb) - .05, yb - .06), (XW(yb - .5), yb - .5), (XW(-2.12), np.full(len(a), -2.12)), (XW(-9.18), np.full(len(a), -9.18)), (XW(-10.71), np.full(len(a), -10.71)), (XW(-12.2), np.full(len(a), -12.2)), (XW(-14), np.full(len(a), -14.0)), (XW(Y_PL), np.full(len(a), Y_PL))]
    b = a.copy(); b[13] = -123.55; G = grille_a(lb, b); iN0, iN1, iD0, iD1 = 8, 12, 13, 19; b[19], b[20] = -115.33, -115.30; G = grille_a(lb, b); G[19, 4, 2], G[19, 5, 2] = -116.17, -116.09; G[13, 0] = G[12, 0] * .6765 + grille_a(lb, a)[13, 0] * .3235      # meme bord que le dessous du boudin
    grille("COQ_PAROI_D", "bas_d", G, "beige", du=True, cv=(1, 2, 3, 4, 5, 6, 7), vers=v, trous=[(iN0, iN1, 1, 6), (iD0, iD1, 1, 5)])
    # niche de l'extincteur : dos et cotes, puis fond
    p = [(-131.6, 22.4), (-131.5, 22.75), (-131.42, 24.15), (-131.1, 24.42), (-129.6, 24.45), (-127.6, 24.45), (-125.8, 24.45), (-124.6, 24.42), (-124.28, 24.15), (-124.2, 22.75), (-124.1, 22.4)]; aa = np.array([q[0] for q in p]); xx = np.array([q[1] for q in p]); yb2 = pch(aa, YB_D) - .06; L = []
    for y_ in (None, "b", -2.12, -9.18, -10.71, -12.2): y = yb2 if y_ is None else (yb2 - .44 if y_ == "b" else np.full(len(aa), y_)); w = np.where(xx < 22.5, XW(y), xx); w[[0, -1]] -= (.05 if y_ is None else 0); L.append(np.stack([-w, y, aa], 1))
    N = grille("COQ_PAROI_D", "niche", np.stack(L, 1), "beige", dv=True, cu=(1, 2, 3, 7, 8, 9), vers=(-20, -3, -128)); k = [0, 4, 5, 6, 10]
    af = np.array([-131.6, -131.6, -131.6, -131.6, -129.6, -127.6, -125.8, -124.1, -124.1, -124.1, -124.1])      # memes points que le bord du bas de flanc
    for nom, col, vs in (("niche_fond", -1, (0, 1, 0)), ("niche_dessus", 0, (0, -1, 0))): q = N.P[:, col]; y_ = np.full(11, -12.2) if col else pch(af, YB_D) - .06; f1 = np.stack([-(XW(y_) - (0 if col else .05)), y_, af], 1); grille("COQ_PAROI_D", nom, np.stack([q, f1], 1), "beige", du=True, dv=True, vers=vs)
    # logement des disjoncteurs : retours de 12 mm
    q = np.array([(-115.33, float(pch(-115.33, YB_D)) - .06), (-115.33, -2.12), (-116.17, -9.18), (-116.09, -10.71), (-119.4, -10.71), (-123.55, -10.71), (-123.55, -9.18), (-123.55, -2.12), (-123.55, float(pch(-123.55, YB_D)) - .06)]); P0 = np.stack([-XW(q[:, 1]), q[:, 1], q[:, 0]], 1); P1 = P0 - [1.25, 0, 0]; grille("COQ_PAROI_D", "loge_disj", np.stack([P0, P1], 1), "beige", du=True, dv=True, vers=(-20, -5, -119.4))
XP = [(4.6, 22.30), (3.4, 22.20), (2.4, 21.90), (1.6, 21.785), (1, 21.75), (-3, 21.45), (-6.5, 21.12), (-8.3, 20.95), (-12, 20.75), (Y_PL, 20.65)]                 # panneau de pieds, vers y
_apg = [(Y_PL, 0), (-9.5, 0), (-6.5, 0), (-3.4, 0), (-2.1, .02), (-.4, .16), (1.0, .34), (2.6, .42), (4.6, .60), (6.0, .73)]
A_PG = lambda y: -115.33 + pch(y, _apg)                                                                               # bord arriere du panneau de pieds gauche : il passe devant le bord replie de l'habillage de la porte refaite
def bord_creux(b, c):
    """bord de l'anneau du creux et bord de son fond, vers la station du tour ; c : cote (-1 droite, 1 gauche)"""
    c0 = b.P[:-1, -1].mean(0); vf = np.array([float(b.V[-1])])
    def C(U): return b.f(np.asarray(U, float) % 16, vf)[:, 0]
    def D(U): q = C(U); r_ = q.copy(); r_[:, 1:] = c0[1:] + (q[:, 1:] - c0[1:]) * .91; r_[:, 0] += c * .97; return r_
    return C, D
def suit_(n, b, c): C, D = bord_creux(b, c); n.f_haut = lambda U, V: C(U)[:, None] * (1 - np.asarray(V, float)[None, :, None]) + D(U)[:, None] * np.asarray(V, float)[None, :, None]
def fond_(n, b, c): C, D = bord_creux(b, c); n.f_haut = lambda U, V: D(U)[:, None] * (1 - np.asarray(V, float)[None, :, None]) + D(16 - np.asarray(U, float))[:, None] * np.asarray(V, float)[None, :, None]
def pieds():
    """panneaux de pieds, des deux cotes, avec leur creux ovale"""
    y = np.array([4.6, 2.6, 1.3, -.4, -2.1, -3.4, -6.5, -9.5, -12.5, Y_PL]); a = np.array([-115.33, -114.6, -113.5, -112.4, -111.3, -110.2, -106, -101, -96.0, -95.4]); xx = pch(y, XP); E_ = np.array([1.0, .75, .35, .12, 0, 0, 0, 0, 0, 0]); xw = np.r_[21.05, XW(y[1:])]; xw = np.where(y > 1, 21.2, xw); G = np.array([[[-(x * (1 - e) + w * e), yy, aa] for x, yy, w in zip(xx, y, xw)] for aa, e in zip(a, E_)]); GG = np.array([[[x, yy, aa] for x, yy in zip(xx, y)] for aa in a]); GG[0, :, 2] = A_PG(y); G[0, :3, 0] = -xx[:3]; G[1, :3, 0] = -xx[:3]; G[2, :3, 0] = -xx[:3]; G[0, :3, 2] = -115.71; v = (0, 0, -106); N = grille("COQ_PIEDS_D", "pieds", G, "beige", vers=v, trous=[(1, 5, 1, 5), (0, 9, 0, 1)])
    mp = lambda c: repere((c * float(pch(-.4, XP)), -.4, -112.4), (-c, float(pch(1.6, XP) - pch(-2.4, XP)) / 4, 0), (0, 0, 1)); lv = [(-.05, -.07), (-.17, -.36)]; b = bague_ronde("COQ_PIEDS_D", "pieds_creux", N, (1, 5, 1, 5), mp(-1), (1.75, 2.35), "beige", 4, lv); C = b.P[:-1, -1]; D_ = C.copy(); c0 = C.mean(0); D_[:, 1:] = c0[1:] + (C[:, 1:] - c0[1:]) * .91; D_[:, 0] -= .97; g = np.stack([np.r_[C, C[:1]], np.r_[D_, D_[:1]]], 1); f = grille("COQ_PIEDS_D", "pieds_creux_noir", g, "noir_mat", dv=True, ku=6, vers=(0, -.4, -112.4)); suit_(f, b, -1); d = D_[[0, 1, 2, 3, 4, 5, 6, 7, 8]]; e = D_[[0, 15, 14, 13, 12, 11, 10, 9, 8]]; h = grille("COQ_PIEDS_D", "pieds_creux_fond", np.stack([d, e], 1), "noir_mat", du=True, dv=True, ku=6, vers=(1, 0, 0)); fond_(h, b, -1)
    NG = grille("COQ_PIEDS_G", "pieds_g", GG, "beige", vers=v, trous=[(1, 5, 1, 5), (0, 9, 0, 1)]); bg = bague_ronde("COQ_PIEDS_G", "pieds_creux_g", NG, (1, 5, 1, 5), mp(1), (1.75, 2.35), "beige", 4, lv)
    C = bg.P[:-1, -1]; D_ = C.copy(); c0 = C.mean(0); D_[:, 1:] = c0[1:] + (C[:, 1:] - c0[1:]) * .91; D_[:, 0] += .97; suit_(grille("COQ_PIEDS_G", "pieds_creux_noir_g", np.stack([np.r_[C, C[:1]], np.r_[D_, D_[:1]]], 1), "noir_mat", dv=True, ku=6, vers=(0, -.4, -112.4)), bg, 1); d = D_[[0, 1, 2, 3, 4, 5, 6, 7, 8]]; e = D_[[0, 15, 14, 13, 12, 11, 10, 9, 8]]; fond_(grille("COQ_PIEDS_G", "pieds_creux_fond_g", np.stack([d, e], 1), "noir_mat", du=True, dv=True, ku=6, vers=(-1, 0, 0)), bg, 1)
    # bande du haut (y 2,6 a 4,6), en deux morceaux : la tole de fond de planche_cotes passe entre les deux (a -114,2) ; a droite, retour qui ferme le jour entre le panneau et le bout du flanc
    for c, m, s_, a0 in ((-1, "COQ_PIEDS_D", "d", -115.71), (1, "COQ_PIEDS_G", "g", -115.33)):
        for nom, aa in (("ar", (a0, -114.31)), ("av", (-113.98, -111.0, -106.0, -101.0, -95.4))): grille(m, "pieds_haut_%s_%s" % (nom, s_), np.array([[[c * xx[k], y[k], float(A_PG(y[k])) if (c > 0 and nom == "ar" and a_ == a0) else a_] for k in (0, 1)] for a_ in aa]), "beige", du=True, dv=True, vers=v)
        x2, x3 = float(pch(2.6, XP)), float(pch(2.76, [(4.6, xx[0]), (2.6, xx[1])])); grille(m, "pieds_haut_entre_" + s_, np.array([[[c * x2, 2.6, a_], [c * (xx[1] + (xx[0] - xx[1]) * .08), 2.76, a_]] for a_ in (-114.31, -113.98)]), "beige", du=True, dv=True, vers=v)
    A, B_, C_, E1 = G[0, 1], G[0, 2], G[0, 3], G[0, 4]; grille("COQ_PIEDS_D", "pieds_retour_d", np.array([[A, [-22.98, 2.6, -115.42]], [B_, [-22.90, 1.3, -115.38]], [C_, [-22.68, -.4, -115.37]], [E1, E1 - [.07, 0, 0]]]), "beige", du=True, dv=True, vers=(0, 6, -140))
def plancher():
    y0, yr = Y_PL, -15.74; w = 18 / 25.4; ax = (-15.15, -5.05, 5.05, 15.15); xb = [-21.9] + [v for x in ax for v in (x - w, x + w)] + [21.9]; ar = [A_AR, -146, -139, -132.5, -126.20, -119.0, -115.70]; r = .09
    def bord(a, c): return np.where(a > -115.3, pch(np.full(np.shape(a), Y_PL), XP), XW(Y_PL)) + .05
    bandes = [(xb[0], xb[1]), (xb[2], xb[3]), (xb[4], xb[5]), (xb[6], xb[7]), (xb[8], xb[9])]
    A = np.array(ar)
    for i, (x0, x1) in enumerate(bandes):
        aa = np.array([A_AR, -146, -139, -132.5, -126.20, -119.0]); L = []; bg, bd = i > 0, i < 4      # bande de moquette entre deux rainures, bords arrondis
        P = ([(x0, yr), (x0, y0 - r), (x0 + r * .3, y0 - r * .3), (x0 + r, y0)] if bg else [(x0, y0)]); mid = [-2.05, 2.05] if i == 2 else [(x0 + x1) / 2]; P += [(m, y0) for m in mid]; P += ([(x1 - r, y0), (x1 - r * .3, y0 - r * .3), (x1, y0 - r), (x1, yr)] if bd else [(x1, y0)])
        G = np.array([[[x, y, q] for x, y in P] for q in aa]); 
        if not bg: G[:, 0, 0] = -bord(aa, -1)
        if not bd: G[:, -1, 0] = bord(aa, 1)
        t = [(4, 5, 4, 5)] if i == 2 else []; grille("COQ_PLANCHER", "moquette_%d" % i, G, "moquette", du=True, dv=True, vers=(0, 1, 0), trous=t)
    for x in ax: grille("COQ_PLANCHER", "rainure_%d" % ax.index(x), np.array([[[x - w, yr, q], [x + w, yr, q]] for q in (A_AR, -119.0)]), "noir_mat", du=True, dv=True, vers=(0, 1, 0)); grille("COQ_PLANCHER", "rainure_bout_%d" % ax.index(x), np.array([[[q, yr, -119.0], [q, y0, -119.0]] for q in (x - w, x + w)]), "moquette", du=True, dv=True, vers=(0, 0, -1))
    xs = np.array([-21.9, -15.859, -14.441, -5.759, -4.341, -2.05, 2.05, 4.341, 5.759, 14.441, 15.859, 21.9]); aa = np.array([-119.0, -115.70, -112, -108, -102, -95.36]); G = np.array([[[x, y0, q] for x in xs] for q in aa]); G[:, 0, 0] = -bord(aa, -1); G[:, -1, 0] = bord(aa, 1); grille("COQ_PLANCHER", "moquette_av", G, "moquette", du=True, dv=True, vers=(0, 1, 0), trous=[(0, 1, 5, 6)])
    grille("COQ_CLOISON", "cloison", np.array([[[x, y, -95.40] for y in (Y_PL - .02, -5, 5, 14)] for x in (-22.3, -8, 8, 22.3)]), "noir_mat", du=True, dv=True, vers=(0, 0, -1), ech=.4)
def fonds_noirs():
    """joues noires derriere les bords de la planche (deux cotes) et devant le seuil : rien a voir en temps normal, noir au lieu du dehors dans les fentes"""
    f = lambda y: -114.46 + .1073 * y + .22
    for c, s_, yy in ((1, "g", (1.6, 4.5, 7.5, 10.0)), (-1, "d", (6.6, 8.2, 10.0))): m = "COQ_PAROI_" + s_.upper(); grille(m, "joue_planche_" + s_, np.array([[[c * x, y, f(y)] for y in yy] for x in (23.0, 24.55)]), "noir_mat", du=True, dv=True, vers=(0, 6, -140))
    grille("COQ_PAROI_G", "joue_seuil", np.array([[[22.6 if x == 0 else 25.09 + (y + 12.4) * .21, y, a] for y, a in ((-12.40, -118.6), (-12.40, -117.3), (-10.9, -116.3))] for x in (0, 1)]), "noir_mat", du=True, dv=True, vers=(12, 25, -135))
def tout(): flanc_droit(); pieds(); plancher(); fonds_noirs()
if __name__ == "__main__":
    import apercu as A, haut, noyau; haut.tout(); tout(); N = noyau.NAPPES; print(sum(n.tris for n in N), boite(N)); A.vues(N, ["photoD", "droite", "droite2", "haut"], "images/v3_")
