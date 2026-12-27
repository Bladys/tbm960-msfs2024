import sys
from PIL import Image
R, O = sys.argv[1], sys.argv[2]
im = Image.open(R + "/photos_videos/TBM980_AOPA_260115-3_air_dessus_avant_droite_4000.jpg").convert("RGB"); print(im.size)
# retrouver la zone : le recadrage a980_radarG fait 1500x1012 ; on cherche ses bornes par correlation grossiere
import numpy as np
t = Image.open(O + "/a980_radarG.jpg").convert("L"); best = None
G = np.asarray(im.convert("L").resize((im.width // 8, im.height // 8)), float)
for w in range(500, 1600, 50):
    h = int(w * 1012 / 1500); q = np.asarray(t.resize((w // 8, h // 8)), float); q = (q - q.mean()) / q.std(); a, b = q.shape
    for y in range(0, G.shape[0] - a, 3):
        for x in range(0, G.shape[1] - b, 3):
            p = G[y:y + a, x:x + b]; s = p.std()
            if s < 5: continue
            c = float(((p - p.mean()) / s * q).mean())
            if best is None or c > best[0]: best = (c, x * 8, y * 8, w, h)
print(best); c, x, y, w, h = best
k = w / 1500
b = (int(x + 380 * k), int(y + 620 * k), int(x + 960 * k), int(y + 1000 * k)); q = im.crop(b); q = q.resize((1600, int(1600 * q.height / q.width)), Image.LANCZOS); q.save(O + "/z_radar.jpg", quality=92); print(b)
b = (int(x + 60 * k), int(y + 780 * k), int(x + 560 * k), int(y + 1012 * k)); q = im.crop(b); q = q.resize((1600, int(1600 * q.height / q.width)), Image.LANCZOS); q.save(O + "/z_b2.jpg", quality=92)
