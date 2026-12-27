# -*- coding: utf-8 -*-
"""Cuir commun d'aujourd'hui, puis cuir corrige (details_corrige/), sur le siege du poste, meme decor, meme reduction. Image de preuve : essai_cuir_commun.png"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
import lumiere
from essai_densite import *
from PIL import ImageDraw
def env2(d, flou=.35):
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2])); el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))); so = 4 + 42 * flou; f = lambda v, h: 1 / (1 + np.exp((np.abs(v) - h) / (so / 3)))
    w = f((az + 200) % 62 - 31, 17) * f(el - 20, 15); return (np.array((.10, .10, .11)) + .10 * np.clip(d[..., 1:2], 0, 1) + w[..., None] * np.array((1.5, 1.8, 2.3)))
lumiere.env = env2; I = []; g = lambda v: min(255, int(255 * (v / 255) ** .6)); b = (300, 270, 720, 480)
def pente(A, n): q = reduit(A, n) / 127.5 - 1; return np.degrees(np.arctan(np.sqrt((q[..., :2] ** 2).sum(-1).mean())))
for nom, R in (("cuir commun actuel", T + "refonte/commun/details/"), ("cuir corrige", MOI + "details_corrige/details/")):
    P0, P1 = (np.asarray(Image.open(R + "TBM960_DETAIL_CUIR_%s.png" % q).convert("RGB")) for q in ("NORM", "COMP")); print(nom, "pente a 16, 8, 4, 2 px/mm :", [round(float(pente(P0, n)), 1) for n in range(4)]); a, c = reduit(P0, 3), reduit(P1, 3)
    for t, f in ((noir, "noir"), (None, "beige")):
        im, _, _ = rend(SD, K, 1247, 871, None, x2=2, teinte=t, force=.12, detail=lambda s: dict(norm=a, comp=c, uvscale=4096 / (s["den"] * 128.), scale=1., masque=cuir)); r = {k: float(round(contraste(im, z), 1)) for k, z in Z.items()}; print("  ", f, r); I.append(("%s, %s : flanc %.1f %%, dessus %.1f %%" % (nom, f, r["flanc"], r["dessus"]), im.crop(b).point(g) if t else im.crop(b)))
c = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); L = [I[0], I[2], ("cible : flanc 8,5 %, dessus 5,7 a 8,2 %", c.crop((200, 295, 620, 505)).point(g)), I[1], I[3]]; W = Image.new("RGB", (1572, 532), "white"); D = ImageDraw.Draw(W)
for i, (n, im) in enumerate(L): x, y = (i % 3) * 526, (i // 3) * 268; W.paste(im.resize((520, 262), Image.LANCZOS), (x, y)); D.rectangle((x, y, x + 6 * len(n) + 6, y + 15), fill="black"); D.text((x + 3, y + 2), n, fill="yellow")
W.save(O + "essai_cuir_commun.png")
