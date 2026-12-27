# -*- coding: utf-8 -*-
"""petits.py : pare-soleil, extincteur, bouches d'air, levier, bouton et poignee de porte. Cotes locales en mm, posees dans H (pouces)."""
from casquette import *
import lit_photo as LP
def mm(o, n, u=(0, 0, 1)): M = repere(o, n, u); M = M.copy(); M[:3, :3] *= MM; return M
def tris_de(N): return np.concatenate([(lambda v, f: np.concatenate([v[f[:, [0, 1, 2]]], v[f[:, [0, 2, 3]]]]))(*n.maille()) for n in N])
def touche(T, o, d):
    """premier point ou le rayon (o, d) rencontre les triangles T ; et normale tournee vers o"""
    o, d = np.asarray(o, float), unit(d); a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; p = np.cross(d, e2); det = (e1 * p).sum(1); det = np.where(np.abs(det) < 1e-12, 1e-12, det); s = o - a; u = (s * p).sum(1) / det; q = np.cross(s, e1); v = (q @ d) / det; t = (e2 * q).sum(1) / det; ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-4)
    if not ok.any(): return None, None
    i = np.where(ok, t, 1e9).argmin(); n = unit(np.cross(e1[i], e2[i])); return o + d * t[i], n * (-1 if n @ d > 0 else 1)
