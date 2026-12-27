# trace la silhouette du radar seul (rendu alpha) sur chaque photo, agrandit des fenêtres ; silhouettes.py <prefixe> <sortie>
import sys, numpy as np
from PIL import Image, ImageChops, ImageFilter
Image.MAX_IMAGE_PIXELS = None
V = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/equipement/"; I = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/"
S = {"hegm": (I + "TBM910_F-HEGM_2018-05-28_radome_boudin_cloison_5760.jpg", (3000, 1150, 1500, 1300)), "eb554": (V + "ref/eb554_recale.png", (0, 0, 2560, 1080)), "n694": (I + "TBM900_N694PB_air_to_air_2015-07-21.jpg", (2680, 1890, 540, 330)), "a980": (I + "TBM980_AOPA_260115-3_air_dessus_avant_droite_4000.jpg", (3140, 640, 420, 210))}
pre, sortie = sys.argv[1:3]
for k in sys.argv[3:] or S:
    f, (x, y, w, h) = S[k]; al = Image.open(V + "vues/cam_%s_%s.png" % (pre, k)).getchannel("A").point(lambda v: 255 if v > 127 else 0); P = Image.open(f).convert("RGB").crop((x, y, x + w, y + h)).resize(al.size, Image.LANCZOS)
    P.paste((255, 255, 0), mask=ImageChops.difference(al, al.filter(ImageFilter.MinFilter(3)))); P.save(V + "vues/%s_%s.png" % (sortie, k)); print(k, P.size)
