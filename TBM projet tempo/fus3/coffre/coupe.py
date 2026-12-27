# Coupe des maillages par un plan (axe 0 = x, 1 = y, 2 = a) et dessin des contours, un par objet.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/coffre/"


def charge(*f):
    D = {}
    for p in f:
        z = np.load(W + p)
        for k in z.files:
            if k.endswith("|v"): D[k[:-2]] = (z[k].astype(float), z[k[:-2] + "|t"])
    return D


def coupe(v, t, ax, val):
    """segments (n, 2, 2) de la coupe du maillage par le plan."""
    d = v[:, ax] - val; s = d[t]; m = (s.min(1) < 0) & (s.max(1) > 0); T = t[m]; S = s[m]; L = []; o = [i for i in range(3) if i != ax]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        c = S[:, a] * S[:, b] < 0; f = np.where(c, S[:, a] / np.where(c, S[:, a] - S[:, b], 1), np.nan); L.append((v[T[:, a]] + f[:, None] * (v[T[:, b]] - v[T[:, a]]))[:, o])
    P = np.stack(L, 1); R = []
    for p in P:
        q = p[~np.isnan(p[:, 0])]
        if len(q) == 2: R.append(q)
    return np.array(R).reshape(-1, 2, 2)


COUL = [(230, 40, 40), (40, 120, 240), (20, 160, 60), (240, 150, 20), (160, 60, 220), (0, 170, 190), (130, 90, 40), (240, 90, 170), (90, 90, 90), (0, 0, 0), (150, 190, 20), (90, 130, 255)]


def dessine(D, noms, ax, val, cadre, sortie, taille=1100, inverse=False):
    """cadre = (h0, h1, v0, v1) ; axes : x/y pour ax 2, a/y pour ax 0, x/a pour ax 1."""
    h0, h1, v0, v1 = cadre; k = taille / max(h1 - h0, v1 - v0); im = Image.new("RGB", (int((h1 - h0) * k), int((v1 - v0) * k)), "white"); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    for g in np.arange(np.ceil(h0), h1): d.line([((g - h0) * k, 0), ((g - h0) * k, im.size[1])], fill=(225, 225, 225) if g % 5 else (180, 180, 180)); d.text(((g - h0) * k + 2, im.size[1] - 17), "%g" % g, font=f, fill=(120, 120, 120))
    for g in np.arange(np.ceil(v0), v1): d.line([(0, (v1 - g) * k), (im.size[0], (v1 - g) * k)], fill=(225, 225, 225) if g % 5 else (180, 180, 180)); d.text((2, (v1 - g) * k), "%g" % g, font=f, fill=(120, 120, 120))
    i = 0
    for n in noms:
        for o in [q for q in D if q.startswith(n)]:
            S = coupe(*D[o], ax, val); c = COUL[i % len(COUL)]; i += 1
            if ax == 0: S = S[..., ::-1]                       # (y, a) -> (a, y)
            for p, q in S: d.line([((p[0] - h0) * k, (v1 - p[1]) * k), ((q[0] - h0) * k, (v1 - q[1]) * k)], fill=c, width=2)
            d.text((im.size[0] - 330, 4 + 17 * i), "%s (%d)" % (o, len(S)), font=f, fill=c)
    im.save(sortie); print(sortie, im.size)


if __name__ == "__main__":
    D = charge(*sys.argv[1].split(",")); ax, val = sys.argv[2].split("="); dessine(D, sys.argv[3].split(","), "xya".index(ax), float(val), tuple(float(q) for q in sys.argv[4].split(",")), W + sys.argv[5])
