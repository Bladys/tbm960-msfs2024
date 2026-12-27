# -*- coding: utf-8 -*-
"""Images provisoires 2048 x 512 (essais seulement) : meme mise en page que l'apercu du fuselage (capitales sur 78 % de la hauteur, 91,5 % de la largeur au plus)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
d = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/immat/"; os.makedirs(d, exist_ok=True); t = ImageFont.truetype("C:/Windows/Fonts/ARIALNB.TTF", 900)
for s in ("F-HAHF", "N530VX", "D-EABC", "D-EABC12", "PH-ABCDE"):
    P = Image.new("L", (4096, 1024), 0); b = ImageDraw.Draw(P).textbbox((0, 0), s, font=t); L = Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0); ImageDraw.Draw(L).text((4 - b[0], 4 - b[1]), s, font=t, fill=255); h = 800; w0 = round(L.width * h / L.height * 1.12); w = min(3750, w0); P.paste(L.resize((w, h), Image.LANCZOS), ((4096 - w) // 2, 112)); q = np.full((512, 2048, 4), 255, np.uint8); q[..., 3] = np.asarray(P.resize((2048, 512), Image.LANCZOS)); n = {"D-EABC12": "DEABC123"}.get(s, s.replace("-", "")); Image.fromarray(q).save(d + n + ".png"); print(s, len(s), "signes ; capitales %.2f mm ; texte %.1f mm de large, lettres serrees a %.0f %%" % (9 * .78125, 36 * w / 4096, 100 * w / w0))
