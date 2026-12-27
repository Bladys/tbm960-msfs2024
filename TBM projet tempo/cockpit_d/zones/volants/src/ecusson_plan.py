# -*- coding: utf-8 -*-
"""Redresse l'ecusson de deux photos dans son plan (mm) pour relever les lettres."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from platines2 import *
from cotes import *
from crop import FIC, Z
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates
def plan(u, v, h=0.): x = np.array([-1., 0, 0]); z = BADGE_N; y = np.cross(z, x); return BADGE_C + u[..., None] * x + v[..., None] * y + h * z
L = []
for im, k in (("E", 1), ("N", -1)):
    s = 10; u, v = np.meshgrid(np.arange(-52, 52, 1 / s), np.arange(27, -27, -1 / s)); p = plan(u, v, 0.).reshape(-1, 3)
    try: q = vers(p, im, k, mir=False).reshape(u.shape + (2,))
    except Exception as e: print(im, k, e); continue
    A = np.asarray(Image.open(FIC[im]).convert("RGB")).astype(float) / 255; c = np.stack([map_coordinates(A[..., i], [q[..., 1], q[..., 0]], order=3, mode="nearest") for i in range(3)], -1); g = c.mean(-1); lo, hi = np.percentile(g, 1), np.percentile(g, 99.5); g = np.clip((g - lo) / (hi - lo), 0, 1) ** .45; I = Image.fromarray((g * 255).astype(np.uint8)).convert("RGB"); d = ImageDraw.Draw(I)
    for m in range(-50, 51, 5): d.line(((m + 52) * s, 0, (m + 52) * s, I.size[1]), fill=(0, 160, 160) if m % 10 else (255, 80, 0)); d.text(((m + 52) * s + 2, 1), str(m), fill="yellow")
    for m in range(-25, 26, 5): d.line((0, (27 - m) * s, I.size[0], (27 - m) * s), fill=(0, 160, 160) if m else (255, 80, 0)); d.text((1, (27 - m) * s + 1), str(m), fill="yellow")
    L.append(I); print(im, k, I.size)
W = Image.new("RGB", (L[0].size[0], sum(i.size[1] + 6 for i in L))); y = 0
for i in L: W.paste(i, (0, y)); y += i.size[1] + 6
W.save(Z + "ecusson.png"); print(W.size)