K15 = 5000 / 1500; cP = lambda x, y: ((270 + x / 3.5556) * K15, (140 + y / 3.5556) * K15)      # pixels du detail de la photo D ou les cotes du pare-soleil ont ete lues
def oct_(l, h, c): return [(l / 2, -h / 2 + c), (l / 2, h / 2 - c), (l / 2 - c, h / 2), (-l / 2 + c, h / 2), (-l / 2, h / 2 - c), (-l / 2, -h / 2 + c), (-l / 2 + c, -h / 2), (l / 2 - c, -h / 2)]
def pare_soleil():
    T = tris_de([n for n in noyau.NAPPES if n.noeud in ("COQ_PLAFOND", "COQ_PAROI_G")]); o, D_ = LP.rayon("D", [cP(258, 78), cP(287, 160), cP(1560, 205)]); P, n0 = touche(T, o, D_[0]); n0 = unit(n0 + [0, -.6, 0]); yk = P[1] - .78; K1 = o + D_[1] * ((yk - o[1]) / D_[1][1]); E = o + D_[2] * ((yk + .10 - o[1]) / D_[2][1]); e1 = unit(E - K1); L = np.linalg.norm(E - K1) / MM; t = math.radians(34); n = unit(np.array([0, -math.cos(t), -math.sin(t)])); n = unit(n - e1 * (n @ e1)); M = mm(K1, n, e1); F1, R1 = "SUP_032_01_FIXE", "SUP_032_01"
    h = lambda M, x, y, z=0, a=0: M @ tra(x, y, z) @ rot("Z", a)
    # platine, plot, rotule verticale
    Mp = mm(P, unit(K1 - P) * .35 + n0 * .65, e1); Lp = np.linalg.norm(K1 - P) / MM; profil(F1, "platine", [(-1.0, 27.5), (3.2, 27.5), (4.0, 26.7), (4.0, 13.5)], Mp, "noir_satin", 24)
    Mv = mm(P, K1 - P, e1); profil(F1, "plot", [(2.0, 12.5), (Lp - 12, 12.5)], Mv, "noir_satin", 20)
    for s in (-1, 1): profil(F1, "vis_platine%+d" % s, [(4.0, 3.6), (5.3, 3.6), (5.8, 2.9), (5.8, 0)], h(Mp, 19.5 * s, 3), "acier", 12)
    v0 = unit(K1 - P); Mk = mm(K1 - v0 * 13.5 * MM, v0, e1); pave(F1, "noix1", np.array(oct_(31, 28, 7.5)), 0, 27, Mk, "noir_satin", .9 , bas=True); profil(F1, "vis_noix1", [(27, 6.2), (27.8, 6.2), (28.4, 5.4), (28.4, 0)], Mk, "acier", 14)
    # rotule horizontale, puis bloc qui porte le rail
    cc = [(14.5 * math.cos(w), 14.5 * math.sin(w)) for w in np.linspace(math.pi / 2, 3 * math.pi / 2, 9)]; pave(F1, "noix2", np.array([(17.5, -14.5), (17.5, 14.5)] + cc), -12.5, 12.5, h(M, 25.5, 1.5), "noir_satin", .8, bas=True); profil(F1, "vis_noix2", [(12.4, 4.6), (13.6, 4.6), (14.0, 4.0), (14.0, 1.9), (12.8, 1.9), (12.8, 0)], h(M, 25.5, 1.5), "acier", 14)
    pave(F1, "bloc3", np.array(oct_(24, 29, 3.2)), -13, 13, h(M, 55.4, 1.0), "noir_satin", .8, bas=True); profil(F1, "bouton3", [(12.8, 3.0), (14.0, 3.0), (14.3, 2.5), (14.3, 0)], h(M, 51, 9), "noir_mat", 12)
    # rail mobile : axe = axe du rail
    x0, x1 = 67.6, L; ax = h(M, 0, -1.5); sec = np.array([(-11.5, 1.5), (-11.5, 5.0), (-5.2, 5.0), (-5.2, 6.2), (8.6, 6.2), (9.4, 5.4), (9.4, -4.8), (-11.5, -4.8), (-11.5, -1.5)])[::-1]
    bout = lambda x, k: np.array([[x, v * k, w * k] for v, w in np.r_[sec, sec[:1]]]); G = np.stack([bout(x, 1) for x in (x0, x0 + 80, x0 + 160, x1 - 6, x1)], 0); N = grille(R1, "rail", ap(ax, G), "noir_satin", du=True, dv=True, cv=range(10), ku=1, kv=1); oriente(N, lambda Q, c=ap(ax, [[x0, 0, 0]])[0], e=e1: (Q - c) - ((Q - c) @ e)[..., None] * e)
    for x, s in ((x0, -1), (x1, 1)): couvercle(R1, "rail_bout%+d" % s, sec[:, :1] * 0 + sec[:, :2], 0, ax @ np.array([[0, 0, s, x], [s * 1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]) if s > 0 else ax @ np.array([[0, 0, -1.0, x], [1.0, 0, 0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]]), "noir_satin")
    for k_ in pave(R1, "rainure", rect(192, 3.0, 1.45, 201, -8.4, 2), 4.0, 5.06, ax, "noir_mat", .05): k_.haut_seul = True      # peinte dans la carte : a 0,06 mm du rail elle scintillerait
    pave(R1, "baguette", rect(L - 90, 5.0, 2.0, (L + 90) / 2 - 2, 11.6, 2), -7.5, 1.5, ax, "noir_satin", .6, bas=True)
    xb = 97.0; profil(R1, "tige", [(5.0, 5.0), (10.0, 5.0), (10.0, 4.0), (15.0, 4.0)], h(ax, xb, -8.4), "chrome", 14); zz = [(13.5, 5.0), (13.8, 7.6), (15.4, 8.0), (19.4, 8.0), (21.0, 7.2), (21.4, 6.0), (21.0, 0)]; profil(R1, "champignon", zz, h(ax, xb, -8.4), "rouge_vif", 18)
    # feuille teintee : bord haut a cran (elle passe derriere le rail), coins bas tres arrondis ; pixels lus sur la photo D, plan de la feuille
    w = -6.6; org = ap(ax, [[0, 0, w]])[0]; q = LP.plan_("D", [cP(*p) for p in [(1600, 170), (1600, 300), (1590, 340), (1500, 378), (1300, 405), (800, 418), (250, 405), (120, 385), (40, 335), (15, 290), (10, 190)]], org, n); lo = np.c_[(q - org) @ e1, (q - org) @ unit(np.cross(n, e1))] / MM; F_.feuille = lo
    u0, u1, vb = float(lo[-2:, 0].mean()) + 8.0, float(lo[:2, 0].mean()), float(lo[5, 1]); hg, hd = float(lo[-1, 1]) - 5.0, 13.0;      # 8 mm de moins au bout et 5 en haut : la feuille passe sous les noix et devant le montant quand elle tourne
    cg, cd_, hc = 78.0, 60.0, 52.0
    coin = lambda x, c, hc=52.0: vb + hc * (1 - np.clip(1 - np.clip(1 - x / c, 0, 1) ** 2.5, 0, 1) ** (1 / 2.5)); bas_ = lambda u: np.maximum(coin(u - u0, cg, 38.0), coin(u1 - u, cd_))
    us = np.unique(np.round(np.r_[u0, u0 + cg * np.array([.006, .03, .08, .17, .3, .5, .75, 1]), 40, 72, 76, 120, 180, 230, u1 - cd_ * np.array([1, .75, .5, .3, .17, .08, .03, .006, 0])], 2)); rc = min(30.0, .6 * (hg - vb - 38.0));      # le bord haut reste au-dessus du bord bas jusqu'au bout
    print('feuille : haut %.1f, bas %.1f, arrondi %.1f' % (hg, vb, rc)); hi = np.where(us <= 72, hg - rc * (1 - np.sqrt(np.clip(1 - np.clip(1 - (us - u0) / rc, 0, 1) ** 2, 0, 1))), hd); lo_ = bas_(us); e = 1.5
    us = us + 10.0 * np.clip((72 - us) / (72 - u0), 0, 1)      # 25/12, 16 h 15 : 10 mm de moins au bout, a decoupe egale (memes places dans la carte) : la peau du plafond refaite passait dans la feuille
    f = lambda z: np.array([[(u, a_ + (b_ - a_) * k, z) for k in (0, .5, 1)] for u, a_, b_ in zip(us, hi, lo_)])
    A = grille(R1, "feuille_av", ap(ax, f(w + e)), "CKP_VERRE", du=True, dv=True, ku=1, kv=1); oriente(A, lambda Q: np.broadcast_to(n, Q.shape)); B = grille(R1, "feuille_ar", ap(ax, f(w - e)), "CKP_VERRE", du=True, dv=True, ku=1, kv=1); oriente(B, lambda Q: np.broadcast_to(-n, Q.shape))
    assert (hi - lo_).min() > 1, 'feuille du pare-soleil croisee'; t_ = np.r_[np.c_[us, hi], np.c_[us, lo_][::-1]]; t_ = np.r_[t_, t_[:1]]; c0 = ap(ax, [[120, -60, w]])[0]; C = grille(R1, "feuille_tr", ap(ax, np.stack([np.c_[t_, np.full(len(t_), w - e)], np.c_[t_, np.full(len(t_), w + e)]], 1)), "CKP_VERRE", du=True, dv=True, cu=range(len(t_)), ku=1, kv=1); oriente(C, lambda Q: Q - c0)
    PS.update(axe=e1, pivot=ap(ax, [[x0, 0, 0]])[0], n=n, K1=K1, P=P, L=L)
    for k in [k for k in noyau.NAPPES if k.noeud in (F1, R1) and not getattr(k, "haut_seul", False)]: miroir(k, k.noeud.replace("_01", "_02"))
PS = {}
class F_: pass
# ---------------------------------------------------------------- bouches d'air
def bouche(noeud_fixe, noeud, c, n, u, dx, dy):
    """collerette noire a fleur du bossage, logement creux, rotule orientable avec son papillon"""
    M = mm(c, n, u)
    if noeud_fixe == "POR_013": profil(noeud_fixe, noeud + "_fond", [(-31, 24.0), (-31, 0)], M, "noir_mat", 14, ech=.3)      # a gauche la bague est celle de l'avion : integration y assoit la rotule et retire ce fond, qui ne sert qu'a porter l'axe de la porte
    else: profil(noeud_fixe, noeud + "_joint", [(-2.5, 34.6), (-.6, 34.6), (-.6, 33.6)], M, "joint", 28, ech=.7); profil(noeud_fixe, noeud + "_collerette", [(-.6, 33.8), (.5, 33.8), (1.0, 33.3), (1.4, 26.6), (1.1, 25.6), (-1.5, 24.9), (-6, 24.3), (-11.5, 23.95), (-16, 24.6), (-31, 24.0)], M, "noir_satin", 28); profil(noeud_fixe, noeud + "_fond", [(-31, 24.0), (-31, 0)], M, "noir_mat", 14, ech=.3)
    B = M @ tra(0, 0, -9) @ rot("Y", dx) @ rot("X", dy); R_ = 23.8; w = np.radians(np.linspace(88, 46, 6)); p = [(R_ * math.cos(a), R_ * math.sin(a)) for a in w] + [(19.0, 16.4), (20.2, 16.1), (20.4, 15.4), (20.0, 14.8), (4.0, 14.2), (3.9, 0)]; profil(noeud, "rotule", p, B, "noir_satin", 28, casse=(0, 5, 6, 7, 8, 9, 10, 11))
    pave(noeud, "papillon", rect(28.0, 2.0, .9, 0, 0, 2), 4.0, 14.5, B @ rot("Z", 25), "noir_mat", .4); profil(noeud, "moyeu", [(4.0, 3.2), (15.6, 3.2), (16.2, 2.6), (16.2, 0)], B, "noir_mat", 12); BO[noeud] = dict(pivot=ap(B, [[0, 0, 0]])[0], axe=unit(B[:3, 2]))
BO = {}
def bouches(): bouche("COQ_PAROI_D", "DRO_011", (-22.40, 5.37, -118.53), (.47, .38, -.795), (.861, 0, .509), 9, 14); bouche("POR_013", "GAU_034", (22.40, 5.37, -118.53), (-.47, .38, -.795), (-.861, 0, .509), 12, -8)      # celle de gauche : rotule seule, sur la porte (demande d'integration)
# ---------------------------------------------------------------- porte : levier, bouton, poignee encastree
def commandes_porte():
    T = tris_de([n for n in noyau.NAPPES if n.noeud == "POR_013"]); oe = LP.rayon("D", [(100, 100)])[0]; k = K15; c4 = lambda x, y: ((x / 2.5) * k, (710 + (y - 985) / 2.5) * k)
    # bouton
    B, nb = touche(T, oe, LP.rayon("D", [c4(535, 1112)])[1][0]); nb = unit(nb); Mb = mm(B, nb, (0, 0, 1)); profil("POR_013", "bouton_bague", [(-1.5, 25.6), (2.5, 25.4), (5.6, 24.2), (7.6, 21.8), (8.0, 19.0), (7.2, 16.6), (5.2, 15.2), (1.0, 14.4)], Mb, "noir_satin", 28, casse=()); profil("POR_013", "bouton_cuvette", [(1.0, 14.4), (.5, 13.4), (.45, 0)], Mb, "noir_mat", 28, casse=(0, 1)); profil("POR_010", "bouton", [(.45, 11.9), (4.6, 11.9), (5.3, 11.0), (5.0, 9.2), (3.9, 5.0), (3.7, 0)], Mb, "noir_satin", 24, casse=(0, 1, 2, 3)); CP["POR_010"] = dict(axe=-nb, pivot=B)
    # levier : axe horizontal, perpendiculaire a la garniture
    W, nw = touche(T, oe, LP.rayon("D", [c4(84, 1384)])[1][0]); nw = unit([-1, 0, 0]); W2, _ = touche(T, oe, LP.rayon("D", [c4(455, 1118)])[1][0]); r1 = 22.0 * MM; ro, d1 = LP.rayon("D", [c4(84, 1384), c4(452, 1120)]); xq = W[0] - .72; A = ro + d1[0] * ((xq - ro[0]) / d1[0][0]); E = ro + d1[1] * ((W2[0] - .78 - ro[0]) / d1[1][0]); dirv = E - A; dirv[0] = 0; L = np.linalg.norm(dirv) / MM; u = unit(dirv); Mw = mm([W[0], A[1], A[2]], nw, u); hx = (W[0] - A[0]) / MM; hb = (W[0] - E[0]) / MM
    profil("POR_013", "levier_cuvette", [(-1.5, 27.5), (2.6, 27.2), (3.4, 26.2), (3.4, 24.9), (2.6, 24.0), (.55, 23.4), (.45, 0)], Mw, "noir_satin", 28); profil("POR_011", "levier_axe", [(.5, 12.0), (hx - 4, 12.0)], Mw, "noir_mat", 20)
    s = [(-17.0, 0, 0, 0, 0), (-16.4, 5.5, 3.2, hx, 0), (-13.5, 11.5, 5.6, hx, 0), (-8, 15.2, 6.4, hx, 0), (0, 16.6, 6.8, hx, 0), (10, 16.0, 6.8, hx, 0), (22, 14.2, 6.2, hx + .8, .2), (36, 13.2, 5.4, hx + 1.8, .4), (60, 12.6, 5.0, (hx + hb) / 2 + 1.0, .4), (95, 12.2, 4.8, hb + .2, .2), (128, 11.8, 4.6, hb, 0), (L - 14, 11.6, 4.5, hb, 0), (L - 6, 9.8, 4.2, hb, 0), (L - 1.6, 5.6, 3.2, hb, 0), (L, 0, 0, hb, 0)]; s[0] = (-17.0, .01, .01, hx, 0); s[-1] = (L, .01, .01, hb, 0); G = []
    sec = [(1.0, 0), (.985, .55), (.90, .86), (.70, .98), (0, 1.0), (-.70, .98), (-.90, .86), (-.985, .55), (-1.0, 0), (-.93, -.72), (-.72, -1), (.72, -1), (.93, -.72), (1.0, 0)]
    for x, w, t, z, v0 in s: G.append([(x, v0 + w * a, z + t * b) for a, b in sec])
    N = grille("POR_011", "levier", ap(Mw, np.array(G)), "alu", ku=3, kv=2, cv=(0, 9, 12, 13)); c0 = ap(Mw, [[0, 0, hx]])[0]; oriente(N, lambda Q: Q - (c0 + ((Q - c0) @ u)[..., None] * u)); profil("POR_011", "levier_bouton", [(hx + 6.4, 7.0), (hx + 8.0, 7.0), (hx + 8.5, 6.4), (hx + 8.5, 0)], Mw @ tra(-1, 2.2, 0), "alu", 18); CP["POR_011"] = dict(pivot=A, axe=[-1, 0, 0], angle=math.degrees(math.atan2(u[1], u[2])), L=L)
    # poignee encastree dans l'accoudoir : cadre poli en parallelogramme, trou ovale
    c6 = lambda x, y: ((240 + (x - 1205) / 4.875) * k, (750 + (y - 985) / 4.875) * k); r, D_ = LP.rayon("D", [c6(1420, 1046), c6(1555, 1060), c6(1368, 1244), c6(1270, 1220), c6(1408, 1144)]); Q = np.array([touche(T, r, d)[0] for d in D_]); c = Q[:4].mean(0); ux = unit(Q[1] + Q[2] - Q[0] - Q[3]); uy = Q[0] + Q[1] - Q[2] - Q[3]; nn = unit(np.cross(ux, uy)); nn = nn * np.sign(nn[1]); Mh = mm(c + nn * .02, nn, uy); lo = (Q[:4] - c) @ (Mh[:3, :3] / MM) / MM; lo = lo[:, :2]; A_ = float(np.cross(np.r_[lo[1] - lo[0], 0], np.r_[lo[2] - lo[1], 0])[2]); lo = lo if A_ > 0 else lo[::-1]; CO = adouci(lo, 2.5, 5); m = len(CO); an = np.arctan2(CO[:, 1], CO[:, 0]); lx = np.ptp(lo[:, 0]) * .5 - 7.5; ly = np.ptp(lo[:, 1]) * .5; sk = 0
    ang = math.atan2(*(lo[1] + lo[2] - lo[0] - lo[3])[::-1]) if abs((lo[1] + lo[2] - lo[0] - lo[3])[0]) > abs((lo[0] + lo[1] - lo[2] - lo[3])[0]) else math.atan2(*(lo[0] + lo[1] - lo[2] - lo[3])[::-1]); demi = .5 * np.linalg.norm(lo.max(0) - lo.min(0)) - 13; larg = 8.6; ov = lambda k_, z: np.array([np.r_[np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]) @ np.array([math.copysign(demi - larg, math.cos(a - ang)) * min(1, abs(math.cos(a - ang)) * 1.6) + (larg - k_) * math.cos(a - ang), (larg - k_) * math.sin(a - ang)]), z] for a in an]); L_ = [np.c_[CO, np.full(m, -.8)], np.c_[CO, np.full(m, 1.3)], np.c_[rentre(CO, .7), np.full(m, 2.0)], ov(-1.2, 1.9), ov(0, 1.0), ov(.6, -9.0)]; G = np.array([np.r_[q, q[:1]] for q in L_]); N = grille("POR_013", "poignee_cadre", ap(Mh, np.moveaxis(G, 0, 1)), "chrome", du=True, dv=True, ku=1, kv=1, cu=()); oriente(N, lambda Q_: np.broadcast_to(nn, Q_.shape)); couvercle("POR_013", "poignee_fond", ov(.6, 0)[:, :2], -9.0, Mh, "noir_mat"); CP["encastree"] = lo.round(1).tolist()
