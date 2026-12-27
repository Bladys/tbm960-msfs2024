"""magenta.py <dossier> [seuil] : pixels magenta (envers) de chaque image, tri decroissant."""
import sys, os, glob, numpy as np
from PIL import Image
L = []
for f in glob.glob(sys.argv[1] + "/*.png"):
    try: P = np.asarray(Image.open(f).convert("RGB"), int)
    except Exception: continue
    L.append((int(((P[..., 0] > 195) & (P[..., 2] > 195) & (P[..., 1] < 150)).sum()), os.path.basename(f)))
s = int(sys.argv[2]) if len(sys.argv) > 2 else 30; print(len(L), "images,", sum(n > s for n, _ in L), "au-dessus de", s)
for n, f in sorted(L, reverse=True)[:40]:
    if n > s: print(n, f)
