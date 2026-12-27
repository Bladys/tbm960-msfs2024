"""bande redressee du chant de la porte OUVERTE, vue par F-HAHF (ho) ou N960DH (dh) : lignes = abscisse s, colonnes = profondeur apparente (en pouces) le long de la direction image de d
python bande_ouv.py ho|dh s0 s1 sortie [gamma]"""
import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *; import commun as CO
import pieces_fus_porte_pilote as Q
from PIL import Image, ImageDraw
z, s0, s1, nom = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; g = float(sys.argv[5]) if len(sys.argv) > 5 else .7
A_, B_, _ = F.AXES["PORTE_PILOTE"]; MO = F.matrice(A_, B_, {"ho": -117.25, "dh": -119.75}[z]); pj = lambda P: CO.projz(z, F.applique(MO, P)); I = np.asarray(Image.open(CO.ZOOM[z][1]).convert("RGB"), float)
def lit(I, p):
    x, y = np.clip(p[..., 0], 0, I.shape[1] - 1.01), np.clip(p[..., 1], 0, I.shape[0] - 1.01); i, j = x.astype(int), y.astype(int); u, v = (x - i)[..., None], (y - j)[..., None]
    return (I[j, i] * (1 - u) + I[j, i + 1] * u) * (1 - v) + (I[j + 1, i] * (1 - u) + I[j + 1, i + 1] * u) * v
n = 1000; s = np.linspace(s0, s1, n); q, w, _ = au(s); pt = lambda e, d: pj(K.point(q + np.broadcast_to(e, n)[:, None] * w, np.broadcast_to(d, n)))
P0, P1 = pt(0, 0.0), pt(0, -1.0); t = P1 - P0; ech = np.linalg.norm(t, axis=1); t /= ech[:, None]; print("px/in", ech[::100].round(1))
x = np.arange(-1.0, 7.0, .008); c = lit(I, P0[:, None] + (x[None, :, None] * ech[:, None, None]) * t[:, None]); c = 255 * (np.clip(c, 0, 255) / 255) ** g; out = Image.fromarray(c.astype(np.uint8)); out = out.copy(); D = ImageDraw.Draw(out)
def trace(e, d, col):
    e = np.broadcast_to(np.asarray(e, float), n); p = pt(np.nan_to_num(e, nan=-1.0), d); c = np.where(np.isnan(e), -5, ((p - P0) * t).sum(1) / ech)
    for i in range(0, n, 4): X = (c[i] + 1) / .008; D.point([(X, i), (X + 1, i)], fill=col)
def e_chant(d, f):
    r = []; ee = np.arange(.6, -4.2, -.02)
    for i in range(0, n, 20):
        v = f(K.point(q[i] + ee[:, None] * w[i], d)); k = np.nonzero(v <= 0)[0]; r.append(ee[k[0]] if len(k) else np.nan)
    return np.interp(np.arange(n), np.arange(0, n, 20), np.array(r))
tt = lambda P: np.minimum(f_haut(P), f_bas(P))
trace(0, -.05, "red"); trace(-.36, d_tube(s) + .28, "lime"); trace(-.36, d_tube(s) - .28, "lime")
for d, col in ((-.8, "cyan"), (-1.5, "white"), (-2.0, "yellow"), (-2.5, "white"), (-3.0, "yellow"), (-3.3, "white"), (-3.6, "magenta"), (-4.5, "magenta")): trace(e_chant(d, tt), d, col)
for v in np.arange(-1, 7, .5): X = (v + 1) / .008; D.line([(X, 0), (X, 10)], fill="red"); D.text((X + 2, 8), "%g" % v, fill="red")
for v in np.arange(np.ceil(s0), s1, 1): Y = (v - s0) / (s1 - s0) * n; D.line([(0, Y), (8, Y)], fill="red"); D.text((10, Y - 5), "%g" % v, fill="red")
out.save(R_ + nom if False else "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/vues/" + nom, quality=92); print(out.size)