CP = {}
# ---------------------------------------------------------------- extincteur
def extincteur():
    c = np.array([-22.66, -11.75, -127.25]); M = mm(c, (0, 1, 0), (1, 0, -.35)); E, S_ = "DIV_004", "DIV_004_FIXE"
    profil(E, "bouteille", [(0, 0), (0, 33), (2.5, 38.5), (8, 41.6), (16, 42.5), (90, 42.5), (170, 42.5), (252, 42.5), (262, 41.4), (272, 37.2), (280, 29.5), (285, 19.5), (287, 15.0)], M, "rouge_vif", 28, casse=(0, 1, 11))
    profil(E, "etiquette", [(46, 43.05), (207, 43.05)], M, "jaune", 20, arc=(-118, 118), ech=1.3); profil(E, "goulot", [(286.5, 15.2), (292, 15.2), (293, 14.2), (306, 14.2), (307, 12.6), (318.5, 12.6), (320.5, 10.5), (320.5, 0)], M, "chrome", 20)
    g = M @ tra(12, -8, 303) @ rot("Z", -30) @ rot("Y", 66); profil(E, "mano", [(0, 6), (9, 6), (9.4, 13.4), (18.4, 13.8), (19.2, 13.0), (19.2, 12.2), (18.4, 11.9)], g, "chrome", 24); profil(E, "mano_cadran", [(18.4, 12.0), (18.4, 0)], g, "blanc", 24, ech=1.6); EX["mano"] = g
    pave(E, "tete", rect(46, 21, 3.5, -6, 0, 2), 306, 322, M, "chrome", .8, bas=True)
    for s in (-1, 1):
        p = np.array([(14, 316), (2, 326), (-16, 330), (-34, 322), (-47, 300), (-52.5, 268), (-53.5, 235), (-52.5, 200), (-50.5, 172.0)]); t = unit(np.gradient(p, axis=0)); q = np.stack([-t[:, 1], t[:, 0]], 1); y0, y1 = 7.0 * s, 10.0 * s; G = np.array([[(a[0], y0, a[1]), (a[0] + b[0] * 11 * w, y0, a[1] + b[1] * 11 * w), (a[0] + b[0] * 11 * w, y1, a[1] + b[1] * 11 * w), (a[0], y1, a[1]), (a[0], y0, a[1])] for a, b, w in zip(p, q, (.7, .9, 1, 1, 1, 1, 1, .95, .8))]); N = grille(E, "levier%+d" % s, ap(M @ rot("Z", -79), G), "blanc", dv=True, cv=range(5), kv=1, ku=2); m = ap(M @ rot("Z", -79), np.array([[(a[0] + b[0] * 5.5, (y0 + y1) / 2, a[1] + b[1] * 5.5)] for a, b in zip(p, q)])); oriente(N, lambda Q, m=m: Q - m[:-1])
        for i, nn in ((0, "h"), (-1, "b")): g4 = G[i, :4]; H_ = ap(M @ rot("Z", -79), np.array([[g4[0], g4[1]], [g4[3], g4[2]]])); K = grille(E, "levier%+d_%s" % (s, nn), H_, "blanc", du=True, dv=True, ku=1, kv=1); d = (ap(M @ rot("Z", -79), np.array([G[i, 0] - G[1 if i == 0 else -2, 0]])) - M[:3, 3])[0]; oriente(K, lambda Q, d=d: np.broadcast_to(d, Q.shape))
    # raccord de sortie vers le nez, poignee rouge qui part vers l'arriere, biellette noire (photo 07b)
    B_ = M @ rot("Z", -79); profil(E, "sortie", [(8, 7.5), (22, 7.5), (22.6, 6.4), (23, 6.4), (36, 6.4), (37, 5.4), (37, 3.4), (30, 3.4), (30, 0)], B_ @ tra(4, 0, 310) @ rot("Y", 78), "chrome", 12)
    q = B_ @ tra(-30, 0, 332) @ rot("Y", 7); pave(E, "poignee_r", rect(112, 23, 6.0, 0, 0, 3), -5, 6, q, "rouge", 1.4, bas=True); EX["poignee"] = q
    pave(E, "biellette", rect(17, 40, 6.5, 0, 0, 3), 0, 3.0, B_ @ tra(-24, 13.0 * -1, 316) @ rot("X", 90) @ rot("Z", 8), "noir", .5, bas=True)
    # sangle claire du bas
    for k, z in enumerate((20.0,)): profil(S_, "collier%d" % k, [(z, 42.6), (z, 44.1), (z + .5, 44.6), (z + 19.5, 44.6), (z + 20, 44.1), (z + 20, 42.6)], M, "creme", 28)
    EX["M"] = M
EX = {}
def tout(): pare_soleil(); bouches(); extincteur()      # les commandes de la porte sont faites par refonte/porte_pilote
if __name__ == "__main__":
    import apercu as A, haut, bas, porte, casquette; haut.tout(); bas.tout(); porte.tout(); casquette.tout(); tout(); N = noyau.NAPPES; d = {}
    for n in N: d[n.noeud] = d.get(n.noeud, 0) + n.tris
    print(sum(d.values()), d); print("PS", {k: np.round(v, 2).tolist() for k, v in PS.items()}); print("feuille", F_.feuille.round(0).tolist()); print("CP", {k: ({a: np.round(b, 2).tolist() for a, b in v.items()} if isinstance(v, dict) else v) for k, v in CP.items()}); A.vues(N, ["photoD", "montant", "droite2"], "images/v6_")
