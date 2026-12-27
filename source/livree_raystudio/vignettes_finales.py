# -*- coding: utf-8 -*-
"""Reduit les trois rendus aux tailles exactes (memes regles que avion/reduire_vignettes_avion.py) et les range dans sortie/Raystudio_N530VX/thumbnail."""
import os
from PIL import Image
import avion as A
B, S, N = A.TRAVAIL + "/rendus_cpu/", A.RAC + "/sortie/Raystudio_N530VX/thumbnail/", "H:/TBM 980/TBM 960/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/liveries/Rays/Noir_Integral/thumbnail/"; os.makedirs(S, exist_ok=True)
for nom, (src, t, tr) in {"thumbnail.png": ("thumbnail_rs", (720, 344), False), "thumbnail_button.png": ("button_rs", (830, 260), True), "thumbnail_side.png": ("side_rs", (930, 340), True)}.items():
    i = Image.open(B + src + ".png").convert("RGBA"); assert i.size == (2 * t[0], 2 * t[1])
    if tr: i = i.resize(t, Image.LANCZOS)
    else: assert i.getchannel("A").getextrema() == (255, 255); i = i.convert("RGB").resize(t, Image.LANCZOS)
    i.save(S + nom, optimize=True); n = Image.open(N + nom); print(nom, i.size, i.mode, "| Noir_Integral", n.size, n.mode, "| octets", os.path.getsize(S + nom), os.path.getsize(N + nom), "| sujet", i.getchannel("A").getbbox() if tr else "-", n.getchannel("A").getbbox() if tr else "-"); assert (i.size, i.mode) == (n.size, n.mode)
