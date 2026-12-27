# -*- coding: utf-8 -*-
"""Planche de bandes 4096 x 4096 : tout ce qui se repete le long d'une piece (coutures, sangles, joints, charnieres, passepoils...), bien plus fin qu'une planche cuite.
    python bandes.py [noms separes par des virgules, pour un essai]     -> commun/bandes/TBM960_BANDES_{ALBD,COMP,NORM}.png et bandes.json
Chaque bande se repete dans la largeur de l'image (U) et occupe une hauteur fixe (V). bandes.json donne pour chacune : v0, v1 (UV de Blender, 0 en bas), haut_mm (largeur reelle couverte par la hauteur), tuile_mm (longueur reelle d'un tour de U), decal.
Deux matieres lisent la meme image : TBM960_BANDES (opaque) et TBM960_COUTURES (decalcomanie, avec la transparence de ALBD). Voir commun/rubans.py pour poser une bande sur une piece.
COMP : rouge occlusion, vert rugosite, bleu metal. NORM : normale DirectX. Couleurs donnees en lineaire."""
import json, os, sys
import numpy as np
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(ICI, "bandes"); os.makedirs(D, exist_ok=True); N = 4096; MARGE = 8


def s_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Bande:
    """grille en mm : x le long (periodique), y en travers, 0 au milieu."""
    def __init__(self, haut, ppmm, graine):
        self.haut, self.k, self.g = haut, ppmm, graine; self.n = int(round(haut * ppmm)); self.L = N / ppmm; self.x = ((np.arange(N) + .5) / ppmm)[None, :].astype(np.float32); self.y = ((np.arange(self.n) + .5) / ppmm - haut / 2)[:, None].astype(np.float32); f = (self.n, N)
        self.h = np.zeros(f, np.float32); self.c = np.zeros(f + (3,), np.float32); self.r = np.full(f, .6, np.float32); self.m = np.zeros(f, np.float32); self.a = np.ones(f, np.float32); self.o = np.ones(f, np.float32)

    def pas(self, p): return self.L / max(1, round(self.L / p))      # pas arrondi : un nombre entier de motifs par tour

    def bruit(self, longueur, largeur=.5, etire=(1, 1), k=0):
        r = np.random.default_rng(self.g * 100 + k); m = self.n + 2 * int(3 * longueur * self.k) + 2; W = np.fft.rfft2(r.standard_normal((m, N)).astype(np.float32)); fy, fx = np.fft.fftfreq(m)[:, None] * self.k, np.fft.rfftfreq(N)[None, :] * self.k; q = np.hypot(fx * etire[0], fy * etire[1]) * longueur; x = np.fft.irfft2(W * np.exp(-(np.log(np.maximum(q, 1e-3)) / largeur) ** 2), (m, N))[:self.n].astype(np.float32); return x / x.std()

    def rang(self, p, ph=0.0):
        """(position dans le motif de -p/2 a p/2, numero du motif)."""
        p = self.pas(p); q = self.x / p + ph; i = np.floor(q); return (q - i - .5) * p, i.astype(int)

    def normale(self):
        gx = (np.roll(self.h, -1, 1) - np.roll(self.h, 1, 1)) * self.k / 2; gy = np.gradient(self.h, axis=0) * self.k; l = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * l, -gy * l, l], -1)


