# -*- coding: utf-8 -*-
"""avant_apres.py : deux rendus de meme vue cote a cote, avant (24/12) a gauche, apres (25/12) a droite."""
import sys
from PIL import Image, ImageDraw, ImageFont
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/travail/rendus/"; po = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 26)
for v in sys.argv[1:]:
    a, b = Image.open(R + "avant/%s_t.png" % v).convert("RGB"), Image.open(R + "%s_t.png" % v).convert("RGB"); T = Image.new("RGB", (a.width + b.width + 8, a.height)); T.paste(a, (0, 0)); T.paste(b, (a.width + 8, 0)); d = ImageDraw.Draw(T)
    for x, s in ((0, "Avant, 24/12"), (a.width + 8, "Après, 25/12")): d.rectangle((x, 0, x + 190, 40), fill="black"); d.text((x + 10, 6), s, font=po, fill="white")
    T.save(R + "aa_%s.png" % v); print("aa_%s.png" % v, T.size)
