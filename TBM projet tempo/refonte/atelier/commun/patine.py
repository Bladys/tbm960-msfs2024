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

    def partage(self, c, orm):
        """autre feuille aux memes positions, avec ses propres couleurs."""
        q = object.__new__(Feuille); q.__dict__.update(self.__dict__); q.c, q.orm = c, orm; return q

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
    M = Image.new("L", (F.n, F.n), 0); d = ImageDraw.Draw(M)
    for c in rng.choice(I, size=nombre):
        y, x = divmod(int(c), F.n); l = rng.uniform(*longueur) / F.px; t = rng.uniform(0, 3.14) if angle is None else angle + rng.normal(0, .15); p = [(x, y)]
        for _ in range(4): t += rng.normal(0, .05); p.append((p[-1][0] + l / 4 * np.cos(t), p[-1][1] + l / 4 * np.sin(t)))
        d.line(p, fill=int(rng.uniform(70, 255)), width=1)
    m = np.asarray(M, np.float32) / 255 * masque * force; F.teinte(m, couleur, rug, met)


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


def jambe(F, K):
    """atlas T : jambe, phare, compas, fourche, verin, direction."""
    b = F.est("train_blanc"); T = _t(F.P, K); X, Y, Z = T[..., 0], T[..., 1], T[..., 2]; bas = marche(Y, 16.0, 3.0); av = np.clip(F.N[..., 2], 0, 1)
    voile(F, b, .035); creux(F, b, .55, (.105, .070, .038), .60)
    r = np.hypot(X, Z); g = b & (np.abs(Y - 14.15) < .9); k = g * marche(np.abs(Y - 14.15), .85, .05) * marche(r, 1.2, 1.7) * np.clip(.25 + .75 * br(F, g, (.5, .16, .5), 4, 22), 0, 1.25); F.teinte(k * .70, (.300, .130, .030), .38)      # graisse brun orange au bord de la jupe et du collier
    for p, ra in ((K.t(0, 13.25, 2.15), .55), (K.t(0, 8.875, 2.47), .55), (K.t(0, 11.55, 7.16), .50)):      # axes des compas
        foyer(F, b, p, ra * 1.7, .42, (.090, .062, .036), .36, .5, 23, axe=(1, 0, 0))
    for p in (K.t(0, 27.30, 1.75), K.t(2.0, 14.32, -4.93), K.t(-3.8, 21.95, 2.55)):
        foyer(F, b, p, 1.5, .40, (.105, .070, .038), .40, .7, 24, axe=(1, 0, 0))
    poussiere(F, b, .20); poussiere(F, b & (Y < 9.5), .16, (.300, .240, .165), 26, .8)
    g = b & (Y < 8.5); k = g * marche(Y, 8.5, 1.5) * np.clip(-.15 + .5 * br(F, g, .7, 4, 27), 0, 1) * marche(X, 5.2, 2.6); F.teinte(k * .30, (.150, .118, .082), .52)      # projections de la roue sur la fourche
    eclats(F, b, .20, (.005, .034), .10 + 1.6 * bas * (.35 + av) + .5 * av, 31); eclats(F, b & (Y < 10), .16, (.004, .010), .2 + av, 32, (((.028, .024, .020), 1.0),))
    ch = F.est("chrome"); F.orm[..., 1] = np.where(ch, np.clip(F.orm[..., 1] + .035 * np.clip(br(F, ch, (.10, 3.0, .10), 3, 33), 0, 3), .04, .4), F.orm[..., 1]); F.teinte(ch * marche(Y, 11.2, 12.4) * (Y < 13) * .25, (.160, .110, .060), .22)
    for f in ("rouge_brique", "rouge_vif"): rayures(F, F.est(f), 26, (.05, .28), (.55, .45, .40), .45, 0, 34, None, .75)
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie"): creux(F, F.est(f), .60, (.085, .040, .018), .70, 35, .35)
    m = F.est("mastic_noir"); F.orm[..., 1] = np.where(m, np.clip(.34 + .10 * br(F, m, .22, 3, 36), .18, .62), F.orm[..., 1])
    for f in ("or_verin", "bronze"): voile(F, F.est(f), .10, .8, 37); creux(F, F.est(f), .45, (.070, .040, .014), .62, 38)
    poussiere(F, F.est("flexible_noir", "caoutchouc_noir", "tresse_metal"), .35)


def soute(F, K):
    """atlas S : puits, trappes, attaches, ventre."""
    m = F.est("train_blanc", "soute_blanc", "soute_gris", "soute_kaki"); voile(F, m, .05); creux(F, m, .60, (.075, .055, .034), .58, 41, 1.6); poussiere(F, m, .30, (.260, .215, .155), 42, 2.4); coulures(F, m, .40, (.100, .066, .034), 43, .30, 7.0, .9)
    k = m * marche(F.P[..., 2], -52, -84) * np.clip(-.1 + .5 * br(F, m, (2.2, 1.0, 5.0), 4, 44), 0, 1); F.teinte(k * .30, (.120, .092, .062), .50)      # l'arriere du puits recoit ce que la roue projette
    eclats(F, m, .18, (.010, .040), None, 45); p = F.est("train_blanc", "soute_blanc") & (F.P[..., 1] < K.y_ventre(-60) + 1.0); eclats(F, p, .35, (.008, .026), None, 46)
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie"): creux(F, F.est(f), .55, (.085, .040, .018), .70, 47, .35)
    v = F.est("ventre_noir"); voile(F, v, .05, 3.0, 48); poussiere(F, F.est("silicone_orange", "caoutchouc_noir"), .30)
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
    filets = q(u, np.stack([X, r * 0, r * 0], -1), (.09, 1, 1), 3, 51); long_ = q(g, Q2, 2.6, 4, 52); fin = q(g, Q2, .22, 3, 53)
    F.teinte(u * np.clip(.40 + .14 * filets + .07 * long_ + .06 * fin, 0, .7), (.034, .031, .028), .80); F.teinte(u * marche(np.abs(X), 1.35, 2.2) * np.clip(.22 + .10 * long_, 0, .5), (.062, .056, .048), .84)
    F.teinte((u | s) * marche(F.ao + .05 * fin, .58, .26) * np.clip(.30 + .22 * long_, 0, .8), (.105, .088, .066), .90)      # sable au fond des rainures et des lettres
    F.teinte(s * np.clip(.08 + .06 * long_ + .03 * fin, 0, .3), (.050, .045, .039), .70); F.teinte(s * marche(r, 5.7, 6.6) * np.clip(.20 + .10 * long_, 0, .5), (.060, .054, .046), .80); F.teinte(s * marche(r, 3.9, 3.35) * .35, (.014, .013, .012), .45)
    rayures(F, u, 160, (.12, .8), (.020, .019, .018), .9, 0, 54, None, .6)
    voile(F, j, .035, 1.2, 55); creux(F, j, .60, (.055, .043, .030), .66, 56, .5); eclats(F, j, .50, (.007, .022), None, 57, (((.100, .095, .085), .6), ((.030, .026, .022), .4))); F.teinte(j * np.clip(-.15 + .22 * q(j, Q2, (.8, .8, .8), 4, 58), 0, .35), (.130, .108, .080), .48)
    for f in ("visserie", "cadmium_jaune", "acier_nu"): creux(F, F.est(f), .55, (.085, .045, .020), .70, 59, .3)