def fil(b, y0, coul, graine, pas=4.2, long_=3.1, diam=.78, incl=.10):
    """un rang de points sellier : fil poisse a deux brins, chaque point plonge dans son trou."""
    r = np.random.default_rng(graine); dx, i = b.rang(pas); m = int(i.max()) + 1; d = (r.random((m, 4)) - .5)[i[0]]; x = dx + .16 * d[None, :, 0]; y = b.y - y0 - incl * x - .10 * d[None, :, 1]; t = np.clip(np.abs(x) / (long_ / 2 * (1 + .10 * d[None, :, 2])), 0, 1.4); R = diam / 2 * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 7, .04, 1)) * (1 + .10 * np.exp(-(t / .45) ** 2)); rond = np.sqrt(np.clip(1 - (y / R) ** 2, 0, 1)); dans = (np.abs(y) < R) & (t < 1); arc = .34 * np.sqrt(np.clip(1 - t ** 3, 0, 1)); brin = np.sin(2 * np.pi * (x + .85 * y) / .62); h = arc * rond + .035 * brin * rond * dans
    trou = np.exp(-(((np.abs(dx) - b.pas(pas) / 2) / .50) ** 2 + ((b.y - y0) / .36) ** 2) ** 1.4); creux = np.exp(-((b.y - y0) / 1.25) ** 2)
    b.h = np.where(dans, np.maximum(b.h, h - .05), b.h - .16 * trou * (1 - dans) - .10 * creux * (1 - dans)); ton = (1 + .10 * d[None, :, 3]) * (.74 + .26 * rond) * (.90 + .10 * brin); b.c = np.where(dans[..., None], np.array(coul, np.float32) * ton[..., None], b.c * (1 - trou[..., None])); b.r = np.where(dans, .62, b.r); ombre = np.clip(.26 * np.exp(-(np.maximum(np.abs(y) - R, 0) / .30) ** 2) * (t < 1.12) + .80 * trou, 0, .88); b.a = np.where(dans, 1.0, np.maximum(b.a, ombre)); b.o = np.where(dans, .72 + .28 * rond, b.o * (1 - .5 * trou))


def couture(coul, rangs, haut, graine):
    b = Bande(haut, 16, graine); b.a[:] = 0; b.r[:] = .55
    for q, y in enumerate(rangs): fil(b, y, coul, graine + q)
    return b


def lisere(ruban_, point, graine):
    """bordure des sieges : ruban d'Ultrasuede de 5 mm bombe et rentre dans le cuir, un rang de points de chaque cote a 6,5 mm ; entre les deux, le cuir de la piece reste visible. Cotes : siege arriere de F-HAHF."""
    b = Bande(20, 16, graine); b.a[:] = 0; b.r[:] = .55; y = np.abs(b.y); dans = y < 2.5; duvet = b.bruit(.45, .5, k=1); nap = b.bruit(9, .5, (.6, 1.4), 2); bord = np.exp(-(np.maximum(y - 2.5, 0) / .55) ** 2)
    b.h = np.where(dans, .55 * np.sqrt(np.clip(1 - (y / 2.62) ** 2, 0, 1)) - .10 + .010 * duvet, -.34 * bord).astype(np.float32); b.c = np.where(np.broadcast_to(dans, b.h.shape)[..., None], np.array(ruban_, np.float32) * (1 + .09 * nap + .07 * duvet)[..., None] * (1 - .45 * np.clip(y / 2.5, 0, 1) ** 6)[..., None], 0).astype(np.float32); b.a = np.broadcast_to(np.where(dans, 1.0, .62 * bord), b.h.shape).astype(np.float32); b.r = np.where(dans, .86, .6).astype(np.float32) * np.ones_like(b.h); b.o = np.broadcast_to(np.where(dans, 1 - .35 * np.clip(y / 2.5, 0, 1) ** 8, 1 - .5 * bord), b.h.shape).astype(np.float32).copy()
    for q, y0 in enumerate((-6.5, 6.5)): fil(b, y0, point, graine + 1 + q)
    return b


def sangle(coul, lisere, graine):
    """sangle de ceinture : 48 mm, tissage sergé, lisieres rondes, trois rainures."""
    b = Bande(48, 6, graine); p = b.pas(1.5); u = b.x / p; v = b.y / 1.15; s = np.floor(v); w = (u + .5 * s) % 1 - .5; g = v - s - .5; meche = np.sqrt(np.clip(1 - (2 * w) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (1.9 * g) ** 2, 0, 1)); bord = s_(np.abs(b.y), 21.6, 22.6); rain = sum(np.exp(-((b.y - q) / .55) ** 2) for q in (-11.5, 0, 11.5)); ep = 1.25 * np.sqrt(np.clip(1 - (np.abs(b.y) / 24.05) ** 14, 0, 1)); lis_ = np.sqrt(np.clip(1 - (((b.x / b.pas(1.1) + .15 * b.y) % 1 - .5) * 2) ** 2, 0, 1))
    b.h = (ep + .17 * meche * (1 - bord) + .20 * lis_ * bord - .16 * rain + .02 * b.bruit(12)).astype(np.float32); t = (.60 + .40 * np.where(bord > .5, lis_, meche)) * (1 - .22 * rain) * (1 + .018 * b.bruit(30, k=1)); b.c = np.array(coul, np.float32) * t[..., None]; e = np.exp(-((np.abs(b.y) - 17.2) / .9) ** 2)[..., None] * (1 if lisere else 0); b.c = b.c * (1 - e) + e * np.array(lisere or (0, 0, 0), np.float32) * t[..., None]; b.r[:] = .78; b.o = (.55 + .45 * np.where(bord > .5, lis_, meche)).astype(np.float32) * (1 - .25 * rain); return b


