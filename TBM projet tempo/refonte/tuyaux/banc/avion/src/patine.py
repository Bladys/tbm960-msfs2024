# -*- coding: utf-8 -*-
"""Patine : ce que le service laisse sur un avion bien entretenu. S'applique aux cartes cuites, avant l'ecriture des textures finales (numpy, scipy, pillow).

Tout est place dans l'espace de l'avion (carte des positions et des orientations), pas dans la texture : une coulure traverse les joints entre ilots sans rupture.
Repere H : x vers la gauche de l'avion, y vers le haut, a vers le nez, en pouces. Couleurs lineaires.
Observations qui ont servi de modele (TBM 960 de 2024, photo de face ; F-HAHF, N961PG) : petits eclats sombres ou brun rouge dans le blanc, graisse brun orange au bord des
pieces qui tournent, vernis rouge de freinage sur les ecrous, mastic noir pose a la main, poussiere claire sur l'epaule du pneu, bande de roulement un peu brune."""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ND


class Feuille:
    """Cartes d'un atlas en memoire : c (couleur lineaire), rug, met, ao, num (finition), P (position H), N (orientation H), px (taille d'un pixel en pouces)."""

    def __init__(self, T, nom, c, orm, ao, num, ordre):
        self.c, self.orm, self.ao, self.num, self.ordre = c, orm, ao, num, ordre; self.n = c.shape[0]; f = os.path.join(T, nom + "_position.npy"); p = np.load(f)[::-1]; self.vide = p.min(2) < -99
        self.P = np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1); o = np.asarray(Image.open(os.path.join(T, nom + "_orient.png")).convert("RGB"), np.float32) / 255 * 2 - 1; self.N = np.stack([o[..., 0], o[..., 2], -o[..., 1]], -1); g = np.sqrt(sum(np.square(np.diff(self.P[..., i], axis=1, append=self.P[..., -1:, i])) for i in range(3))); g = g[(~self.vide) & (g > 1e-4) & (g < .2)]; self.px = float(np.median(g)) if len(g) else .02

    def est(self, *noms):
        m = np.zeros(self.num.shape, bool)
        for f in noms:
            if f in self.ordre: m |= self.num == self.ordre.index(f)
        return m & ~self.vide

    def teinte(self, k, couleur, rug=None, met=None):
        """melange la couleur (et la rugosite, le metal) avec le poids k (0..1)."""
        k = np.clip(k, 0, 1).astype(np.float32); m = k > .002; w = k[m]; self.c[m] = self.c[m] * (1 - w[:, None]) + np.asarray(couleur, np.float32) * w[:, None]
        if rug is not None: self.orm[..., 1][m] = self.orm[..., 1][m] * (1 - w) + rug * w
        if met is not None: self.orm[..., 2][m] = self.orm[..., 2][m] * (1 - w) + met * w

    def fonce(self, k):
        """multiplie la couleur par 1 - k."""
        self.c *= (1 - np.clip(k, 0, 1))[..., None].astype(np.float32)


_R = {}


def bruit3(P, maille, octaves=3, graine=0, gain=.55):
    """bruit de valeur a trois dimensions, centre, d'ecart type 1. maille : taille du plus grand motif en pouces, scalaire ou (x, y, a)."""
    m = np.broadcast_to(np.asarray(maille, np.float32), 3); out = np.zeros(P.shape[:-1], np.float32); a = 1.0; s = 0.0
    for o in range(octaves):
        g = _R.setdefault((graine, o), np.random.default_rng(1000 * graine + o).standard_normal((48, 48, 48)).astype(np.float32)); q = [(P[..., i] / m[i] * 2 ** o + 17.3 * (o + 1)).ravel() for i in range(3)]; out += a * ND.map_coordinates(g, q, order=1, mode="grid-wrap").reshape(out.shape); s += a * a * .30; a *= gain
    return out / np.sqrt(s)


def br(F, m, maille, octaves=3, graine=0):
    """bruit3 calcule seulement sur les pixels du masque, nul ailleurs."""
    out = np.zeros(m.shape, np.float32)
    if m.any(): out[m] = bruit3(F.P[m], maille, octaves, graine)
    return out


