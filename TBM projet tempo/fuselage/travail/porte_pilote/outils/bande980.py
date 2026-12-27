"""bande redressee le long du contour de porte vue par t980 : lignes = abscisse s, colonnes = ecart en px a la projection du point (e 0, d 0), suivant la direction image de la profondeur
python bande980.py suffixe s0 s1 sortie [gamma]"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
suf = sys.argv[1].strip("-"); s0, s1 = float(sys.argv[2]), float(sys.argv[3]); g = float(sys.argv[5]) if len(sys.argv) > 5 else .7
cam = sys.argv[6] if len(sys.argv) > 6 else "980"; pj = dict([("980", p980), ("330", p330)])[cam]; A = np.asarray(Image.open(R + "recherche/portes/" + dict([("980", "t980_pilote_z.jpg"), ("330", "n330kt_ml_pil.jpg")])[cam]).convert("RGB"), float); im = Image.open(V + "v%s%s.png" % (cam, suf)).convert("RGB").resize((A.shape[1], A.shape[0]), 3); B = np.asarray(im, float)
def lit(I, p):
    x, y = np.clip(p[..., 0], 0, I.shape[1] - 1.01), np.clip(p[..., 1], 0, I.shape[0] - 1.01); i, j = x.astype(int), y.astype(int); u, v = (x - i)[..., None], (y - j)[..., None]
    return (I[j, i] * (1 - u) + I[j, i + 1] * u) * (1 - v) + (I[j + 1, i] * (1 - u) + I[j + 1, i + 1] * u) * v
n = 1000; s = np.linspace(s0, s1, n); q, w, _ = au(s); pt = lambda e, d: pj(K.point(q + np.asarray(e).reshape(-1, 1) * w, np.broadcast_to(d, n))) ; e0 = np.zeros(n)
P0, P1 = pt(e0, 0.0), pt(e0, -1.0); t = P1 - P0; ech = np.linalg.norm(t, axis=1); t /= ech[:, None]
x = np.arange(-14, 66, .1) * (1 if cam == '980' else 1.6); out = Image.new("RGB", (2 * len(x) + 6, n), "red")
for k, I in enumerate((A, B)):
    c = lit(I, P0[:, None] + x[None, :, None] * t[:, None]); c = 255 * (np.clip(c, 0, 255) / 255) ** g; out.paste(Image.fromarray(c.astype(np.uint8)), (k * (len(x) + 6), 0))
D = ImageDraw.Draw(out); dc = d_tube(s)
def trace(e, d, col):
    p = pt(np.broadcast_to(e, n), d); c = ((p - P0) * t).sum(1)
    for i in range(0, n, 4): X = (c[i] / (1 if cam == '980' else 1.6) + 14) * 10; D.point([(X, i), (X + 1, i)], fill=col)
trace(0, -.05, "red"); trace(-.435, dc + .235, "lime"); trace(-.435, dc - .235, "lime"); trace(-.80, dc - .37, "cyan"); trace(-.80, dc - .37 + .25, "yellow"); trace(-.80, -2.0, "magenta")
for k in (0, 1):
    for v in range(-10, 66, 10): X = k * (len(x) + 6) + (v + 14) * 10; D.line([(X, 0), (X, 10)], fill="red"); D.text((X + 2, 8), "%g" % (v * (1 if cam == "980" else 1.6)), fill="red")
for v in np.arange(np.ceil(s0), s1, 1): Y = (v - s0) / (s1 - s0) * n; D.line([(0, Y), (8, Y)], fill="red"); D.text((10, Y - 5), "%g" % v, fill="red")
out.save(V + sys.argv[4], quality=92); print(out.size, "px/in de profondeur", ech[::100].round(1))
