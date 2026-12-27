# -*- coding: utf-8 -*-
"""Rendu direct du champ de la tete (lancer de rayons), a cote des photos : aucun defaut de grille."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from corrige import *
from crop import FIC
from PIL import Image
Z_ = V + "crops/"
def rend(S, im, k, sx, b, larg=460):
    s = larg / (b[2] - b[0]); h = int((b[3] - b[1]) * s); x, y = np.meshgrid(b[0] + (np.arange(larg) + .5) / s, b[1] + (np.arange(h) + .5) / s); o, d = rayons(im, k, sx, np.c_[x.ravel(), y.ravel()]); ce = c0 - 10 * n0; t = ((ce - o) * d).sum(-1) - 85; hit = np.zeros(len(d), bool); act = np.arange(len(d)); prec = np.full(len(d), 99.)
    for _ in range(170):
        P = o + t[act, None] * d[act]; q = uvh(P); ok = ((q > MIN) & (q < MAX)).all(-1); v, _g = S.val(P); v = np.where(ok, v, 3.0); fini = v < .02; hit[act[fini]] = True; t[act] += np.where(fini, 0, np.clip(v * .8, .15, 2.0)); act = act[~fini & (t[act] < ((ce - o) * d[act]).sum(-1) + 90)]
        if not len(act): break
    P = o + t[:, None] * d; v, g = S.val(P); n = g / np.maximum(np.linalg.norm(g, axis=1), 1e-6)[:, None]; l1, l2 = unit([.5, .9, -.7]), unit([-.8, .3, -.5]); r = d - 2 * (d * n).sum(1)[:, None] * n; c = .10 + .5 * np.clip(n @ l1, 0, 1) + .22 * np.clip(n @ l2, 0, 1) + .5 * np.clip(r @ l1, 0, 1) ** 18; c = np.where(hit, c, .02); return Image.fromarray((np.clip(c, 0, 1).reshape(h, larg) ** .8 * 255).astype(np.uint8)).convert("RGB")
def photo(im, b, larg=460):
    a = Image.open(FIC[im]).convert("RGB").crop(tuple(int(v) for v in b)); a = a.resize((larg, int((b[3] - b[1]) * larg / (b[2] - b[0]))), Image.LANCZOS); m = np.asarray(a).astype(float) / 255; lo, hi = np.percentile(m, .3), np.percentile(m, 99.5); return Image.fromarray((np.clip((m - lo) / (hi - lo), 0, 1) ** .55 * 255).astype(np.uint8))
if __name__ == "__main__":
    S = Surface(np.load(V + "travail/champ_tete.npz")["f"].astype(float)); L = [("E", 1, 1, (1840, 1270, 2360, 1830)), ("E", 1, -1, (2850, 1400, 3350, 1840)), ("N", -1, 1, None), ("E", -1, 1, (3850, 1880, 4110, 2180)), ("E", -1, -1, (4150, 1850, 4450, 2110))]; W = []
    from contours_N import EXT_, INT_; e = np.asarray(EXT_, float); L[2] = ("N", -1, 1, (e[:, 0].min() / 1 - 8, max(e[:, 1].min() - 8, 0), e[:, 0].max() + 8, e[:, 1].max() + 8)); print(L[2])
    for v in L: W.append((photo(v[0], v[3]), rend(S, *v)))
    X = Image.new("RGB", (920 * 2, 1500)); pos = [(0, 0), (920, 0), (0, 510), (920, 420), (920, 960)]
    for (a, b), (x, y) in zip(W, pos): X.paste(a, (x, y)); X.paste(b, (x + 460, y))
    X.save(Z_ + "champ.png"); print(X.size)
