# image_serre.py <e.bin> <s.bin> <sortie.png> [cote] : dessine le rangement trouve par serre.exe
import sys, numpy as np
from PIL import Image, ImageDraw
e, s, f = sys.argv[1:4]; C = 4096; q = np.fromfile(e, np.uint8); n = int(np.frombuffer(q[:4], np.int32)[0]); o = 4; T = []
for i in range(n): nt = int(np.frombuffer(q[o:o + 4], np.int32)[0]); T.append(np.frombuffer(q[o + 4:o + 4 + nt * 24], np.float32).reshape(nt, 3, 2)); o += 4 + nt * 24
r = open(s, "rb").read(); E = np.frombuffer(r[:4], np.float32)[0]; S = np.frombuffer(r[4:], np.dtype([("q", "i4"), ("x", "f4"), ("y", "f4")])); im = Image.new("RGB", (C, C), (20, 20, 20)); d = ImageDraw.Draw(im); g = np.random.default_rng(1)
for i in range(n):
    w, h = T[i].reshape(-1, 2).max(0); u, v = T[i][..., 0], T[i][..., 1]; k = S["q"][i]; X, Y = [(u, v), (h - v, u), (w - u, h - v), (v, w - u)][k]; c = tuple(int(z) for z in g.integers(70, 255, 3)); X = X * E + S["x"][i]; Y = C - (Y * E + S["y"][i])
    for a, b in zip(X, Y): d.polygon(list(zip(a.tolist(), b.tolist())), fill=c)
im.resize((1200, 1200), Image.BOX).save(f); print("echelle", E, "couvert %.3f" % (np.asarray(im).max(2) > 40).mean())
