# k102.py : dessous de la profondeur gauche près de l'emplanture, sur N2PD de profil : lignes et vis du modèle par-dessus la photo -> ref/q5.jpg
import sys, numpy as np
from k39 import cam, SRC
sys.path.insert(0, "../../src")
from sansblender import E
from k99 import droite, M
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
vue, deg, x0, y0, x1, y1 = sys.argv[1], float(sys.argv[2]), *map(float, sys.argv[3:7]); cote = int(sys.argv[7]) if len(sys.argv) > 7 else 1; pts = [tuple(map(float, t.split(","))) for t in sys.argv[8:]]
P, c = cam(vue); I = Image.open("../../recherche/empennage/photos/" + SRC[vue]).convert("RGB"); k = I.size[0] / c["w"]; w = 1600; s = w / (x1 - x0); h = int((y1 - y0) * s)
im = I.transform((w, h), Image.EXTENT, (x0, y0, x1, y1), Image.BICUBIC).point(lambda t: int(255 * (t / 255) ** .6)); nu = im.copy(); d = ImageDraw.Draw(im)
def tr(q, col, r=0):
    u = (P(droite(q, cote, deg)) * k - (x0, y0)) * s
    if r: [d.ellipse([a - r, b - r, a + r, b + r], outline=col, width=2) for a, b in u]
    else: d.line([tuple(t) for t in u], fill=col, width=1)
S = lambda x, a, f: np.stack(np.broadcast_arrays(np.asarray(x, float), M.y_plan(x, a, f), np.asarray(a, float)), 1)
for f, col in ((-1, (0, 255, 0)), (1, (255, 0, 0))):
    x = np.linspace(13.1, 66.1, 200); tr(S(x, M.ligne_tab_prof(x), f), col); a = np.linspace(-392.97, float(M.bf_plan(13.1)), 20); tr(S(13.1 + .04 * (-393 - a), a, f), col); x = np.linspace(2, 60, 200); tr(S(x, M.bf_plan(x), f), col)
xb = np.array([3.0, 5.4, 7.8, 10.1, 12.5]); tr(S(xb, M.ligne_tab_prof(xb) - .60, -1), (0, 255, 255), 9); xh = np.array([2.78, 5.16, 7.53, 9.9, 12.23]); tr(S(xh, M.ligne_tab_prof(xh) + .42, 1), (255, 0, 255), 9)
for u, v in pts:
    t = np.array([x0 + u / s, y0 + v / s]); f = lambda q: (P(droite([[q[0], float(M.y_plan(q[0], q[1], -1)), q[1]]], cote, deg)) * k - t)[0]; r = least_squares(f, [12, -394]); print("dessous (%d,%d) natif %.1f %.1f : x %.2f a %.2f = ligne du tab %+.2f" % (u, v, *t, *r.x, r.x[1] - float(M.ligne_tab_prof(r.x[0]))))
o = Image.new("RGB", (w, 2 * h + 6)); o.paste(nu, (0, 0)); o.paste(im, (0, h + 6)); o.save("ref/q5.jpg", quality=92); print(o.size, s)
