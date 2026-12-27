# sections a = constante des maillages exportes par coupe.py : dessin et bornes
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
O = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/"
COUL = [(255,80,80),(80,220,80),(90,150,255),(255,200,60),(230,100,230),(80,230,230),(255,150,80),(170,255,120),(170,130,255),(255,130,170),(200,200,200),(130,200,170)]
def segs(D, a0, axe=2, noms=None):
    out = {}
    for n in D["noms"]:
        n = str(n)
        if noms and not any(n.startswith(p) for p in noms): continue
        V, T = D["v_" + n], D["t_" + n]; z = V[:, axe] - a0; w = z[T]; m = (w.min(1) < 0) & (w.max(1) >= 0)
        if not m.any(): continue
        T_, w = T[m], w[m]; S = []
        for t, q in zip(T_, w):
            p = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if (q[i] < 0) != (q[j] < 0): k = q[i] / (q[i] - q[j]); p.append(V[t[i]] + k * (V[t[j]] - V[t[i]]))
            if len(p) == 2: S.append(p)
        if S: out[n] = np.array(S)
    return out
def dessine(Ds, a0, cadre, f, ech=60, axe=2, noms=None, lignes=(), sauf=()):
    """Ds : liste de (npz, attenue)"""
    x0, x1, y0, y1 = cadre; W, H = int((x1 - x0) * ech), int((y1 - y0) * ech); im = Image.new("RGB", (W + 260, H), (18, 18, 22)); d = ImageDraw.Draw(im); u, v = {2: (0, 1), 1: (0, 2), 0: (2, 1)}[axe]
    P = lambda p: ((p[u] - x0) * ech, (y1 - p[v]) * ech)
    for x in range(int(np.ceil(x0)), int(x1) + 1): d.line([((x - x0) * ech, 0), ((x - x0) * ech, H)], fill=(45, 45, 52) if x % 5 else (80, 80, 92)); d.text(((x - x0) * ech + 2, H - 12), str(x), fill=(150, 150, 160))
    for y in range(int(np.ceil(y0)), int(y1) + 1): d.line([(0, (y1 - y) * ech), (W, (y1 - y) * ech)], fill=(45, 45, 52) if y % 5 else (80, 80, 92)); d.text((2, (y1 - y) * ech + 1), str(y), fill=(150, 150, 160))
    k = 0; L = 4
    for D, att in Ds:
        for n, S in segs(D, a0, axe, noms).items():
            if any(n.startswith(s) for s in sauf): continue
            a, b = S[..., u], S[..., v]
            if not ((a > x0) & (a < x1) & (b > y0) & (b < y1)).any(): continue
            c = COUL[k % len(COUL)]; k += 1; c = tuple(int(q * (.45 if att else 1)) for q in c)
            for s in S: d.line([P(s[0]), P(s[1])], fill=c, width=2 if not att else 1)
            d.text((W + 6, L), ("- " if att else "") + n, fill=c); L += 13
    for X, c in lignes: d.line([P(p) for p in X], fill=c, width=2)
    im.save(f); return im
if __name__ == "__main__":
    A = sys.argv[1:]; Q = dict(a.split("=", 1) for a in A if "=" in a); Ds = [(np.load(O + f), i > 0) for i, f in enumerate(Q["f"].split(","))]; cad = tuple(float(v) for v in Q["cadre"].split(",")); ims = [dessine(Ds, float(a), cad, O + "_s.png", float(Q.get("ech", 60)), int(Q.get("axe", 2)), Q["noms"].split(",") if "noms" in Q else None, sauf=Q["sauf"].split(",") if "sauf" in Q else ()) for a in Q["a"].split(",")]
    col = int(Q.get("col", 2)); w, h = ims[0].size; R = Image.new("RGB", (w * col + 6 * (col - 1), (h + 18) * ((len(ims) + col - 1) // col)), (0, 0, 0)); d = ImageDraw.Draw(R)
    for i, im in enumerate(ims): x, y = (i % col) * (w + 6), (i // col) * (h + 18); R.paste(im, (x, y + 16)); d.text((x + 4, y + 2), "%s = %s" % ("xya"[int(Q.get("axe", 2))], Q["a"].split(",")[i]), fill=(255, 255, 255))
    R.save(O + Q["o"]); print(R.size)