def marche(x, a, b):
    """passage lisse de 0 (x <= a) a 1 (x >= b) ; a > b renverse le sens."""
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def eclats(F, masque, par_po2, r=(.010, .034), poids=None, graine=0, tons=(((.050, .044, .036), .55), ((.150, .050, .022), .30), ((.330, .330, .320), .15))):
    """petits eclats de peinture : taches irregulieres d'un a quelques pixels, plus denses la ou poids est grand."""
    rng = np.random.default_rng(graine); I = np.nonzero(masque.ravel())[0]
    if not len(I): return 0
    aire = len(I) * F.px ** 2; k = rng.poisson(aire * par_po2); w = None
    if poids is not None: w = np.clip(poids.ravel()[I], 0, None).astype(np.float64) + 1e-6; w /= w.sum()
    C = rng.choice(I, size=min(k, len(I)), replace=False, p=w); n = F.n; pr = np.cumsum([t[1] for t in tons]); pr /= pr[-1]
    for c in C:
        y0, x0 = divmod(int(c), n); q = np.exp(rng.uniform(np.log(r[0]), np.log(r[1]))) / F.px; h = int(np.ceil(q * 1.5)) + 1; a, b = max(0, y0 - h), min(n, y0 + h + 1); d, e = max(0, x0 - h), min(n, x0 + h + 1); Y, X = np.mgrid[a:b, d:e]; Y = Y - y0 + rng.uniform(-.4, .4); X = X - x0 + rng.uniform(-.4, .4); t = np.arctan2(Y, X); f = rng.uniform(0, 6.28, 3); R = q * (1 + .28 * np.sin(2 * t + f[0]) + .16 * np.sin(3 * t + f[1]) + .12 * np.sin(5 * t + f[2])); m = np.clip(R - np.hypot(X, Y) + .5, 0, 1) * masque[a:b, d:e] * rng.uniform(.6, 1.0); col = np.array(tons[int(np.searchsorted(pr, rng.random()))][0], np.float32); v = F.c[a:b, d:e]; F.c[a:b, d:e] = v * (1 - m[..., None]) + col * m[..., None]; F.orm[a:b, d:e, 1] = F.orm[a:b, d:e, 1] * (1 - m) + .62 * m
    return len(C)


def rayures(F, masque, nombre, longueur=(.15, .7), couleur=(.42, .41, .39), rug=.35, met=.6, graine=0, angle=None, force=.7):
    """fines rayures droites ou un peu courbes, tracees dans l'atlas."""
    rng = np.random.default_rng(graine); I = np.nonzero(masque.ravel())[0]
    if not len(I): return
    M = np.zeros((F.n, F.n), np.float32)
    for c in rng.choice(I, size=nombre):                                        # chaque trait est trace quatre fois plus grand dans une petite image, puis reduit : bords doux
        y, x = divmod(int(c), F.n); l = rng.uniform(*longueur) / F.px; t = rng.uniform(0, 3.14) if angle is None else angle + rng.normal(0, .15); p = [(0.0, 0.0)]
        for _ in range(4): t += rng.normal(0, .05); p.append((p[-1][0] + l / 4 * np.cos(t), p[-1][1] + l / 4 * np.sin(t)))
        q = np.array(p); a = np.floor(q.min(0)).astype(int) - 2; b = np.ceil(q.max(0)).astype(int) + 3; w, h = b - a; X0, Y0 = x + a[0], y + a[1]
        if X0 < 0 or Y0 < 0 or X0 + w > F.n or Y0 + h > F.n: continue
        im = Image.new("L", (int(w) * 4, int(h) * 4), 0); ImageDraw.Draw(im).line([(float(u - a[0] + .5) * 4, float(v - a[1] + .5) * 4) for u, v in p], fill=int(rng.uniform(70, 255)), width=3)
        s = M[Y0:Y0 + h, X0:X0 + w]; np.maximum(s, np.asarray(im.resize((int(w), int(h)), Image.BOX), np.float32) / 255, out=s)
    m = M * masque * force; F.teinte(m, couleur, rug, met)


