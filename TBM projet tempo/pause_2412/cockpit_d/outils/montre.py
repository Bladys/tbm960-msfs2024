# -*- coding: utf-8 -*-
"""montre.py image legende [zone] : pose une image d'avancement pour la personne (1600 px au plus, JPEG) dans cockpit_d/avancement, avec sa legende d'une phrase. N'y mettre que NOS rendus, jamais une photo trouvee sur internet."""
import sys, os, time, re
from PIL import Image
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/avancement/"; src, leg = sys.argv[1], sys.argv[2]; zone = sys.argv[3] if len(sys.argv) > 3 else "zone"
im = Image.open(src).convert("RGB"); im.thumbnail((1600, 1200), Image.LANCZOS); n = time.strftime("%d_%H%M%S_") + re.sub(r"[^A-Za-z0-9_]", "", zone)
open(D + n + ".txt", "w", encoding="utf-8").write(leg.strip() + "\n"); im.save(D + n + ".tmp", "JPEG", quality=88); os.replace(D + n + ".tmp", D + n + ".jpg"); print("montre :", n + ".jpg", im.size)
