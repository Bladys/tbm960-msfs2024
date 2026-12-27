# -*- coding: utf-8 -*-
"""Ruban reflechissant orange : cellules hexagonales de 4 mm bordees d'un filet clair, comme sur le ruban du fabricant ; redessine, fond transparent."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def dessine(d):
    k = 7.0; l, h = 197.6, 22.8; s = 3; W, H = int(l * k), int(h * k); i = Image.new("RGBA", (W * s, H * s), (240, 168, 14, 0)); g = ImageDraw.Draw(i); random.seed(4); r = 2.35 * k * s; dx, dy = r * math.sqrt(3), 1.5 * r
    for q in range(-1, int(H * s / dy) + 2):
        for p in range(-1, int(W * s / dx) + 2):
            cx, cy = p * dx + (q % 2) * dx / 2, q * dy; P = [(cx + r * math.cos(math.radians(60 * t + 30)), cy + r * math.sin(math.radians(60 * t + 30))) for t in range(6)]; e = random.randint(-14, 14); g.polygon(P, fill=(214 + e, 112 + e, 6, 130)); g.line(P + P[:1], fill=(252, 160, 34, 235), width=int(.55 * k * s), joint="curve")
    i = i.resize((W, H), Image.LANCZOS); a = np.asarray(i).copy(); y, x = np.mgrid[0:H, 0:W]; b = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y)) / k; a[..., 3] = (a[..., 3] * np.clip((b - .25) / .5, 0, 1)).astype(np.uint8); Image.fromarray(a).save(os.path.join(d, "cale_pr_nid_0.png"))