def poussiere(F, masque, force=.25, couleur=(.330, .285, .215), graine=3, maille=1.6):
    """voile de poussiere sur les surfaces tournees vers le haut et dans les creux ouverts."""
    h = np.clip(F.N[..., 1], 0, 1) ** 1.5; b = br(F, masque, maille, 4, graine); k = masque * h * np.clip(.55 + .45 * b, 0, 1.4) * force; F.teinte(k, couleur, .62)


def creux(F, masque, force=.5, couleur=(.060, .043, .026), seuil=.62, graine=5, maille=.9):
    """crasse grasse des creux : la ou l'occlusion est forte, cassee par un bruit."""
    b = br(F, masque, maille, 4, graine); k = masque * marche(F.ao + .10 * b, seuil, seuil - .42) * force; F.teinte(k, couleur, .48)


def foyer(F, masque, centre, rayon, force=.6, couleur=(.230, .095, .022), rug=.42, chute=0.0, graine=7, axe=None, maille=.35):
    """salissure autour d'un point (ou d'une droite : axe = direction) ; chute : longueur dont elle descend, en pouces. centre en H."""
    d = F.P - np.asarray(centre, np.float32)
    if axe is not None:
        u = np.asarray(axe, np.float32); u = u / np.linalg.norm(u); d = d - (d @ u)[..., None] * u
    if chute: d = np.stack([d[..., 0], np.where(d[..., 1] < 0, d[..., 1] * rayon / (rayon + chute), d[..., 1]), d[..., 2]], -1)
    q = np.linalg.norm(d, axis=-1) / rayon; m = masque & (q < 2.2)
    if not m.any(): return
    b = br(F, m, (maille, maille * (4 if chute else 1), maille), 4, graine); k = np.where(m, np.exp(-q * q * 1.6) * np.clip(.45 + .55 * b, 0, 1.3) * force, 0); F.teinte(k, couleur, rug)


def coulures(F, masque, force=.35, couleur=(.110, .088, .062), graine=9, large=.22, haut=6.0, seuil=.9):
    """trainees verticales, fines et espacees."""
    b = br(F, masque, (large, haut, large), 2, graine); v = 1 - np.abs(F.N[..., 1]); k = masque * v * marche(b, seuil, seuil + 1.4) * force; F.teinte(k, couleur, .45)


def voile(F, masque, force=.06, maille=2.5, graine=11):
    """variation lente de brillance et de blancheur : eau sechee, essuyage."""
    b = br(F, masque, maille, 4, graine); m = masque; F.orm[..., 1] = np.where(m, np.clip(F.orm[..., 1] + force * .8 * b, .05, .95), F.orm[..., 1]); F.c[m] *= (1 + force * .5 * np.clip(b[m], -1.5, 1.5))[:, None]


def peau(F, masque, force=.018, maille=.35, graine=11):
    """grain de brillance d'une peinture : petite variation de rugosite seulement, a l'echelle de la peau d'orange ; la couleur reste unie (jamais de nuage)."""
    b = br(F, masque, maille, 3, graine); F.orm[..., 1] = np.where(masque, np.clip(F.orm[..., 1] + force * np.clip(b, -1.5, 1.5), .05, .95), F.orm[..., 1])


# ------------------------------------------------------------------ train avant
def _t(P, K):
    """positions H -> repere de la jambe."""
    M = np.asarray(K.H2T, np.float32); return P @ M[:3, :3].T + M[:3, 3]


_CH = {"0": [(.15, 0), (0, .2), (0, .8), (.15, 1), (.45, 1), (.6, .8), (.6, .2), (.45, 0), (.15, 0)], "1": [(.08, .78), (.32, 1), (.32, 0)], "2": [(0, .8), (.14, 1), (.46, 1), (.6, .8), (.58, .58), (0, 0), (.62, 0)],
       "3": [(0, .88), (.16, 1), (.44, 1), (.58, .82), (.56, .62), (.3, .53), (.58, .42), (.6, .18), (.44, 0), (.14, 0), (0, .13)], "4": [(.46, 0), (.46, 1), (0, .3), (.64, .3)],
       "6": [(.54, .94), (.32, 1), (.08, .76), (0, .3), (.14, 0), (.46, 0), (.6, .2), (.56, .44), (.36, .56), (.03, .42)], "8": [(.3, .54), (.04, .68), (.06, .9), (.3, 1), (.54, .9), (.56, .68), (.3, .54), (0, .34), (.04, .1), (.3, 0), (.56, .1), (.6, .34), (.3, .54)]}


