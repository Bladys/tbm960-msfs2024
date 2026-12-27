# -*- coding: utf-8 -*-
"""Refonte du 25/12 du relief : grain commun, couture et ruban de refonte/commun/bandes.py, plis de tension des sieges passagers."""
import os
f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/relief.py"; t = open(f, encoding="utf8").read()
def rem(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:90]); t = t.replace(a, b)
i, j = t.index("BEIGE = "), t.index("# ------------------------------------------------------------------ bruits en tuile")
t = t[:i] + '''BEIGE = np.array([205, 193, 173.])                        # LIGHT SAND, comme les sieges passagers : la couleur du cuir se change ici
BLEU = np.array([56, 93, 137.]); FIL = np.array([93, 125, 163.])      # ruban et fil de la bande commune (refonte/commun/bandes.py, lisere)
FIL_B = np.array([112, 116, 124.]); TROU = np.array([58, 50, 43.]); COUT = np.array([120, 104, 84.]); SANGLE = np.array([170, 163, 151.]); RAYURE = np.array([124, 117, 107.])
RUB = 2.3                                                 # demi-largeur du ruban, mm
T_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/travail/"


''' + t[j:]
rem('''        elif nom == "grain2"''', '''        elif nom in ("cuir", "sillon"): G = np.load(T_ + "grain.npz"); _c["cuir"], _c["sillon"] = Tuile(G["h"], 1 / 6.0), Tuile(G["S"], 1 / 6.0)
        elif nom == "grain2"''')
# champ : la peinture lit le cuir complet
rem("dt=2.0, nq=120):", "dt=.7, nq=240):")
rem("s.P = p.F(A, B); s.N = np.asarray(p.N(A, B));", "s.P = (getattr(p, \"Fp\", None) or p.F)(A, B); s.N = np.asarray(p.Np(A, B)); ")
rem("    def bords(s, t, q):", '''    def long(s, t, q0):
        """Longueur vraie (mm) le long de la ligne q = q0 : les points de couture gardent leur pas dans les virages."""
        return np.interp(np.asarray(t, float), s.t, s.dt[:, int(np.argmin(np.abs(s.q - q0)))])

    def bords(s, t, q):''')
