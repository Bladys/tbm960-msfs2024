# -*- coding: utf-8 -*-
"""quel niveau de detail le jeu montrait-il sur la capture du joueur ? train avant et train principal rendus aux niveaux 0, 1, 2 avec la camera de la capture"""
import sys
from pbr import *
from PIL import Image, ImageDraw, ImageFont
exec("".join(l for l in open("jeu_cam.py", encoding="utf-8") if l.startswith(("p = ", "def base", "    cy, cp", "a, r, h", "t = "))))
A = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/pause_2412/retour_2512/user_1.png").convert("RGB"); FT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 19)
def zone(b, H, S):
    x0, y0, x1, y1 = b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; d = a + (cx - p[7]) / p[6] * r - (cy - p[8]) / p[6] * h; q = np.linalg.norm(d); d /= q; r2 = r - (r @ d) * d; r2 /= np.linalg.norm(r2); L = int(H * (x1 - x0) / (y1 - y0))
    return rp(S, camera(p[:3], d, r2, (y1 - y0) / 2 / (p[6] * q)), L, H, None, soleil=(-.55, .62, .35), ombre=False)[0].convert("RGB")
for nom, mods, b in (("avant", ["TRAIN"], (303, 583, 387, 683)), ("principal", ["TRAIN_GAUCHE", "TRAIN_DROIT"], (698, 566, 836, 745))):
    H = 700; I = []; bas = {}
    for n in (0, 1, 2):
        S = charge_pbr(mods, t, niveau=n); nt = sum(len(s["V"]) for s in S); I.append((zone(b, H, S), "niveau %d : %s triangles" % (n, format(nt, ",").replace(",", " ")))); print(nom, n, nt, flush=True)
    L = I[0][0].width; B = A.crop(b); f = B.resize((L, H), Image.LANCZOS); I.append((f, "capture du joueur dans le jeu"))
    # les memes rendus reduits a la finesse de la capture, pour comparer honnetement
    I2 = [(im.resize(B.size, Image.BOX).resize((L, H), Image.LANCZOS), s + ", a la finesse de la capture") for im, s in I[:3]] + [I[3]]
    for suf, J in (("", I), ("_fin", I2)):
        o = Image.new("RGB", (4 * L + 30, H + 32), (20, 20, 20)); dd = ImageDraw.Draw(o)
        for k, (im, s) in enumerate(J): o.paste(im, (k * (L + 10), 32)); dd.text((k * (L + 10) + 6, 6), s, font=FT, fill=(255, 255, 255))
        o.save(MOI + "travail/jeuniv_%s%s.png" % (nom, suf))
