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
    """atlas T : jambe, phare, compas, fourche, verin, direction."""
    F.c[F.est("phare_puits")] *= 3.2                                              # puits des vis du phare : gris moyen sur la photo de face [P]
    b = F.est("train_blanc", "decor_bas_reference"); T = _t(F.P, K); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]; bas = marche(Y, 16.0, 3.0); av = np.clip(F.N[..., 2], 0, 1)
    voile(F, b, .035); creux(F, b, .35, (.105, .070, .038), .42, maille=.35); numeros_pave(F, K, T, b)
    r = np.hypot(X, Z); nY = F.N[..., 1]; g1 = b & (Y > 14.40) & (Y < 14.75) & (nY < -.5) & (r < 3.2); g2 = b & (Y > 14.15) & (Y < 14.80) & (r > 1.74) & (r < 2.05); g = g1 | g2; w1, w2 = np.zeros_like(r), np.zeros_like(r)      # graisse ocre au bord de la jupe et du collier
    if g.any(): C = np.stack([2.1 * X[g] / r[g], 2.1 * Z[g] / r[g], r[g] - Y[g]], -1).astype(np.float32); w1[g] = bruit3(C, (.32, .32, .08), 4, 22); w2[g] = bruit3(C, (1.1, 1.1, .60), 2, 21)
    k = .95 * np.where(g1, marche((2.35 - r) / .11 + .85 * w1 + .5 * w2 - 1.6 * marche(X, .9, -.6), -.2, 1.6), .75 * g2 * marche(Y + .04 * w1, 14.25, 14.62) * np.clip(.55 + .42 * w1 + .45 * w2, 0, 1)); m = k > .002; F.c[m] *= np.array((.72, .36, .11), np.float32) ** k[m][:, None]; F.orm[..., 1][m] += (.36 - F.orm[..., 1][m]) * k[m]
    F.teinte(k * marche(w1, .8, 1.7) * .60, (.070, .036, .016), .36)
    for p, ra in ((K.t(*K.COMPAS_HAUT_T), .55), (K.t(0, 8.875, 2.47), .55), (K.t(0, 11.55, 7.16), .50)):      # axes des compas
        foyer(F, b, p, ra * 1.15, .20, (.090, .062, .036), .36, .3, 23, axe=(1, 0, 0))
    for p in (K.t(*K.PIVOT_T), K.t(-3.8, 21.95, 2.55)):
        foyer(F, b, p, .9, .18, (.105, .070, .038), .40, .4, 24, axe=(1, 0, 0))
    poussiere(F, b, .20); poussiere(F, b & (Y < 9.5), .16, (.300, .240, .165), 26, .8)
    g = b & (Y < 8.5); k = g * marche(Y, 8.5, 1.5) * np.clip(-.15 + .5 * br(F, g, .7, 4, 27), 0, 1) * marche(X, 5.2, 2.6); F.teinte(k * .30, (.150, .118, .082), .52)      # projections de la roue sur la fourche
    eclats(F, b, .20, (.005, .034), .10 + 1.6 * bas * (.35 + av) + .5 * av, 31); eclats(F, b & (Y < 10), .16, (.006, .014), .2 + av, 32, (((.028, .024, .020), 1.0),))
    TS = (((.045, .034, .026), .62), ((.105, .045, .024), .28), ((.300, .295, .285), .10)); cp = b & (Y > 3.4) & (Y < 10.2) & (Z > 1.6); fut = marche(np.hypot(Y - 8.875, Z - 2.47), 1.15, .85) * (np.abs(X) < 1.25); eclats(F, cp, 1.8, (.007, .036), (.05 + av ** 2) * (1 - .8 * fut), 39, TS); eclats(F, b & (Y < 10.2) & ~cp, .45, (.008, .026), .15 + av, 40, TS)      # eclats de gravier : petits, bruns, a bord net, surtout devant [P]
    ch = F.est("chrome"); F.orm[..., 1] = np.where(ch, np.clip(F.orm[..., 1] + .035 * np.clip(br(F, ch, (.10, 3.0, .10), 3, 33), 0, 3), .04, .4), F.orm[..., 1]); F.teinte(ch * marche(Y, 11.8, 12.4) * marche(Y, 13.3, 12.7) * .10, (.160, .110, .060), .20)      # trace de joint, fondue des deux cotes : jambe detendue, une coupure nette donnait un tube en deux tons
    for f in ("rouge_brique", "rouge_vif"): rayures(F, F.est(f), 6, (.10, .24), (.55, .45, .40), .45, 0, 34, 0, .75)
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie"): creux(F, F.est(f), .60, (.085, .040, .018), .70, 35, .35)
    m = F.est("mastic_noir"); q = br(F, m, .12, 3, 36); F.orm[..., 1] = np.where(m, np.clip(.47 + .11 * q, .27, .72), F.orm[..., 1]); F.c[m] *= np.clip(1 + .28 * q[m], .5, 1.7)[:, None]
    eclats(F, F.est("or_verin", "oeil_ocre"), 1.0, (.008, .022), None, 41, (((.150, .095, .045), .7), ((.640, .520, .320), .3)))
    for f in ("or_verin", "bronze", "oeil_ocre"): voile(F, F.est(f), .04, .35, 37); creux(F, F.est(f), .35, (.070, .045, .024), .45, 38, .4)
    v = F.est("verin_sombre"); voile(F, v, .10, .8, 37); creux(F, v, .15, (.060, .045, .030), .62, 38)
    poussiere(F, F.est("flexible_noir", "caoutchouc_noir", "tresse_metal"), .35)


