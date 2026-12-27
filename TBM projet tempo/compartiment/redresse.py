"""Redresse une photo calibree sur la peau du capot : image (s, y), a R pixels par pouce, graduee. usage : redresse.py photo cote s0 s1 y0 y1 R sortie [grille]"""
import sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
from joint_droit import *
from PIL import Image, ImageDraw
from scipy import ndimage as ND
def peau(S, Y, c):
    """Points de la peau pour une grille s (colonnes) x y (lignes)."""
    P = np.zeros((len(Y), len(S), 3))
    for j, s in enumerate(S):
        d, L = PC._coupe(s); l = np.interp(-Y, np.maximum.accumulate(-d[:, 1]), L); P[:, j, 0] = np.interp(l, L, d[:, 0]) * c; P[:, j, 1] = np.interp(l, L, d[:, 1]); P[:, j, 2] = PC.A_S - s
    return P
def redresse(ph, c, s0, s1, y0, y1, R):
    S = np.arange(s0, s1, 1 / R); Y = np.arange(y1, y0, -1 / R); P = peau(S, Y, c); q = proj(ph, P.reshape(-1, 3)); im = np.asarray(Image.open(os.path.join(ICI, "../fuselage/pointage/photos/%s.jpg" % ph)).convert("RGB"), np.float32)
    o = np.stack([ND.map_coordinates(im[..., k], [q[:, 1], q[:, 0]], order=1, mode="constant") for k in range(3)], -1).reshape(len(Y), len(S), 3); return o, S, Y
if __name__ == "__main__":
    ph, c = sys.argv[1], int(sys.argv[2]); s0, s1, y0, y1, R = map(float, sys.argv[3:8]); o, S, Y = redresse(ph, c, s0, s1, y0, y1, R); o = np.clip((o / 255) ** (1 / 1.15) * 255, 0, 255).astype(np.uint8)
    if c < 0: o = o[:, ::-1]
    im = Image.fromarray(o); d = ImageDraw.Draw(im); X = lambda s: (s - s0) * R if c > 0 else (s1 - s) * R
    for s in np.arange(np.ceil(s0), s1): d.line((X(s), 0, X(s), 6 if s % 5 else 16), fill="#ff00ff"); s % 5 or d.text((X(s) + 2, 8), "%d" % s, fill="#ff00ff")
    for y in np.arange(np.ceil(y0), y1): d.line((0, (y1 - y) * R, 6 if y % 5 else 16, (y1 - y) * R), fill="#ff00ff"); y % 5 or d.text((18, (y1 - y) * R - 5), "%d" % y, fill="#ff00ff")
    if len(sys.argv) > 9:
        for s in np.arange(np.ceil(s0 / 5) * 5, s1, 5): d.line((X(s), 0, X(s), im.height), fill="#ff00ff")
        for y in np.arange(np.ceil(y0 / 5) * 5, y1, 5): d.line((0, (y1 - y) * R, im.width, (y1 - y) * R), fill="#ff00ff")
    im.save(sys.argv[8], quality=93); print(im.size)
