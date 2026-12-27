from multi import *
import numpy as np
P = np.array([(x, y, z) for x in (-7, 7) for y in (-6.2, 6) for z in (-24, -8, 16.2)] + [(0, 0, 16.2), (0, 0, 0)], float)
for k in ("hegm", "eb554", "n694", "a980"):
    q = pix(k, P); print(k, q.min(0).round(0), q.max(0).round(0), "image", CA[k].get("image"))