def soute(F, K):
    """atlas S : puits, trappes, attaches, ventre."""
    v = F.est("ventre_noir"); F.orm[..., 1][v] *= .42                             # vernis : le train se reflete net dans le ventre [P]
    m = F.est("train_blanc", "soute_blanc", "soute_gris", "soute_kaki", "nez_laque"); voile(F, m, .05); creux(F, m, .60, (.075, .055, .034), .58, 41, 1.6); poussiere(F, m, .30, (.260, .215, .155), 42, 2.4); coulures(F, m, .30, (.110, .074, .040), 43, .17, 4.5, 1.5); coulures(F, m, .10, (.150, .115, .075), 40, .75, 9.0, .8)
    k = m * marche(F.P[..., 2], -52, -84) * np.clip(-.1 + .5 * br(F, m, (2.2, 1.0, 5.0), 4, 44), 0, 1); F.teinte(k * .30, (.120, .092, .062), .50)      # l'arriere du puits recoit ce que la roue projette
    eclats(F, m, .18, (.010, .040), None, 45); p = F.est("train_blanc", "soute_blanc", "nez_laque") & (F.P[..., 1] < K.y_ventre(-60) + 1.0); eclats(F, p, .35, (.008, .026), None, 46)
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie"): creux(F, F.est(f), .55, (.085, .040, .018), .70, 47, .35)
    v = F.est("ventre_noir"); voile(F, v, .05, 3.0, 48); poussiere(F, F.est("silicone_orange", "gaine_rouge", "caoutchouc_noir"), .30)
    t = v * np.clip(-.35 + .5 * br(F, v, (.9, .9, 7.0), 4, 49), 0, 1); F.teinte(t * .35, (.055, .050, .042), .34)


def roue(F, K):
    """atlas R : pneu et jante. L'axe de la roue passe par K.AXE, parallele a X."""
    T = _t(F.P, K) - np.asarray(K.AXE, np.float32); X = T[..., 0]; r = np.hypot(T[..., 1], T[..., 2]); th = np.arctan2(T[..., 2], T[..., 1])
    Q2 = np.stack([X, r * np.cos(th), r * np.sin(th)], -1).astype(np.float32); u, s = F.est("pneu_use"), F.est("pneu")
    j = F.est("jante_argent"); g = u | s

    def q(m, V, maille, octaves, graine):
        out = np.zeros(m.shape, np.float32)
        if m.any(): out[m] = bruit3(V[m], maille, octaves, graine)
        return out
    filets = q(u, np.stack([X, r * 0, r * 0], -1), (.09, 1, 1), 3, 51); fin = q(g, Q2, .22, 3, 53)
    arc = q(g, np.stack([3.5 * np.cos(2 * th), 3.5 * np.sin(2 * th), 2.3 * np.arctan2(r - 4.7, X)], -1).astype(np.float32), (2.4, 2.4, .12), 3, 61)      # traces fines dans le sens du roulement ; periode d'un demi-tour, comme la cuisson du pneu : aucune couture
    F.teinte(u * np.clip(.35 + .12 * filets + .10 * arc + .05 * fin, 0, .65), (.0245, .0242, .0240), .80); F.teinte(u * marche(np.abs(X), 1.35, 2.2) * np.clip(.12 + .08 * arc, 0, .4), (.046, .044, .041), .82)
    rain = s & (r > 6.5) & (np.abs(X) < 1.2); fl = s & ~rain      # rain : fond et parois des deux rainures ; fl : flancs
    F.teinte(fl * np.clip(.06 + .06 * arc + .03 * fin, 0, .3), (.036, .035, .033), .52); F.teinte(fl * marche(r, 5.7, 6.6) * np.clip(.10 + .08 * arc, 0, .4), (.045, .042, .039), .54); F.teinte(fl * marche(r, 3.9, 3.35) * .35, (.0110, .0108, .0105), .45)
    F.teinte(rain * marche(r, K.PNEU["r"] - .005, K.PNEU["r"] - .050) * .95, (.0060, .0060, .0063), .94)      # rainures presque noires [P]
    m = s & (np.abs(r - 3.56) < .25); a = np.degrees(th[m]) + 15; n = np.floor(a / 30).astype(int) % 12 + 12 * (X[m] > 0); H = np.random.default_rng(5005).random((7, 24))[:, n]; y, z = 3.56 * np.radians(a % 30 - 18 + 6 * H[0]), r[m] - 3.51 - .10 * H[1]; d = np.hypot(y * (1 + .5 * H[2]), z); R = .045 + .045 * H[3]      # douze marques vert pale des events par flanc : points, anneaux ouverts, toutes differentes [V]
    k = np.zeros(s.shape, np.float32); k[m] = np.where(H[4] < .5, marche(d, R + .015, R - .025), marche(np.abs(d - R), .042, .015) * np.clip(.65 + .8 * np.cos(np.arctan2(z, y) - 6.28 * H[5]), 0, 1)) * (.15 + .65 * H[6]); F.teinte(k * np.clip(.80 + .20 * fin, .3, 1), (.105, .118, .107), .70)
    voile(F, j, .035, 1.2, 55); creux(F, j, .12, (.110, .100, .086), .56, 56, .35); eclats(F, j, .50, (.007, .022), None, 57, (((.100, .095, .085), .6), ((.030, .026, .022), .4))); F.teinte(j * np.clip(-.12 + .12 * q(j, Q2, (.4, .4, .4), 4, 58), 0, .14), (.180, .160, .134), .45)
    for f in ("visserie", "cadmium_jaune", "acier_nu"): creux(F, F.est(f), .55, (.085, .045, .020), .70, 59, .3)
    F.teinte(F.est("mastic_noir") * 1.0, (.0130, .0130, .0132))      # bague du moyeu : garde son noir
