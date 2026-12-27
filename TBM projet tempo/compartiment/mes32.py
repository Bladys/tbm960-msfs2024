import sys, os
exec(open("peau_x.py", encoding="utf-8").read().split("# ---")[0]) if False else None
from plan3 import *
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, "src"); import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import pieces_capot as PC, pieces_alentour as PA
S = lambda P: np.array([P[0], P[1], -3.85 - P[2]])                       # H -> (x, y, s)
def rep(y, s=31.95, d=0): l = PC.abscisse(s, y=y); p = S(np.array(PC.pt(s, l, 1, d))); n = np.array(PC.normale(s, l, 1), float); return p, np.array([n[0], n[1], -n[2]])
for y in (1, -1, -3, -5): print("cadre avant y", y, [np.round(v, 3).tolist() for v in rep(y)], "a 3,5 in de profondeur", np.round(rep(y, 31.95, 3.5)[0], 2).tolist())
p0, n = rep(-3.0, 31.97); t = S(np.array(PC.pt(31.97, PC.abscisse(31.97, y=-5.0), 1, 0))) - S(np.array(PC.pt(31.97, PC.abscisse(31.97, y=-1.0), 1, 0))); t /= np.linalg.norm(t); n = n - (n @ t) * t; n /= np.linalg.norm(n); z = np.cross(n, t); z = z * np.sign(z[2]); print("plan du cadre : origine", p0.round(3), "vers la peau", n.round(3), "vers le bas", t.round(3), "vers l'arriere", z.round(3))
a = lambda X, Y: q(B874, 950, X, Y)
def lire(nom, L, h): print(nom, "h", h, [tuple(np.round([(P - p0 - z * h) @ n, (P - p0 - z * h) @ t], 2).tolist()) for P in (plan("874", a(*u), p0 + z * h, z) for u in L)])
lire("platine verte", [(265, 260), (375, 230), (262, 300), (278, 400), (290, 500), (245, 540), (222, 580), (228, 612)], .06)
lire("semelle creme", [(300, 320), (375, 290), (297, 330), (310, 480), (290, 540), (255, 590), (252, 625), (545, 400), (560, 480), (610, 530), (620, 560)], .2)
lire("vis", [(345, 348), (297, 578), (522, 428)], .2)
lire("caisson : arete haute puis base", [(330, 520), (430, 500), (330, 600), (332, 700)], .3)
for h in (.8, 1.2, 1.6): lire("caisson face", [(375, 545), (470, 520), (375, 760), (460, 650), (465, 800)], h)
lire("bouton noir", [(225, 435), (185, 435), (262, 435), (225, 360), (225, 522), (232, 428), (228, 463)], .3)
lire("joint : bords", [(128, 100), (180, 100), (225, 100), (124, 400), (176, 400), (250, 400), (128, 560), (184, 560)], 0)
print(PA.__file__, [k for k in dir(PA) if k.startswith("_")][:60])
