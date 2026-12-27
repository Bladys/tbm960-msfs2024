# -*- coding: utf-8 -*-
"""Planche 4096 x 1024 du relief des toles peintes : joints, cordons de mastic, vis et rivets noyes sous la peinture. 16 pixels par mm, un tour = 256 mm.
    python tole.py     -> commun/tole/TBM960_TOLE_{ALBD,COMP,NORM}.png et tole.json
Deux matieres lisent la meme image, toutes deux en decalcomanie :
  TBM960_TOLE (lettre H)          relief et ombre seulement : la couleur, la rugosite et le metal restent ceux de la peinture dessous, donc de la livree, quelle qu'elle soit
  TBM960_TOLE_NOIRE (lettre N)    avec sa couleur : joint de caoutchouc ou de mastic noir
Cotes : joints de 1,3 mm et rivets de 4 mm au pas de 15,7 a 29 mm (T/fuselage/faits_structure.txt), vis de 4 a 5 mm au pas de 38 mm autour du pare-brise (N330KT). Sur le vrai 960 la tole est mastiquee et peinte : tout doit rester a peine marque."""
import json, os, sys
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import bandes as BA
from bandes import Bande, s_, srgb, u8, MARGE
D = os.path.join(ICI, "tole"); os.makedirs(D, exist_ok=True); N, HAUT = 4096, 1024


def neuve(haut, graine): b = Bande(haut, 16, graine); b.c[:] = .30; b.r[:] = .30; return b


def joint_tole():
    """joint entre deux toles : gorge de 1,3 mm remplie de mastic et peinte, bords fondus dans la peinture."""
    b = neuve(6, 41); y = b.y + .05 * b.bruit(30, k=1); b.h = (-.13 * np.exp(-(np.abs(y) / .66) ** 2.4) * (1 + .06 * b.bruit(18, k=2))).astype(np.float32)      # flancs adoucis (pente .19 au lieu de .45) : sur une peinture sombre, la gorge ne s'allume plus en trait blanc
    b.o = np.clip(1 - .74 * np.exp(-(np.abs(y) / .56) ** 3), 0, 1).astype(np.float32); b.a = np.broadcast_to(1 - s_(np.abs(b.y), .9, 2.4), b.h.shape).astype(np.float32); return b


def mastic_peint():
    """cordon de mastic lisse au doigt et peint : 2,6 mm de large, 0,18 mm de haut, bords fondus."""
    b = neuve(7, 42); y = b.y + .10 * b.bruit(22, k=1); b.h = (.18 * np.exp(-(np.abs(y) / 1.25) ** 3.0) * (1 + .12 * b.bruit(14, k=2)) - .035 * np.exp(-((np.abs(y) - 1.75) / .34) ** 2)).astype(np.float32); b.o = np.clip(1 - .22 * np.exp(-((np.abs(y) - 1.7) / .35) ** 2), 0, 1).astype(np.float32)
    b.a = np.broadcast_to(1 - s_(np.abs(b.y), 2.3, 3.3), b.h.shape).astype(np.float32); return b


def joint_noir():
    """joint noir de 4 mm : caoutchouc ou mastic lisse, bord net."""
    b = neuve(8, 43); y = np.abs(b.y); b.h = (.10 * np.sqrt(np.clip(1 - (y / 2.1) ** 2, 0, 1)) - .05 * np.exp(-((y - 2.1) / .22) ** 2) + .010 * b.bruit(3, k=1)).astype(np.float32); b.c = np.array((.0125, .0125, .0132), np.float32) * (1 + .12 * b.bruit(12, k=2))[..., None].clip(.5, 1.6); b.r = np.clip(.52 + .05 * b.bruit(5, k=3), .3, .8).astype(np.float32)
    b.o = np.clip(1 - .5 * np.exp(-((y - 2.1) / .25) ** 2), 0, 1).astype(np.float32) * np.ones_like(b.h); b.a = np.broadcast_to(1 - s_(y, 1.98, 2.16), b.h.shape).astype(np.float32); return b


FIN = 5