def joint_perfore():
    """joint gonflable de porte : silicone gris, 42 mm developpes, trous de 0,9 mm au pas de 3 mm en quinconce, nervures aux talons."""
    b = Bande(42, 7, 7); p = b.pas(3.0); q = 1.5 * 3 ** .5; best = np.full(b.h.shape, 9.0, np.float32)
    for o in (0, .5): x = ((b.x / p + o) % 1 - .5) * p; y = ((b.y / (2 * q) + o + 100) % 1 - .5) * 2 * q; best = np.minimum(best, np.hypot(x, y))
    zone = 1 - s_(np.abs(b.y), 13.2, 14.0); best = np.where(np.abs(b.y) < 13.4, best, 9); trou = 1 - s_(best, .30, .56); talon = s_(np.abs(b.y), 15.6, 16.4); nerv = .5 + .5 * np.cos(2 * np.pi * b.y / 1.4); b.h = (-.55 * trou * zone - .05 * np.exp(-((np.abs(b.y) - 14.8) / .5) ** 2) + .32 * talon * nerv + .010 * b.bruit(5, .5, (1, 3)) + .006 * b.bruit(1.0, k=1)).astype(np.float32)
    t = 1 + .05 * b.bruit(25, k=2) + .03 * b.bruit(2, k=3); b.c = np.array((.205, .213, .212), np.float32) * (t * (1 - .80 * trou) * (1 - .18 * talon * (1 - nerv)))[..., None]; b.r = (.56 + .03 * b.bruit(3, k=4) + .2 * trou).astype(np.float32); b.o = (1 - .75 * trou - .25 * talon * (1 - nerv)).astype(np.float32); return b


def joint_lisse():
    """profile de caoutchouc noir : 24 mm, plan de joint, deux levres, fines stries d'extrusion."""
    b = Bande(24, 8, 8); b.h = (.10 * np.exp(-(b.y / .30) ** 2) - .5 * np.exp(-((np.abs(b.y) - 7.4) / .55) ** 2) + .006 * b.bruit(.9, .4, (30, 1)) + .010 * b.bruit(3, k=1)).astype(np.float32); g = np.exp(-((np.abs(b.y) - 7.4) / .7) ** 2); b.c = np.array((.020, .020, .021), np.float32) * (1 + .12 * b.bruit(18, k=2) - .3 * g)[..., None]; b.r = (.66 + .05 * b.bruit(6, k=3)).astype(np.float32); b.o = np.broadcast_to(1 - .6 * g, b.h.shape).astype(np.float32); return b


