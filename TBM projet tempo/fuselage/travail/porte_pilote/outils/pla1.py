import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from cou1 import *; from camh3 import ph3
from PIL import Image, ImageDraw
AS = np.linspace(-129.35, -119.8, 9); q = np.array([station(a) for a in AS]); t = Q._n(q[-1] - q[0]); w = np.array([t[1], -t[0]]); w = w if (K.point(q + .2 * w) - K.point(q))[:, 1].mean() < 0 else -w
L = {}
for ww, d in ((-.2, -1.51), (.3, -2.2), (.55, -2.55), (.78, -2.87)):
    P = K.point(q + ww * w, d); L[(ww, d)] = P; print(ww, d, "980", np.round(p980(P)).astype(int).tolist()); print("     hls", np.round(ph3(P)).astype(int).tolist(), "H", np.round(P[[0, -1]], 2).tolist())
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
A = Image.open(R + "recherche/portes/t980_pilote_z.jpg").convert("RGB"); c = (330, 540, 530, 640); k = 7; o = A.crop(c).resize(((c[2] - c[0]) * k, (c[3] - c[1]) * k), 3); D = ImageDraw.Draw(o)
for (ww, d), P in L.items(): D.line([tuple((p - np.array(c[:2])) * k) for p in p980(P)], fill={-.2: "yellow", .3: "cyan", .55: "lime", .78: "red"}[ww], width=1)
o.save(R + "travail/porte_pilote/vues/zz1.jpg", quality=92)