def numeros_pave(F, K, T, b):
    """Numeros de fonderie du pave de face, presque combles par la peinture : on les devine a peine [P]."""
    X, Y = T[..., 0], T[..., 1]; r = np.hypot(X, T[..., 2]); g = b & (np.abs(X) < .80) & (Y > 24.5) & (Y < 25.4) & (T[..., 2] > 1.2) & (r > K.R_CORPS + .05) & (r < K.R_CORPS + .13)
    if not g.any(): return
    x, y = X[g], Y[g]; k = np.zeros(x.shape, np.float32)
    for texte, x0, y0, l, h, f in (("21268 000 00", -.56, 25.16, 1.20, .14, .17), ("342", .27, 24.60, .33, .135, .08)):
        pas = l / len(texte); lc = min(pas * .72, h * .62)
        for i, c in enumerate(texte):
            Q = [(x0 + i * pas + u / .6 * lc, y0 + v * h) for u, v in _CH.get(c, ())]
            for (ax, ay), (bx, by) in zip(Q, Q[1:]):
                s = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); d = np.hypot(x - ax - s * (bx - ax), y - ay - s * (by - ay)); k = np.maximum(k, f * np.clip(1.4 - d / .017, 0, 1))
    F.c[g] *= (1 - k)[:, None]


def jambe(F, K):
    """atlas T : jambe, phare, compas, fourche, verin, direction. Avion bien entretenu (refonte du 25/12/2026) : forces divisees par quatre, saletes seulement dans les creux et pres d'une vraie source
    (graisse des axes, bord de la jupe), un eclat sur trois ; plus de nuage de brillance."""
    b = F.est("train_blanc", "blanc_creme", "decor_bas_reference"); T = _t(F.P, K); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]; bas = marche(Y, 16.0, 3.0); av = np.clip(F.N[..., 2], 0, 1)
    peau(F, b, .018); creux(F, b, .10, (.150, .118, .080), .40, maille=.35); numeros_pave(F, K, T, b)
    r = np.hypot(X, Z); nY = F.N[..., 1]; g1 = b & (Y > 14.40) & (Y < 14.75) & (nY < -.5) & (r < 3.2); g2 = b & (Y > 14.15) & (Y < 14.80) & (r > 1.74) & (r < 2.05); g = g1 | g2; w1, w2 = np.zeros_like(r), np.zeros_like(r)      # graisse ocre au bord de la jupe et du collier, vraie source [P]
    if g.any(): C = np.stack([2.1 * X[g] / r[g], 2.1 * Z[g] / r[g], r[g] - Y[g]], -1).astype(np.float32); w1[g] = bruit3(C, (.32, .32, .08), 4, 22); w2[g] = bruit3(C, (1.1, 1.1, .60), 2, 21)
    k = .40 * np.where(g1, marche((2.22 - r) / .11 + .85 * w1 + .5 * w2 - 1.6 * marche(X, .9, -.6), -.2, 1.6), .60 * g2 * marche(Y + .04 * w1, 14.25, 14.62) * np.clip(.55 + .42 * w1 + .45 * w2, 0, 1)); m = k > .002; F.c[m] *= np.array((.72, .36, .11), np.float32) ** k[m][:, None]; F.orm[..., 1][m] += (.36 - F.orm[..., 1][m]) * k[m]
    for p, ra in ((K.t(*K.COMPAS_HAUT_T), .55), (K.t(0, 8.875, 2.47), .55), (K.t(0, 11.55, 7.16), .50), (K.t(*K.PIVOT_T), .8), (K.t(-3.8, 21.95, 2.55), .8)):      # graisse des axes : seulement au ras du joint, dans le creux
        d = F.P - np.asarray(p, np.float32); d[..., 0] = 0; m = b & (np.linalg.norm(d, axis=-1) < ra * 1.5) & (F.ao < .62)
        if m.any(): F.teinte(np.where(m, .22 * marche(F.ao, .62, .25), 0), (.120, .080, .040), .40)
    eclats(F, b, .066, (.005, .026), .10 + 1.6 * bas * (.35 + av) + .5 * av, 31)
    TS = (((.070, .046, .032), .55), ((.150, .058, .030), .35), ((.360, .355, .340), .10)); cp = b & (Y > 1.0) & (Y < 9.6) & (Z > .3); eclats(F, cp, .40, (.006, .024), (.05 + av ** 2), 39, TS); eclats(F, b & (Y < 10.2) & ~cp, .10, (.006, .018), .15 + av, 40, TS)      # gravier : petits, brun rouge, a bord net, devant [P] ia07gt
    ch = F.est("chrome"); F.teinte(ch * marche(Y, 11.8, 12.4) * marche(Y, 13.3, 12.7) * .05, (.160, .110, .060), .12)
    m = F.est("phare_facette")                                      # reflets internes des optiques : fines stries verticales brisees, claires sur fond sombre [P] 06_qu84w6
    if m.any(): q = br(F, m, (.030, .30, .30), 3, 62); F.teinte(m * marche(q, .30, 1.25) * .90, (.600, .630, .670), .10); F.teinte(m * marche(br(F, m, (.05, .22, .22), 2, 63), 1.1, 1.8) * .35, (.520, .440, .330), .10)
    for f in ("rouge_brique", "rouge_vif"): rayures(F, F.est(f), 3, (.08, .18), (.55, .45, .40), .45, 0, 34, 0, .5)
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie"): creux(F, F.est(f), .15, (.085, .040, .018), .55, 35, .35)
    m = F.est("mastic_noir"); q = br(F, m, .12, 3, 36); F.orm[..., 1] = np.where(m, np.clip(.50 + .08 * q, .32, .70), F.orm[..., 1]); F.c[m] *= np.clip(1 + .14 * q[m], .6, 1.5)[:, None]
    eclats(F, F.est("or_verin", "oeil_ocre"), .30, (.008, .020), None, 41, (((.150, .095, .045), .7), ((.640, .520, .320), .3)))
    for f in ("or_verin", "bronze", "oeil_ocre", "verin_sombre"): peau(F, F.est(f), .020); creux(F, F.est(f), .10, (.070, .045, .024), .45, 38, .4)
    poussiere(F, F.est("flexible_noir", "caoutchouc_noir", "tresse_metal"), .08)


