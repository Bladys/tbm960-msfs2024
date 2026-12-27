# -*- coding: utf-8 -*-
"""planche.py sortie.jpg colonnes largeur nom1 nom2 ... : assemble des rendus de vues/ (png)."""
import sys
from PIL import Image
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/"
s, c, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [Image.open(D + "vues/%s.png" % n).convert("RGB") for n in sys.argv[4:]]
h = max(int(im.height * l / im.width) for im in L); w = Image.new("RGB", (c * (l + 6), ((len(L) + c - 1) // c) * (h + 6)))
for i, im in enumerate(L): w.paste(im.resize((l, int(im.height * l / im.width)), Image.LANCZOS), ((i % c) * (l + 6), (i // c) * (h + 6)))
w.save(D + "vues/" + s, quality=92); print(w.size)
