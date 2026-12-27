# relève des couleurs sRVB (médiane d'une boîte, ou décile le plus vif) sur les photos de référence
# usage : couleurs.py <image> <largeur de travail> "nom x0 y0 x1 y1 mode" ...   mode = med | vif | clair
import sys
import numpy as np
from PIL import Image, ImageCms
import io
im = Image.open(sys.argv[1]); icc = im.info.get("icc_profile")
im = im.convert("RGB") if im.mode != "RGB" else im
if icc:
    try: im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"), outputMode="RGB")
    except Exception as e: print("profil non converti", e)
k = im.width / float(sys.argv[2])
for a in sys.argv[3:]:
    n, x0, y0, x1, y1, mode = a.split()
    b = np.asarray(im.crop([int(float(v) * k) for v in (x0, y0, x1, y1)]), dtype=float).reshape(-1, 3)
    if mode == "vif":
        s = b.max(1) - b.min(1); b = b[s >= np.percentile(s, 90)]
    elif mode == "clair":
        s = b.sum(1); b = b[s >= np.percentile(s, 97)]
    m = np.median(b, 0); e = np.std(b, 0).mean()
    print("%-26s #%02X%02X%02X  rvb %3d %3d %3d  écart %4.1f  (%d px, %s)" % (n, *[int(round(v)) for v in m], *m, e, len(b), mode))