rem("c = Champ(p, dt=2.0, nq=160 if p.genre in (\"bourrelet\", \"flanc\", \"centre\") else 90)", "c = Champ(p, .7 if p.genre in (\"bourrelet\", \"flanc\", \"centre\", \"ruban\") else 2.0, 260 if p.genre in (\"bourrelet\", \"flanc\", \"centre\") else 121)")
i, j = t.index("def cuir_nu("), t.index("G0 = np.random")
t = t[:i] + '''class Bruit:
    """Bruit lisse periodique (B-spline cubique), centre, ecart type 1 ; coordonnees en mailles."""

    def __init__(s, dim, graine): n = {1: 8192, 2: 512}[dim]; s.f = np.random.default_rng(graine).standard_normal((n,) * dim).astype(np.float32); s.k = 1.0; z = np.random.default_rng(1).random((dim, 20000)) * n; s.k = 1 / float(s(*z).std())

    def __call__(s, *x): from scipy import ndimage as ND; x = np.broadcast_arrays(*x); return s.k * ND.map_coordinates(s.f, np.stack([np.ravel(v) for v in x]), order=3, mode="grid-wrap", prefilter=False).reshape(np.shape(x[0]))


B1, B2 = Bruit(1, 5), Bruit(2, 6)
GAIN = 1.35                                               # la carte a 4 px/mm adoucit les sillons de 0,6 mm : on rend au grain sa pente


def cuir_nu(r, U, V, g, pxmm, amp=1.0, use=0.0, grain=1.0, vieux=1.0):
    """Cuir commun : grain, rides obliques et fines, mollesse de la mousse, nuances ; use : 0 a 1, poli par l'usage ; grain : part du grain (0,45 sur le cuir perfore)."""
    a = .37 * g; dec = (g * 377.7, g * 913.3); G, S = bruit("cuir")(U, V, a, dec), bruit("sillon")(U, V, a, dec); k = grain * (1 - .25 * use); h = GAIN * k * G + .13 * B2(U / 34 + g * 7, V / 34 + 3) + .22 * amp * B2(U / 78 + 40 + g * 3, V / 66 + g)
    m = lisse(B2(U / 52 + 5 + g, V / 40 + 3), -.7, .9) * vieux
    for an, l, z in ((.42, 5.2, .075), (-.62, 6.4, .060), (.10, 8.5, .055)): c, s_ = math.cos(an + a), math.sin(an + a); w = .8 * B2(U / 30 + 9 * an, V / 30 + g); v = B2((-U * s_ + V * c) / l + w, (U * c + V * s_) / (6.5 * l) + 31 * an + g); h = h + z * m * (1.0 - 1.25 * np.sqrt(v * v + .015))
    r.h = r.h + h; cl, nu = np.clip(B2(U / 31 + 27 + g, V / 31), -2.2, 2.2), np.clip(.6 * B2(U / 23 + 11, V / 23 + g) + .4 * B2(U / 8 + 3, V / 8 + g), -2.2, 2.2); r.alb[:] = lin(BEIGE); r.alb *= ((1 + .016 * cl + .010 * nu) * (1 - .10 * k * S))[..., None]; r.alb *= np.stack([1 + .004 * cl, 1 + 0 * cl, 1 - .006 * cl], -1); r.rug = .455 + .032 * nu + .07 * k * S - .055 * use * (1 - S); r.occ = r.occ * (1 - .22 * k * S); return S


COUTURE = dict(ruban=(0, .9, .36, 9.5, 19.0, 0.0), point=(0, .9, .20, 8.0, 10.0, 0.0), joint=(.30, .8, .42, 13.0, 26.0, 0.0))


def tension(r, d, s, genre, g, cote=1):
    """Plis de tension en travers d'une couture, irreguliers, qui meurent sur le panneau (meme dessin que les sieges passagers)."""
    p, w, amp, pas, portee, d0 = COUTURE[genre]; d = np.maximum(d, 0); h = -p * np.exp(-(d / w) ** 2); g = g * 37.7 + (cote > 0) * 11.3; k = .75 + .55 * np.clip(B1(s / 34.0 + g), -1.3, 1.6); R = portee * (1 + .30 * B1(s / 21.0 + g + 400)); y = s + .30 * d * B1(s / 46.0 + g + 900); v = B2(2 * y / pas, d / (1.5 * portee) + g); v2 = B2(2 * y / (2.3 * pas) + 70, d / (3.0 * portee) + g + 9)
    f = (np.sqrt(v * v + .05) - .75) * .75 + .25 * v; f2 = np.sqrt(v2 * v2 + .05) - .75; m = 1 - np.exp(-(d / 1.6) ** 2); r.h = r.h + h + amp * np.clip(k, 0, 1.7) * m * (f * np.exp(-(d / R) ** 1.4) + .8 * f2 * np.exp(-(d / (1.9 * R)) ** 1.6))


def couture(r, d, larg=1.5, prof=1.0, arrondi=3.0, bomb=.35, sale=.5):
    """Couture simple : deux bords replies qui se touchent. Le grand pli est deja dans la nappe ; ici, le trait et son ombre."""
    a = np.abs(d); r.h = r.h - prof * np.exp(-(a / (larg * .55)) ** 1.6) - bomb * np.exp(-(a / arrondi) ** 2); r.teinte(.80 * np.exp(-(a / (larg * .50)) ** 2), COUT); r.alb *= (1 - .16 * sale * np.exp(-(a / 4.0)))[..., None]; r.occ = r.occ * (1 - .72 * np.exp(-(a / (larg * .75)) ** 2)) * (1 - .22 * np.exp(-(a / 4.5))); r.rug = r.rug + .10 * np.exp(-(a / 1.4) ** 2)


def fil(r, s, y, pxmm, coul=FIL, g=1, pas=4.2, long_=3.1, diam=.78, incl=.10):
    """Rang de points sellier : fil epais, chaque point plonge dans son trou. s le long, y en travers (mm)."""
    q = s / pas + .37 * g; i = np.floor(q); dx = (q - i - .5) * pas; m = i.astype(np.int64) - int(i.min()) if i.size else i.astype(np.int64); D = np.random.default_rng(int(97 * g) + 5).random((int(m.max()) + 1 if m.size else 1, 4)) - .5; d = D[m]; x = dx + .16 * d[..., 0]; w = y - incl * x - .10 * d[..., 1]; t = np.clip(np.abs(x) / (long_ / 2 * (1 + .10 * d[..., 2])), 0, 1.4); R = diam / 2 * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 7, .04, 1)) * (1 + .10 * np.exp(-(t / .45) ** 2)); rond = np.sqrt(np.clip(1 - (w / np.maximum(R, 1e-6)) ** 2, 0, 1)); dans = np.clip((R - np.abs(w)) * pxmm + .5, 0, 1) * np.clip((1 - t) * long_ / 2 * pxmm + .5, 0, 1); arc = .40 * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 3, 0, 1)); brin = np.sin(2 * np.pi * (x + .85 * w) / .78)
    trou = np.exp(-(((np.abs(dx) - pas / 2) / .50) ** 2 + (y / .40) ** 2) ** 1.4); sil = np.exp(-(y / 1.25) ** 2); r.h = r.h - (.20 * trou + .22 * sil) * (1 - dans) + dans * (arc * rond + .03 * brin * rond); omb = np.clip(.40 * np.exp(-(np.maximum(np.abs(w) - R, 0) / .34) ** 2) * (t < 1.12) + .80 * trou, 0, .88) * (1 - dans); r.alb *= (1 - omb)[..., None]; r.teinte(dans, coul, .62); r.alb *= (1 - dans * (1 - (1 + .10 * d[..., 3]) * (.78 + .26 * rond) * (.92 + .08 * brin)))[..., None]; r.occ = r.occ * (1 - .5 * omb) * (1 - .25 * dans * (1 - rond))


def surpiqure(r, d, s, pxmm, coul=FIL_B, long=3.1, pas=4.2, larg=.39, dec=0.0, sillon=.35, froisse=.12):
    """Rang de points isole (appuie-tete, accoudoir, dos)."""
    r.h = r.h - sillon * np.exp(-(d / 1.4) ** 2); fil(r, s + dec, d, pxmm, coul, 1 + dec, pas, long, 2 * larg); tension(r, np.abs(d), s, "point", 3 + dec, np.sign(d))


def perfore(r, x, y, marge, pxmm, pas=5.0, d=1.0):
    """Trous en quinconce (5 x 8,53 mm, 1 mm, bords rentres) : x en travers (0 a l'axe), y le long. marge : 0..1, pas de trou a 0."""
    b = 8.53 / 2; j = np.round(y / b); best = np.full(np.shape(x), 9e9)
    for k in (-1, 0, 1): jj = j + k; o = np.where(jj % 2 == 0, 0, pas / 2); i = np.round((x - o) / pas); best = np.minimum(best, np.hypot(x - i * pas - o, y - jj * b))
    m = np.clip((d / 2 + .04 - best) * pxmm + .5, 0, 1) * marge; r.h = r.h - marge * (.10 * (1 - lisse(best, .5, 1.25)) + .50 * (1 - lisse(best, .30, .68))); r.teinte(m * .94, TROU, .85); r.occ = r.occ * (1 - .65 * m) * (1 - .15 * marge * (1 - lisse(best, .5, 1.1)))


''' + t[j:]
i, j = t.index("def assise_centre("), t.index("def coque(ch")
t = t[:i] + '''def assise_centre(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 0.0); dt = s - ch.long(c.t_couture, 0.0); cuir_nu(r, U, V, 1.0, pxmm, use=.8 * lisse(t, 40, 110) * lisse(t, 420, 330), grain=.55); perfore(r, x, dt + 2.13, doux(e, 3.2, 3.8) * doux(np.abs(dt), 4.0, 4.6), pxmm); couture(r, e, 1.3, .8); couture(r, dt, 1.6, 1.0); tension(r, e, s, "joint", 1); tension(r, np.abs(dt), x, "joint", 2, np.sign(dt)); return r


def assise_bourrelet(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 1.5); cuir_nu(r, U, V, 2.0, pxmm, use=.6 * lisse(t, 40, 110) * lisse(t, 420, 330) * lisse(x, 90, 50)); couture(r, x, 1.3, .8); tension(r, x, s, "joint", 4); tension(r, e + RANG, ch.long(t, 2.0), "ruban", 5); return r


def ruban(ch, t, q, U, V, pxmm):
    """Bande cousue : le ruban de daim bombe et rentre entre deux joncs de cuir, un rang de points sellier de chaque cote."""
    r = Rendu(np.shape(t)); x, e = ch.bords(t, q); y = x / np.maximum(x + e, 1e-6) * C.BANDE - C.BANDE / 2; cuir_nu(r, U, V, 3.0, pxmm, .3, grain=.7, vieux=.4); a = np.abs(y); sm = ch.long(t, 2.5); g = 1.0 if ch.p.nom.startswith("assise") else 5.0
    for i, (y0, q0) in enumerate(((-C.BANDE / 2 + C.RANG, 2 + C.RANG / C.BANDE), (C.BANDE / 2 - C.RANG, 3 - C.RANG / C.BANDE))): s = ch.long(t, q0); fil(r, s, y - y0, pxmm, FIL, g + i); tension(r, np.abs(y - y0) * .9, s, "point", g + i, np.sign(y - y0))
    dans = np.clip((RUB - a) * pxmm + .5, 0, 1); bord = np.exp(-(np.maximum(a - RUB, 0) / .60) ** 2) * (1 - dans); duv, nap = bruit("daim")(U, V, .2), B2(sm / 9, y / 6 + g); hr = .55 * np.sqrt(np.clip(1 - (a / (RUB + .12)) ** 2, 0, 1)) - .22 + .012 * duv + .05 * nap; r.h = r.h * (1 - dans) + dans * hr - .42 * bord; r.alb *= (1 - .62 * bord)[..., None]; r.teinte(dans, BLEU, .86); r.alb *= (1 + dans * (.09 * nap + .05 * duv))[..., None]; r.alb *= (1 - .45 * dans * np.clip(a / RUB, 0, 1) ** 6)[..., None]; r.occ = r.occ * (1 - .5 * bord) * (1 - .35 * dans * np.clip(a / RUB, 0, 1) ** 8); return r


RANG = C.RANG


def flanc(ch, t, q, U, V, pxmm):
    """Flanc bombe : plis de tension sous le ruban, longs plis souples qui descendent vers le bord roule, ourlet du bas."""
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 0.0); cuir_nu(r, U, V, 4.0, pxmm, 1.0); tension(r, x + RANG, s, "ruban", 7); L = x + e; k = x / np.maximum(L, 1e-6); m = lisse(L, 25, 50); v = B2(s / 26 + .5 * B2(s / 60, k * 1.5), k * .8 + 5); r.h = r.h + .42 * m * np.sin(np.pi * np.clip(k, 0, 1)) * (1 - 1.25 * np.sqrt(v * v + .03)); ou = np.exp(-((e - 6.0) / .9) ** 2) * m; r.h = r.h - .30 * ou; r.occ = r.occ * (1 - .25 * ou) * (1 - .35 * np.exp(-e / 3.0) * m); return r


def dossier_centre(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 0.0); a = s - ch.long(c.t_reins, 0.0); b = s - ch.long(c.t_travers, 0.0); haut_ = lisse(a, -2, 2); cuir_nu(r, U, V, 5.0, pxmm, use=.7 * lisse(t, 110, 180) * lisse(t, 540, 460), grain=1 - .45 * haut_); perfore(r, x, a + 2.13, doux(e, 3.2, 3.8) * doux(a, 4.0, 4.6) * doux(np.abs(b), 4.0, 4.6) * lisse(t, c.L - 30, c.L - 34), pxmm); couture(r, e, 1.3, .8)
    for d, n in ((a, 11), (b, 12)): couture(r, d, 1.6, 1.0); tension(r, np.abs(d), x, "joint", n, np.sign(d))
    tension(r, e, s, "joint", 13); return r


def dossier_bourrelet(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); k = np.clip(q - 1, 0, 1); s = ch.long(t, 1.5); cuir_nu(r, U, V, 6.0, pxmm, use=.35 * lisse(t, 110, 180) * lisse(x, 80, 40)); couture(r, x, 1.3, .8); tension(r, x, s, "joint", 14); tension(r, e + RANG, ch.long(t, 2.0), "ruban", 15)
    for d, n in ((c.arc(t, k), 16), (c.reins(t, k), 17)): couture(r, d, 1.4, .9); tension(r, np.abs(d), x, "joint", n, np.sign(d))
    return r


''' + t[j:]
rem("surpiqure(r, d - 5.0, s, pxmm, FIL_B, 3.6, 5.2, .36, sillon=.40, froisse=.16); return r\n\n\ndef tete_joue", "surpiqure(r, d - 5.0, s, pxmm); tension(r, d, s, \"joint\", 21); return r\n\n\ndef tete_joue")
rem("surpiqure(r, d - 5.0, s, pxmm, FIL_B, 3.6, 5.2, .36, dec=1.1, sillon=.40, froisse=.16); return r", "surpiqure(r, d - 5.0, s, pxmm, dec=1.1); tension(r, d, s, \"joint\", 22); return r")
rem("surpiqure(r, d - 4.2, np.asarray(t), pxmm, FIL_B, 3.6, 5.2, .34, sillon=.35, froisse=.12)", "surpiqure(r, d - 4.2, np.asarray(t), pxmm)")
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(t); os.replace(f + ".neuf", f); print("relief.py ecrit", len(t))
# peinture : teinte de creux et de crete, comme les sieges passagers
f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/peinture.py"; t = open(f, encoding="utf8").read()
rem("    def ecrit(s, M, alb,", '''    def creux(s, X, Y):
        """Creux (0 a 1) et cretes (0 a 1) d'apres la divergence des pentes a deux echelles, 1,1 et 3 mm. X, Y : normale tangente divisee par sa hauteur (droite, haut)."""
        ok = s.ok.reshape(s.h, s.w); f = lambda a: (lambda I: (I.__setitem__(s.pix, a), I)[1].reshape(s.h, s.w))(np.zeros(s.h * s.w, np.float32)); X, Y = f(X), f(Y); i = distance_transform_edt(~ok, return_distances=False, return_indices=True); X, Y = X[i[0], i[1]], Y[i[0], i[1]]; dv = -(np.gradient(X, axis=1) - np.gradient(Y, axis=0)) * s.pxmm; r = np.zeros_like(dv)
        for g, k in ((1.1, .55), (3.0, .45)): r += k * np.clip(gaussian_filter(dv, max(g * s.pxmm, .8)) * g * 2.2, -1, 1)
        r = r.ravel()[s.pix]; return np.clip(r, 0, 1), np.clip(-r, 0, 1)

    def ecrit(s, M, alb,''')
