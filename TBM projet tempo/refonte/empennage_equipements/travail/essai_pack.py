"""python essai_pack.py ilots.npz marge_px cote : mesure le rangement hors de Blender"""
import sys, time, math, numpy as np; exec(open(__file__.replace("essai_pack", "pack"), encoding="utf-8").read())
Z = np.load(sys.argv[1]); T, K = Z["T"].astype(float), Z["K"]; o = np.argsort(K, kind="stable"); T, K = T[o], K[o]; b = np.searchsorted(K, np.arange(K.max() + 2)); I = [T[b[i]:b[i + 1]] for i in range(K.max() + 1)]; print(len(I), "ilots")
s, P = range_image(I, float(sys.argv[2]) / float(sys.argv[3]), G=int(sys.argv[4]) if len(sys.argv) > 4 else 2048)
from PIL import Image, ImageDraw
R = [np.array(r, float) for r in ([[1, 0], [0, 1]], [[0, -1], [1, 0]], [[-1, 0], [0, -1]], [[0, 1], [-1, 0]])]; C = np.zeros((4096, 4096), np.uint8)
for i, t in enumerate(I):
    r, x, y = P[i]; v = t @ R[r].T; v = ((v - v.reshape(-1, 2).min(0)) * s + [x, y]) * 4096; a, b = np.floor(v.reshape(-1, 2).min(0)).astype(int), np.ceil(v.reshape(-1, 2).max(0)).astype(int) + 1; im = Image.new("L", tuple((b - a).tolist())); d = ImageDraw.Draw(im); [d.polygon([tuple(z) for z in (q - a).tolist()], fill=1) for q in v]; m = np.array(im); C[a[1]:a[1] + m.shape[0], a[0]:a[0] + m.shape[1]] += m[:4096 - a[1], :4096 - a[0]]
print("pixels a deux ilots", int((C > 1).sum()), "plein %.1f %%" % (100 * (C > 0).mean())); Image.fromarray((C > 0).astype(np.uint8) * 255).resize((1024, 1024)).save(__file__.replace("travail/essai_pack.py", "images/pack.png").replace("travail\\essai_pack.py", "images/pack.png"))
