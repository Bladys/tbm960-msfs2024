# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/barre_capot/outils")
import numpy as np, projette as p
from PIL import Image, ImageDraw
T = p.T + "/refonte/barre_capot/"; a, n, cadre, zoom, sortie, gamma = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], float(sys.argv[4]), sys.argv[5], float(sys.argv[6]) if len(sys.argv) > 6 else .6
L = np.load(T + "travail/porte_%s.npz" % a); im = Image.open(p.VD + "/v%s.png" % n).convert("RGB").crop(cadre); im = im.resize((int(im.size[0] * zoom), int(im.size[1] * zoom)), Image.LANCZOS); im = Image.fromarray((255 * (np.asarray(im) / 255.0) ** gamma).astype("uint8")); d = ImageDraw.Draw(im); C = {"bord": (255, 255, 0), "nerv": (0, 255, 255), "cret": (255, 0, 255)}
for k in L.files:
    q, z = p.projette(n, L[k]); q = (q - cadre[:2]) * zoom; ok = z > 1; d.line([tuple(x) for x, o in zip(q, ok) if o], fill=C[k[:4]], width=1)
im.save(sortie, quality=92); print(sortie, im.size)
