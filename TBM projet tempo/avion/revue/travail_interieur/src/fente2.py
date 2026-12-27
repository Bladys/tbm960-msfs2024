import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fus"))
import numpy as np, math
import tolerie as T, cotes_fuselage as F, surface_fuselage as S
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fus", "pieces_fus_vitrage.py"), encoding="utf8").read()
ns = dict(np=np, T=T, F=F, S=S, math=math); i = src.index("CADRE_H = ["); j = src.index("def nappe_boucle"); exec(src[i:j], ns)
def prof(k, p):
    """profondeur sous la peau de points p (n,3)"""
    u = k.de_points(p); d = np.zeros(len(p))
    for _ in range(6):
        q = k.point(u, d); n = k.normale(u); e = p - q; d = d + (e * n).sum(1); t = e - (e * n).sum(1)[:, None] * n; u = k.de_points(k.point(u, 0.0) + t)
    return d, np.linalg.norm(p - k.point(u, d), axis=1)
for h in ("F1", "F2", "F3", "R1", "R2", "R3", "R4"):
    fond = -2.73 if h == "R2" else -F.GARNI
    k, C = ns["bord_interieur"](h); W = T._dehors(C); l = ns["largeur_conge"](h, W); P = k.point((C + (l - .02)[:, None] * W)[::4], fond + .05); m = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        t = np.linspace(0, 1, 21)[:, None]; d, r = prof(k, a + (b - a) * t); i = d.argmin(); q = a + (b - a) * t[i]; m.append((fond - d[i], np.linalg.norm(b - a), q, int((d < fond).sum()) / 21 * np.linalg.norm(b - a)))
    m.sort(key=lambda v: -v[0]); print(h, "; ".join("sort de %.3f in a (x %.1f y %.1f a %.1f), corde %.1f in, visible sur %.1f in" % (v[0], *v[2], v[1], v[3]) for v in m[:3]))