def charniere():
    """charniere a piano anodisee : ailes de 11 mm percees tous les 25,6 mm, noeuds de 12,8 mm sur l'axe."""
    b = Bande(32, 9, 9); dx, i = b.rang(12.8); axe = np.abs(b.y) < 3.2; rond = np.sqrt(np.clip(1 - (b.y / 3.2) ** 2, 0, 1)); jeu = s_(b.pas(12.8) / 2 - np.abs(dx), .12, .42); noeud = 3.0 * rond * jeu + .4; dv, _ = b.rang(25.6); vis = np.hypot(dv, np.abs(b.y) - 10.0); tete = vis < 2.35; croix = (np.minimum(np.abs(dv), np.abs(np.abs(b.y) - 10.0)) < .32) & (vis < 1.35); aile = s_(16 - np.abs(b.y), .15, .5)
    b.h = np.where(axe, noeud, 1.2 * aile * np.where((i % 2 == 0) == (b.y > 0), 1, s_(np.abs(b.y), 3.3, 3.8)) + np.where(tete, .22 * np.sqrt(np.clip(1 - (vis / 2.6) ** 2, 0, 1)) - .35 * croix, -.10 * np.exp(-((vis - 2.6) / .22) ** 2))).astype(np.float32) + .0025 * b.bruit(.45, .4, (40, 1)); c = np.where(tete[..., None], np.array((.46, .37, .20), np.float32), np.array((.30, .31, .32), np.float32)); sale = np.clip(1.4 * (1 - jeu) * axe + 1.1 * np.exp(-((np.abs(b.y) - 3.35) / .35) ** 2) + 1.15 * croix + .7 * np.exp(-((vis - 2.6) / .25) ** 2), 0, 1); b.c = c * (1 - .82 * sale)[..., None] * (1 + .04 * b.bruit(9, k=2))[..., None]
    b.m = np.clip(.92 - sale, 0, 1).astype(np.float32); b.r = np.clip(.36 + .04 * b.bruit(.6, .5, (40, 1), 3) + .35 * sale, .1, .95).astype(np.float32); b.o = (1 - .7 * sale).astype(np.float32); return b


def passepoil(coul, graine):
    """passepoil de cuir : jonc de 4 mm developpe sur 10 mm, grain serre, petits plis en travers."""
    b = Bande(10, 16, graine); pli = b.bruit(5.5, .45, (1, 1.6)); b.h = (.016 * pli + .004 * b.bruit(1.1, k=1) - .16 * s_(np.abs(b.y), 4.2, 4.9)).astype(np.float32); b.c = np.array(coul, np.float32) * (1 + .06 * b.bruit(6, k=2) + .02 * np.clip(pli, -1.5, 1.5) - .45 * s_(np.abs(b.y), 3.9, 5))[..., None]; b.r = (.46 + .03 * b.bruit(2, k=3)).astype(np.float32); b.o = np.broadcast_to(1 - .55 * s_(np.abs(b.y), 3.8, 5), b.h.shape).astype(np.float32); return b


def metal_brosse():
    b = Bande(30, 6, 14); t = b.bruit(.42, .45, (70, 1)); u = b.bruit(2.2, .6, (40, 1), 1); b.h = .0022 * t; b.c = np.array((.560, .565, .570), np.float32) * (1 + .035 * t + .03 * u)[..., None]; b.m[:] = 1; b.r = np.clip(.30 + .035 * t + .03 * u, .12, .6).astype(np.float32); return b


def antiderapant():
    """bande de marche : caoutchouc noir, rainures de 3 mm en long, grains sur les cretes."""
    b = Bande(50, 5, 15); f = (b.y / 5.0 + 100) % 1 - .5; cr = s_(.5 - np.abs(f), .10, .20); b.h = (.9 * cr + .05 * b.bruit(1.1, k=1) * cr).astype(np.float32); us = np.clip(b.bruit(16, k=2) * .4, 0, 1) * cr; b.c = (np.array((.026, .026, .027), np.float32) * (.55 + .45 * cr + .35 * us)[..., None]).astype(np.float32); b.r = (.80 - .16 * us).astype(np.float32); b.o = np.broadcast_to(.45 + .55 * cr, b.h.shape).astype(np.float32); return b


def bord_moquette(coul=(.115, .108, .100)):
    """surjet de moquette : points obliques serres, 10 mm."""
    b = Bande(10, 16, 16); dx, i = b.rang(1.05); w = (b.x + .28 * b.y) / b.pas(1.05); f = w % 1 - .5; r = np.sqrt(np.clip(1 - (2 * f) ** 2, 0, 1)); p = np.sqrt(np.clip(1 - (b.y / 5) ** 4, 0, 1)); b.h = (.42 * r * p + 1.1 * p + .02 * b.bruit(.3, k=1)).astype(np.float32); b.c = np.array(coul, np.float32) * ((.55 + .45 * r) * (1 + .08 * b.bruit(5, k=2)))[..., None]; b.r[:] = .88; b.o = (.5 + .5 * r).astype(np.float32); return b


