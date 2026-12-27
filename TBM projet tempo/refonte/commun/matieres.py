# -*- coding: utf-8 -*-
"""Matieres raccordables completes (couleur, COMP, normale) pour les grandes surfaces unies : elles n'occupent aucune place sur les planches 4K, et restent nettes de tout pres.
    python matieres.py [palette=noir]      -> commun/matieres[_noir]/TBM960_{MOQUETTE,CARBONE}_{ALBD,COMP,NORM}.png et matieres.json (cote du carreau en mm)
L'ombre des meubles sur la moquette passe par la couleur des sommets (finaliser_fus.py, pieces des planches M et X)."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details as DE
from details import Carreau, s_
ICI = os.path.dirname(os.path.abspath(__file__)); NOIR = "palette=noir" in sys.argv; D = os.path.join(ICI, "matieres_noir" if NOIR else "matieres"); os.makedirs(D, exist_ok=True); srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-7) ** (1 / 2.4) - .055); u8 = lambda x: np.round(np.clip(x, 0, 1) * 255).astype(np.uint8)


def moquette():
    """velours coupe ras, fil chine : touffes de 1,6 mm en rangs a peine visibles, chacune un peu plus claire ou plus sombre."""
    c = Carreau(192.0, 2048, 33); d, b, i = c.cellules(1.6, .16, .70); n = int(i.max()) + 1; r = np.random.default_rng(8); q, t = r.random(n)[i], r.normal(0, 1, n)[i]; bosse = 1 - np.exp(-(b / .30) ** 1.4); poil = c.bruit(.40, .5, k=1); couche = c.bruit(26, .5, k=2)
    h = .34 * bosse * (.70 + .30 * q) + .055 * poil + .03 * couche; ton = (.55 + .45 * bosse) * (1 + .13 * np.clip(t, -2, 2) + .10 * poil * bosse + .05 * couche); base = np.array((.030, .029, .029) if NOIR else (.098, .088, .076), np.float32); clair = np.array((.055, .053, .052) if NOIR else (.165, .150, .130), np.float32); k = (r.random(n) < .22)[i][..., None]
    return c, h.astype(np.float32), np.where(k, clair, base) * ton[..., None], .94 + .03 * poil, np.zeros_like(h), np.clip(.45 + .55 * bosse, 0, 1)


def carbone():
    """fibre de carbone, serge 2 x 2 de 2 mm, sous un vernis satine : les meches en travers et en long ne brillent pas pareil."""
    c = Carreau(32.0, 1024, 63); p = 2.0; u, v = c.X / p, c.Y / p; k = (np.floor(u) - np.floor(v)) % 4; dessus = k < 2; fu, fv = u % 1 - .5, v % 1 - .5; fil = np.where(dessus, np.cos(2 * np.pi * 9 * fv), np.cos(2 * np.pi * 9 * fu)); bord = np.where(dessus, np.abs(fv), np.abs(fu)); creux = s_(bord, .40, .50)
    pente = np.where(dessus, 0, 0); h = (.006 * (1 - creux) + .0010 * fil + .0006 * c.bruit(.9, k=1)).astype(np.float32); ton = np.where(dessus, 1.0, .52) * (1 - .55 * creux) * (1 + .10 * fil + .05 * c.bruit(6, k=2)); return c, h, np.array((.030, .031, .033), np.float32) * ton[..., None], np.where(dessus, .24, .33) + .05 * creux, .10 * np.ones_like(h), 1 - .30 * creux


if __name__ == "__main__":
    J = {}; V = []
    for nom, f in (("MOQUETTE", moquette), ("CARBONE", carbone)):
        c, h, col, rug, met, occ = f(); N = c.normale(h); B = os.path.join(D, "TBM960_%s_" % nom); Image.fromarray(u8(srgb(col))).save(B + "ALBD.png"); Image.fromarray(np.dstack([u8(occ), u8(rug), u8(met)])).save(B + "COMP.png"); Image.fromarray(u8(N * .5 + .5)).save(B + "NORM.png"); J[nom] = dict(cote_mm=c.L, pixels=c.n)
        l = np.array([-.55, -.45, .70]); l /= np.linalg.norm(l); m = l + [0, 0, 1]; m /= np.linalg.norm(m); im = col * (1.9 * np.clip(N @ l, 0, 1) * occ + .4 * occ)[..., None] + (np.clip(N @ m, 0, 1) ** (2 / np.clip(rug, .1, 1) ** 3) * .10)[..., None]; k = int(min(60, c.L) * c.n / c.L); V.append(Image.fromarray(u8(srgb(im)))); V[-1] = V[-1].crop((0, 0, k, k)).resize((640, 640), Image.LANCZOS); V.append(Image.fromarray(u8(srgb(np.tile(im, (2, 2, 1))))).resize((640, 640), Image.LANCZOS)); print(nom, c.L, "mm, moyenne", np.round(col.mean((0, 1)), 3))
    json.dump(J, open(os.path.join(D, "matieres.json"), "w"), indent=1); L = Image.new("RGB", (4 * 650, 640), "white")
    for i, v in enumerate(V): L.paste(v, (i * 650, 0))
    L.save(os.path.join(ICI, "images", "matieres%s.png" % ("_noir" if NOIR else "")))