rem("np.ones(len(sx))], 1); z.ecrit(M, r_.alb, r_.occ, r_.rug, r_.met, nt, P_, nl, GROUPE[nom], r_.h)", '''np.ones(len(sx))], 1)
            if p.genre not in ("cache", "sangle", "B") and not ferme:
                g = np.minimum(1, 1.9 / np.maximum(np.hypot(nt[:, 0], nt[:, 1]), 1e-6)); nt[:, :2] *= g[:, None]; k_, c_ = z.creux(nt[:, 0], nt[:, 1]); r_.alb *= np.stack([1 + 0 * k_, 1 - .02 * k_, 1 - .05 * k_], 1) * ((1 + .035 * c_) * (1 - .22 * k_))[:, None]; r_.rug = np.clip(r_.rug - .065 * np.clip(1.6 * c_, 0, 1) + .11 * k_, .34, .90); r_.occ = r_.occ * (1 - .50 * k_)
            z.ecrit(M, r_.alb, r_.occ, r_.rug, r_.met, nt, P_, nl, GROUPE[nom], r_.h)''')
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(t); os.replace(f + ".neuf", f); print("peinture.py ecrit")
f = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/compose.py"; t = open(f, encoding="utf8").read(); rem("big = .16 + .84 * big ** .85;", "big = .08 + .92 * big ** .9;"); open(f, "w", encoding="utf8", newline="\n").write(t)
