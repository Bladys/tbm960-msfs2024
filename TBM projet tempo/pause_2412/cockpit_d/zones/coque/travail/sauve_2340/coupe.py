# -*- coding: utf-8 -*-
"""coupe.py : coupes planes des maillages (exterieur et coque) dessinees en image. axe : 0 x, 1 y, 2 a."""
import sys, json, numpy as np
from PIL import Image, ImageDraw
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/"
def charge(f=D + "ext_mesh.npz"):
    z = np.load(f); n = sorted({k.rsplit("|", 1)[0] for k in z.files}); return {k: (z[k + "|v"].astype(float), z[k + "|t"]) for k in n}
def segments(v, t, axe, val):
    d = v[:, axe] - val; T = t; s = d[T] > 0; k = s.sum(1); m = (k == 1) | (k == 2); T = T[m]; s = s[m]
    if not len(T): return np.zeros((0, 2, 3))
    seul = np.where((s.sum(1) == 1)[:, None], s, ~s).argmax(1); r = np.arange(len(T)); A, B, C = T[r, seul], T[r, (seul + 1) % 3], T[r, (seul + 2) % 3]
    f = lambda p, q: v[p] + (v[q] - v[p]) * (d[p] / (d[p] - d[q]))[:, None]; return np.stack([f(A, B), f(A, C)], 1)
def image(jeux, axe, val, cadre, ech=20, fichier="c.png", noms=False):
    """jeux : liste (dict, couleur ou fonction nom -> couleur). cadre : (u0, u1, v0, v1) dans les deux autres axes."""
    iu, iv = [(2, 1), (0, 2), (0, 1)][axe]; u0, u1, v0, v1 = cadre; W, H = int((u1 - u0) * ech), int((v1 - v0) * ech); im = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(im)
    for g in range(int(np.ceil(u0)), int(u1) + 1): dr.line([((g - u0) * ech, 0), ((g - u0) * ech, H)], fill=(225, 225, 225) if g % 5 else (170, 170, 170))
    for g in range(int(np.ceil(v0)), int(v1) + 1): dr.line([(0, H - (g - v0) * ech), (W, H - (g - v0) * ech)], fill=(225, 225, 225) if g % 5 else (170, 170, 170))
    for g in range(int(np.ceil(u0 / 5) * 5), int(u1) + 1, 5): dr.text(((g - u0) * ech + 2, H - 12), str(g), fill="black")
    for g in range(int(np.ceil(v0 / 5) * 5), int(v1) + 1, 5): dr.text((2, H - (g - v0) * ech - 12), str(g), fill="black")
    for J, coul in jeux:
        for n, (v, t) in J.items():
            c = coul(n) if callable(coul) else coul
            if c is None: continue
            S = segments(v, t, axe, val)
            if not len(S): continue
            for p, q in S: dr.line([((p[iu] - u0) * ech, H - (p[iv] - v0) * ech), ((q[iu] - u0) * ech, H - (q[iv] - v0) * ech)], fill=c, width=2)
            if noms:
                m = S.reshape(-1, 3); m = m[(m[:, iu] > u0) & (m[:, iu] < u1) & (m[:, iv] > v0) & (m[:, iv] < v1)]
                if len(m): p = m[len(m) // 2]; dr.text(((p[iu] - u0) * ech, H - (p[iv] - v0) * ech), n.replace("CABINE_", "C_"), fill=c)
    im.save(fichier); return im
def teinte(n, info=json.load(open(D + "ext_info.json"))):
    m = " ".join(info.get(n, {}).get("mat", []))
    if "INVISIBLE" in m or n.startswith("EQ_"): return None
    return (230, 120, 0) if "CABINE" in m else (0, 90, 220) if "OUVRANTS" in m else (0, 150, 170) if ("PARE_BRISE" in m or "HUBLOT" in m) else (60, 60, 60)
if __name__ == "__main__":
    E = charge()
    for a in (-104, -110, -116, -122, -130, -138, -145, -150): image([(E, teinte)], 2, a, (-28, 28, -20, 39), 26, D + "coupe_a%d.png" % -a, True)
    for y in (-8, 4, 12, 20, 26): image([(E, teinte)], 1, y, (-28, 28, -158, -94), 24, D + "coupe_y%d.png" % y, True)