def soute(F, K):
    """atlas S : puits, trappes, attaches, ventre. Meme regle : creux et bas de l'arriere du puits seulement ; ni coulures, ni nuages ; la peau peinte reste intacte."""
    m = F.est("train_blanc", "soute_blanc", "soute_gris", "soute_kaki", "nez_laque"); peau(F, m, .018); creux(F, m, .15, (.110, .084, .054), .42, 41, 1.6)
    k = F.est("soute_kaki", "soute_gris") * marche(F.P[..., 2], -70, -90) * marche(F.P[..., 1], -12, -23) * np.clip(.35 + .30 * br(F, m, (.8, .8, .8), 4, 44), 0, 1); F.teinte(k * .10, (.150, .120, .085), .55)      # le bas de l'arriere recoit ce que la roue projette
    eclats(F, m, .05, (.008, .026), None, 45); p = F.est("train_blanc", "soute_blanc", "nez_laque") & (F.P[..., 1] < K.y_ventre(-60) + 1.0); eclats(F, p, .10, (.006, .020), None, 46)
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie"): creux(F, F.est(f), .14, (.085, .040, .018), .55, 47, .35)
    poussiere(F, F.est("gaine_rouge", "caoutchouc_noir"), .07)


def roue(F, K):
    """atlas R : pneu et jante. L'axe de la roue passe par K.AXE, parallele a X. Caoutchouc : .72 de rugosite, bande de roulement .80, plus claire ; jante propre, poussiere de roulage au fond du creux."""
    T = _t(F.P, K) - np.asarray(K.AXE, np.float32); X = T[..., 0]; r = np.hypot(T[..., 1], T[..., 2]); th = np.arctan2(T[..., 2], T[..., 1])
    Q2 = np.stack([X, r * np.cos(th), r * np.sin(th)], -1).astype(np.float32); u, s = F.est("pneu_use"), F.est("pneu")
    j = F.est("jante_argent", "jante_levre", "jante_lettres"); c = F.est("jante_creux"); g = u | s

    def q(m, V, maille, octaves, graine):
        out = np.zeros(m.shape, np.float32)
        if m.any(): out[m] = bruit3(V[m], maille, octaves, graine)
        return out
    filets = q(u, np.stack([X, r * 0, r * 0], -1), (.09, 1, 1), 3, 51); fin = q(g, Q2, .05, 3, 53)
    arc = q(g, np.stack([3.5 * np.cos(2 * th), 3.5 * np.sin(2 * th), 2.3 * np.arctan2(r - 4.7, X)], -1).astype(np.float32), (2.4, 2.4, .12), 3, 61)      # traces fines dans le sens du roulement ; periode d'un demi-tour, comme la cuisson du pneu : aucune couture
    R0 = K.PNEU["r"]; F.teinte(u * np.clip(.22 + .13 * filets + .10 * arc + .10 * fin, 0, .6), (.0480, .0468, .0440), .84)                                   # stries de roulement : gomme usee, plus claire
    F.teinte(u * marche(np.abs(X), 1.35, 2.2) * np.clip(.30 + .16 * arc + .10 * fin, 0, .6), (.0640, .0610, .0560), .82)                                  # epaule griffee par les virages [V] 1096
    rain = s & (r > 6.5) & (np.abs(X) < 1.2); fl = s & ~rain      # rain : fond et parois des deux rainures ; fl : flancs
    F.teinte(fl * np.clip(.10 + .08 * arc + .06 * fin, 0, .3), (.034, .0335, .032), .74); F.teinte(fl * marche(r, 5.7, 6.6) * np.clip(.16 + .10 * arc, 0, .4), (.048, .046, .043), .76)
    F.teinte(rain * marche(r, R0 - .005, R0 - .050) * .90, (.0080, .0080, .0080), .90)      # rainures presque noires [P]
    m = s & (np.abs(r - 3.56) < .25); a = np.degrees(th[m]) + 15; n = np.floor(a / 30).astype(int) % 12 + 12 * (X[m] > 0); H = np.random.default_rng(5005).random((7, 24))[:, n]; y, z = 3.56 * np.radians(a % 30 - 18 + 6 * H[0]), r[m] - 3.51 - .10 * H[1]; d = np.hypot(y * (1 + .5 * H[2]), z); R = .045 + .045 * H[3]      # douze marques vert pale des events par flanc : points, anneaux ouverts, toutes differentes [V]
    k = np.zeros(s.shape, np.float32); k[m] = np.where(H[4] < .5, marche(d, R + .015, R - .025), marche(np.abs(d - R), .042, .015) * np.clip(.65 + .8 * np.cos(np.arctan2(z, y) - 6.28 * H[5]), 0, 1)) * (.15 + .65 * H[6]); F.teinte(k * np.clip(.80 + .20 * fin, .3, 1), (.105, .118, .107), .74)
    peau(F, j | c, .020, .30, 55); creux(F, j, .06, (.110, .100, .086), .50, 56, .35); creux(F, c, .30, (.060, .057, .050), .62, 56, .35); eclats(F, j, .16, (.006, .018), None, 57, (((.100, .095, .085), .6), ((.030, .026, .022), .4)))
    F.teinte(c * marche(r, 2.10, 2.17) * marche(np.abs(X), 1.75, 1.10) * .55, (.055, .053, .048), .58)                                                      # pied de la paroi, au ras des gorges : la poussiere y reste
    for f in ("visserie", "cadmium_jaune", "acier_nu"): creux(F, F.est(f), .15, (.085, .045, .020), .55, 59, .3)
    F.teinte(F.est("mastic_noir") * 1.0, (.0130, .0130, .0132))      # bague du moyeu : garde son noir
