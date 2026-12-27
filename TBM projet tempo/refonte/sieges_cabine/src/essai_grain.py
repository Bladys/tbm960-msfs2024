# -*- coding: utf-8 -*-
"""IMAGE DE PREUVE du grain. Conditions : tuile detail_cuir4 (128 mm, creux 0,29 mm) reduite 4 fois comme le jeu le fera a 0,9 m ; echelle adaptee a la densite de chaque morceau de planche ; decor de cabine sombre a hublots clairs. Simulation : ce n'est pas le moteur du jeu."""
import sys, subprocess; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
import lumiere
from essai_densite import *
def env2(d, flou=.35):
    az = np.degrees(np.arctan2(d[..., 0], d[..., 2])); el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1))); so = 4 + 42 * flou; f = lambda v, h: 1 / (1 + np.exp((np.abs(v) - h) / (so / 3)))
    w = f((az + 200) % 62 - 31, 17) * f(el - 20, 15); return (np.array((.10, .10, .11)) + .10 * np.clip(d[..., 1:2], 0, 1) + w[..., None] * np.array((1.5, 1.8, 2.3)))
lumiere.env = env2; subprocess.run([sys.executable, "-X", "utf8", "-B", MOI + "src/cuir_detail4.py", ".24"], check=True)
c = Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB"); g = lambda v: min(255, int(255 * (v / 255) ** .6)); b = (300, 270, 720, 480); I = []
for t, f in ((noir, "noir"), (None, "beige")):
    for q, d in (("sans tuile (aujourd'hui)", None), ("avec la tuile", tuile("detail_cuir4", 128., 2))):
        im, _, _ = rend(SD, K, 1247, 871, None, x2=2, teinte=t, force=.12, detail=d); r = {k: float(round(contraste(im, z), 1)) for k, z in Z.items()}; print(f, q, r); im = im.crop(b); I.append(("nous, %s, %s : flanc %.1f %%, dessus %.1f %%" % (f, q, r["flanc"], r["dessus"]), im.point(g) if t else im))
I.insert(2, ("cible : flanc 8,5 %, dessus 5,7 a 8,2 %", c.crop((200, 295, 620, 505)).point(g))); W = Image.new("RGB", (1572, 532), "white")
from PIL import ImageDraw
D = ImageDraw.Draw(W)
for i, (n, im) in enumerate(I): x, y = (i % 3) * 526, (i // 3) * 268; W.paste(im.resize((520, 262), Image.LANCZOS), (x, y)); D.rectangle((x, y, x + 6 * len(n) + 6, y + 15), fill="black"); D.text((x + 3, y + 2), n, fill="yellow")
W.save(O + "essai_grain.png"); print(W.size)