def tetes(haut, d, pas, graine, vis):
    """tetes noyees sous la peinture : cerne en creux, tete a fleur, empreinte presque bouchee pour les vis."""
    b = neuve(haut, graine); r_ = np.random.default_rng(graine); dx, i = b.rang(pas); m = int(i.max()) + 1; q = np.hypot(dx, b.y); R = d / 2; t = r_.random((m, 3)); an = (t[:, 0] * np.pi)[i]; u, v = dx * np.cos(an) + b.y * np.sin(an), -dx * np.sin(an) + b.y * np.cos(an); f = (.75 + .5 * t[:, 1])[i]
    if vis:
        b.h = -.060 * f * np.exp(-((q - R) / .24) ** 2) - .020 * (1 - s_(q, R - .25, R)); l = max(.42, d * .085); w = R * .56; croix = np.maximum((1 - s_(np.abs(u), l * .5, l)) * (1 - s_(np.abs(v), w * .8, w)), (1 - s_(np.abs(v), l * .5, l)) * (1 - s_(np.abs(u), w * .8, w))); b.h = b.h - .090 * f * croix; b.o = np.clip(1 - .34 * np.exp(-((q - R) / .26) ** 2) - .42 * croix, 0, 1)
    else:
        b.h = -.034 * FIN * f * np.exp(-(q / (.72 * R)) ** 2); b.o = np.clip(1 - .05 * f * np.exp(-(q / R) ** 2), 0, 1)      # rivet arase, mastique et peint : une cuvette de 0,03 mm a bords fondus, sans cerne (pente trois fois plus faible qu'au premier passage). Relief ecrit FIN fois plus fort et pose avec une opacite de 1/FIN : sinon les 8 bits de l'image dessinent des ronds
    b.h, b.o = b.h.astype(np.float32), b.o.astype(np.float32); b.a = ((1 - s_(q, R + .30, R + .80)) if vis else (1 - s_(q, R - .6, R + .5)) / FIN).astype(np.float32); return b


TOUT = dict(joint_tole=(joint_tole, "H"), mastic_peint=(mastic_peint, "H"), joint_noir=(joint_noir, "N"), vis_peinte_4=(lambda: tetes(6, 4.5, 32, 44, 1), "H"), vis_peinte_8=(lambda: tetes(12, 8.5, 64, 45, 1), "H"),
            rivets_peau_16=(lambda: tetes(5, 4.0, 16, 46, 0), "H"), rivets_peau_19=(lambda: tetes(5, 4.0, 18.29, 47, 0), "H"), rivets_peau_28=(lambda: tetes(5, 4.0, 28.44, 48, 0), "H"))
PAS = dict(vis_peinte_4=32, vis_peinte_8=64, rivets_peau_16=16, rivets_peau_19=18.29, rivets_peau_28=28.44)

if __name__ == "__main__":
    A, C, M = np.zeros((HAUT, N, 4), np.uint8), np.zeros((HAUT, N, 3), np.uint8), np.zeros((HAUT, N, 3), np.uint8); A[..., :3] = 149; C[:] = (255, 77, 0); M[:] = (128, 128, 255); y = 0; J = {}; vues = []
    for nom, (f, lettre) in TOUT.items():
        b = f(); H = b.n + 2 * MARGE; assert y + H <= HAUT, ("planche pleine", nom, y + H); e = lambda z: np.concatenate([np.repeat(z[:1], MARGE, 0), z, np.repeat(z[-1:], MARGE, 0)]); A[y:y + H] = np.dstack([u8(srgb(e(b.c))), u8(e(b.a))]); C[y:y + H] = np.dstack([u8(e(b.o)), u8(e(b.r)), u8(e(b.m))]); M[y:y + H] = u8(e(b.normale()) * .5 + .5)
        J[nom] = dict(v0=1 - (y + MARGE + b.n) / HAUT, v1=1 - (y + MARGE) / HAUT, haut_mm=b.haut, tuile_mm=b.L, px_mm=b.k, decal=1, lettre=lettre, motifs=max(1, round(b.L / PAS[nom])) if nom in PAS else 32); y += H
        g = Bande(b.haut, 16, 1); g.h, g.a = b.h, b.a; g.c[:] = b.c if lettre == "N" else (.17, .035, .035); g.r[:] = b.r if lettre == "N" else .16; g.o = b.o; vues.append(BA.apercu(g).crop((0, 0, 1100, b.n))); print("%-16s %3d px, %g mm, lettre %s, pente la plus forte %.2f" % (nom, b.n, b.haut, lettre, float(np.sqrt(1 / np.maximum(b.normale()[..., 2], 1e-3) ** 2 - 1).max())), flush=True)
    print("occupe %d lignes sur %d" % (y, HAUT)); L = Image.new("RGB", (1100, sum(v.height + 8 for v in vues)), "white"); y = 0
    for v in vues: L.paste(v, (0, y)); y += v.height + 8
    L.save(os.path.join(ICI, "images", "tole.png"))
    for n, im in (("ALBD", A), ("COMP", C), ("NORM", M)): Image.fromarray(im).save(os.path.join(D, "TBM960_TOLE_%s.png" % n))
    json.dump(J, open(os.path.join(D, "tole.json"), "w"), indent=1)
