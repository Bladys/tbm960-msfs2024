# -*- coding: utf-8 -*-
"""avant_apres_images.py : pour chaque image qu'on voudrait diviser par deux, l'endroit ou la piece change LE PLUS, a l'echelle de l'ecran, au reglage du joueur (le jeu divise deja par deux).
Gauche : aujourd'hui ; milieu : reduite ; droite : ecart x 8. Lumiere rasante calculee avec couleur, rugosite et relief. Ecran suppose : 2160 lignes, champ vertical 50 degres. Sort images/reduit_<nom>.png"""
import sys, os, json, re
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [ICI]; import numpy as np, lieux
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None; S = json.load(open(lieux.TRAVAIL + "/images_utiles.json", encoding="utf-8")); P = [a for a in sys.argv[1:] if a.startswith("dossier=")][0][8:] + "/"
def lin(a): a = a / 255.; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def moitie(a, f): w, h = a.size; return a.resize((w // f, h // f), Image.BOX)
def eclaire(al, co, no):
    n = no[..., :2] / 127.5 - 1; n = np.dstack([n, np.sqrt(np.clip(1 - (n ** 2).sum(2), 0, 1))]); l = np.array([.70, .45, .55]); l /= np.linalg.norm(l); v = np.array([-.35, 0, .94]); h = (l + v) / np.linalg.norm(l + v); r = np.clip(co[..., 1] / 255., .08, 1); m = co[..., 2] / 255.; a = r ** 2; nh = np.clip((n * h).sum(2), 0, 1); nl = np.clip((n * l).sum(2), 0, 1); D = a ** 2 / (np.pi * ((nh ** 2) * (a ** 2 - 1) + 1) ** 2); c = lin(al.astype(float)); f0 = .04 * (1 - m)[..., None] + c * m[..., None]
    return srgb((c * (1 - m)[..., None] * (.35 + .9 * nl[..., None]) + f0 * (.4 + (D * nl * .8)[..., None])) * (co[..., 0:1] / 255.))
for spec in [a for a in sys.argv[1:] if not a.startswith("dossier=")]:
    jeu, quoi, dist = spec.split(":"); dist = float(dist); im = {s: Image.open(P + "%s_%s.png" % (jeu, s)).convert("RGB") for s in ("ALBD", "COMP", "NORM")}; pxmm = S[jeu]["px_mm_a_4096"][1] / 4096; ecran = 2160 / (2 * np.tan(np.radians(25)) * dist); T = {}
    for s, i in im.items(): T[s] = [moitie(i, 2), moitie(i, 4) if s in quoi.split("+") else moitie(i, 2)]
    # endroit le pire
    d = np.zeros((128, 128))
    for s in quoi.split("+"):
        a, b = T[s]; z = np.abs(np.asarray(a).astype(np.int16) - np.asarray(b.resize(a.size, Image.BILINEAR))).max(2); k = z.shape[0] // 128; d += z.reshape(128, k, 128, k).mean((1, 3))
    lar = min(.45, 460 / ecran * pxmm); c = max(1, int(lar * 128)); I = np.pad(d.cumsum(0).cumsum(1), ((1, 0), (1, 0))); G = I[c:, c:] - I[:-c, c:] - I[c:, :-c] + I[:-c, :-c]; y, x = np.unravel_index(G.argmax(), G.shape); x, y = x / 128, y / 128; n = 460; V = []
    for t in (0, 1):
        q = [np.asarray(T[s][t].resize((n, n), Image.BICUBIC, box=(x * T[s][t].size[0], y * T[s][t].size[1], (x + lar) * T[s][t].size[0], (y + lar) * T[s][t].size[1]))).astype(float) for s in ("ALBD", "COMP", "NORM")]; V.append(eclaire(*q))
    e = np.abs(V[0] - V[1]); W = Image.new("RGB", (3 * n + 20, n + 26), (20, 20, 20)); [W.paste(Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)), (i * (n + 10), 26)) for i, v in enumerate((V[0], V[1], e * 8))]; ImageDraw.Draw(W).text((6, 6), "%s : %s divisee par deux, vue a %d cm, %.1f px ecran par mm | gauche aujourd'hui, milieu reduite, droite ecart x 8" % (jeu, quoi, dist / 10, ecran), fill=(255, 255, 255)); W.save(ICI + "/../images/reduit_%s_%s.png" % (jeu, quoi)); print("%-24s %-10s a %3d cm : ecart moyen %.2f / 255, 99 %% sous %.1f, a l'endroit le pire" % (jeu, quoi, dist / 10, e.mean() * 255, np.percentile(e, 99) * 255), flush=True)
