# -*- coding: utf-8 -*-
import sys
from PIL import Image
D = r"C:\Users\Rays\AppData\Local\Temp\claude\8a4345dc8b7c3e2e\ad593b84-57c0-4319-bc90-a8f67d28efc5\images"
S = "pause_2412/retour_2512/"
a = Image.open(D + r"\1.webp").convert("RGB"); b = Image.open(D + r"\2.webp").convert("RGB"); print(a.size, b.size)
a.save(S + "user_1.png"); b.save(S + "user_2.png")
def c(im, r, f, n): im.crop(r).resize(((r[2] - r[0]) * f, (r[3] - r[1]) * f), Image.LANCZOS).save(S + n)
c(a, (490, 330, 890, 620), 4, "u1_porte_pilote.png"); c(a, (840, 230, 1140, 660), 4, "u1_porte_cabine.png"); c(a, (300, 540, 700, 700), 4, "u1_dessous_avant.png"); c(a, (960, 540, 1420, 740), 4, "u1_dessous_arriere.png"); c(b, (0, 150, 400, 786), 3, "u2_gauche.png")