def rangee(kind, coul, met, rug, d, pas, haut, graine):
    """rivets fraises ou tetes de vis en ligne, en decalcomanie : cerne d'ombre, pas de tole."""
    b = Bande(haut, 16, graine); r_ = np.random.default_rng(graine); dx, i = b.rang(pas); m = int(i.max()) + 1; q = np.hypot(dx, b.y); R = d / 2; dans = q < R; b.a = np.where(dans, 1.0, .75 * np.exp(-((q - R) / .22) ** 2)).astype(np.float32); b.h = np.where(dans, .06 * np.sqrt(np.clip(1 - (q / R) ** 2, 0, 1)), -.07 * np.exp(-((q - R) / .2) ** 2)).astype(np.float32); an = (r_.random(m) * np.pi)[i]; u, v = dx * np.cos(an) + b.y * np.sin(an), -dx * np.sin(an) + b.y * np.cos(an); sale = np.exp(-((q - R) / .25) ** 2)
    if kind == "vis":      # empreinte cruciforme, un peu usee
        croix = ((np.abs(u) < .42) & (np.abs(v) < R * .56)) | ((np.abs(v) < .42) & (np.abs(u) < R * .56)); b.h -= .45 * croix; sale = np.maximum(sale, croix * 1.2); b.h += np.where(dans, .10 * np.sqrt(np.clip(1 - (q / R) ** 2, 0, 1)), 0)
    b.c = np.where(dans[..., None], np.array(coul, np.float32) * (1 + .10 * (r_.random(m) - .5)[i])[..., None] * (1 - .8 * sale)[..., None], .010).astype(np.float32); b.m = np.where(dans, met * (1 - sale), 0).astype(np.float32); b.r = np.where(dans, rug + .3 * sale, .7).astype(np.float32); b.c, b.m, b.o = b.c.clip(0), b.m.clip(0), np.clip(1 - .7 * sale, .1, 1).astype(np.float32); return b


def tresse():
    """tresse inox de flexible : 20 mm developpes, meches de 7 fils."""
    b = Bande(20, 10, 18); p = b.pas(6.0); u = b.x / p + b.y / 5.0; v = b.x / p - b.y / 5.0; k = (np.floor(u) + np.floor(v)) % 2; fu, fv = u % 1, v % 1; dessus = k < 1; t = np.where(dessus, fu, fv); l = np.where(dessus, fv, fu); fils = np.abs(np.sin(np.pi * 7 * t)); bombe = np.sin(np.pi * np.clip(l, 0, 1)); b.h = (.30 * bombe + .10 * fils).astype(np.float32); s = np.clip(1 - 1.4 * bombe, 0, 1) * .7 + .3 * (1 - fils); b.c = np.array((.50, .50, .49), np.float32) * (1 - .75 * s)[..., None]; b.m = np.clip(1 - .8 * s, 0, 1).astype(np.float32); b.r = (.34 + .3 * s).astype(np.float32); b.o = (1 - .65 * s).astype(np.float32); return b


NOIR = "palette=noir" in sys.argv; sys.argv = [a for a in sys.argv if not a.startswith("palette=")]      # deux harmonies : cuir sable a ruban bleu, comme le poste actuel ; cuir noir a ruban rouge, comme F-HAHF (pour les livrees noires)
if NOIR: D = os.path.join(ICI, "bandes_noir"); os.makedirs(D, exist_ok=True)
CLAIR, SOMBRE = (.60, .56, .48), (.030, .030, .032); RUBAN, POINT = ((.42, .012, .018), (.52, .040, .045)) if NOIR else ((.040, .110, .250), (.110, .205, .370))
TOUT = dict(couture_claire=(lambda: couture(CLAIR, (0,), 8, 1), 1), lisere=(lambda: lisere(RUBAN, POINT, 2), 1), couture_lisere=(lambda: couture(POINT, (0,), 8, 24), 1), couture_sombre=(lambda: couture(SOMBRE, (0,), 8, 3), 1), rivets=(lambda: rangee("rivet", (.40, .41, .41), .85, .38, 4.0, 21.33, 8, 5), 1), vis_doree=(lambda: rangee("vis", (.52, .37, .13), .95, .34, 6.4, 64, 10, 6), 1), vis_inox=(lambda: rangee("vis", (.52, .52, .51), .95, .32, 6.4, 64, 10, 12), 1),
            sangle_sombre=(lambda: sangle((.034, .035, .037), None, 20), 0), sangle_claire=(lambda: sangle((.30, .29, .27), None, 21), 0), joint_perfore=(joint_perfore, 0), joint_lisse=(joint_lisse, 0), charniere=(charniere, 0), passepoil_sombre=(lambda: passepoil((.026, .027, .030), 10), 0), passepoil_clair=(lambda: passepoil((.46, .41, .33), 11), 0), metal_brosse=(metal_brosse, 0), antiderapant=(antiderapant, 0), bord_moquette=(bord_moquette, 0), tresse=(tresse, 0))
srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-7) ** (1 / 2.4) - .055)
u8 = lambda x: np.round(np.clip(x, 0, 1) * 255).astype(np.uint8)


def apercu(b, ech=None):
    """bande eclairee en biais, sur un fond de cuir gris si elle est transparente."""
    n = b.normale(); l = np.array([-.45, -.55, .70]); l /= np.linalg.norm(l); v = np.array([0, 0, 1.0]); m = (l + v) / np.linalg.norm(l + v); a = b.a[..., None]; c = b.c * a + .055 * (1 - a); n = n * a + np.array([0, 0, 1]) * (1 - a); n /= np.linalg.norm(n, axis=-1, keepdims=True); r = np.maximum(b.r, .12); d = np.clip(n @ l, 0, 1); s = np.clip(n @ m, 0, 1) ** (2 / r ** 3); F = .04 * (1 - b.m[..., None]) + c * b.m[..., None]; im = c * (1 - .8 * b.m[..., None]) * (1.7 * d + .35)[..., None] * b.o[..., None] + F * (2.2 * s / r)[..., None]; return Image.fromarray(u8(srgb(im)))


if __name__ == "__main__":
    noms = sys.argv[1].split(",") if len(sys.argv) > 1 else list(TOUT); A, C, M = np.zeros((N, N, 4), np.uint8), np.zeros((N, N, 3), np.uint8), np.zeros((N, N, 3), np.uint8); M[:] = (128, 128, 255); C[:] = (255, 160, 0); y = 0; J = {}; vues = []
    for nom in noms:
        f, dec = TOUT[nom]; b = f(); H = b.n + 2 * MARGE; assert y + H <= N, ("planche pleine", nom, y + H); e = lambda z: np.concatenate([np.repeat(z[:1], MARGE, 0), z, np.repeat(z[-1:], MARGE, 0)]); al = e(b.a) if dec else np.ones((H, N), np.float32); A[y:y + H] = np.dstack([u8(srgb(e(b.c))), u8(al)]); C[y:y + H] = np.dstack([u8(e(b.o)), u8(e(b.r)), u8(e(b.m))]); M[y:y + H] = u8(e(b.normale()) * .5 + .5)
        J[nom] = dict(v0=1 - (y + MARGE + b.n) / N, v1=1 - (y + MARGE) / N, haut_mm=b.haut, tuile_mm=b.L, px_mm=b.k, decal=dec); print("%-22s %3d px, %g mm de haut, tour de %.1f mm, %g px/mm%s" % (nom, b.n, b.haut, b.L, b.k, "  (transparente)" if dec else ""), flush=True); vues.append(apercu(b).crop((0, 0, 1100, b.n))); y += H
    print("occupe %d lignes sur %d" % (y, N)); L = Image.new("RGB", (1100, sum(v.height + 10 for v in vues)), "white"); y = 0
    for v in vues: L.paste(v, (0, y)); y += v.height + 10
    L.save(os.path.join(ICI, "images", "bandes.png"))
    if len(noms) == len(TOUT):
        for n, im in (("ALBD", A), ("COMP", C), ("NORM", M)): Image.fromarray(im).save(os.path.join(D, "TBM960_BANDES_%s.png" % n))
        json.dump(J, open(os.path.join(D, "bandes.json"), "w"), indent=1)
