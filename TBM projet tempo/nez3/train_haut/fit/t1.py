import sys; sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; S = W + "/nez3/train_haut/src"; sys.path.insert(0, S)
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import pieces_train_verin as V
from formes import souple, longueur
bpy.ops.wm.open_mainfile(filepath=W + "/nez3/train_haut/t/tout.blend")
for n in ("PUITS_CADRE", "PUITS_PANNEAU_AV", "PUITS_CAISSON", "TRAPPE_POUTRE_D"):
    o = bpy.data.objects.get(n)
    if not o: print("RAY absent", n); continue
    m = np.array(o.matrix_world); v = np.array([q.co for q in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; h = np.c_[v[:, 0], v[:, 2], -v[:, 1]] / .0254; T = BVHTree.FromPolygons(h.tolist(), [tuple(f.vertices) for f in o.data.polygons])
    for x, y in ((-6.93, -21.15), (-6.93, -20.5), (-7.2, -21.15), (-6.7, -21.15)):
        r = T.ray_cast(Vector((x, y, -78.5)), Vector((0, 0, 1))); print("RAY", n, x, y, None if r[0] is None else round(r[0][2], 3))
q = lambda *a: V.pt(V.MV, *a); av = V.v_((0, 0, 1.0)); C = {}
for nom, (X, Y), f in (("n1", V.RAC1, (-16.35, -87.3)), ("n2", V.RAC2, (-18.05, -86.35))):
    c, b = V._coude(f, av); e = b + av * 1.16; d = q(X, Y, V.Z_RAC - 1.90); k = .52 * np.linalg.norm(e - d); B = [d, d - V.AXV * k, e + av * k, e]
    C[nom] = (np.array([sum(c_ * q_ for c_, q_ in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), B)) for t in np.linspace(0, 1, 80)]), .20); C[nom + "raccord"] = (np.linspace(q(X, Y, V.Z_RAC), d, 20), .31); C[nom + "bout"] = (np.linspace(e, b - av * .4, 20), .3); C[nom + "coude"] = (np.linspace(b - av * .42, b - av * .42 - np.array([.46, 0, 0]), 9), .35)
    print("RAY noir", nom, d.round(2), e.round(2), C[nom][0][::16].round(2).tolist())
for nom, P in (("A", V.DURITE_A), ("B", V.DURITE_B)): C[nom] = (np.array(souple(P, .15)), .37)
C["pied"] = (np.linspace((-4.35 - 1.2, -19.5, -79.4), (-7.4, -19.5, -79.4), 20), None)
L = list(C)
for i, a in enumerate(L):
    for b in L[i + 1:]:
        if a[:2] == b[:2] and a[0] == "n" or "pied" in (a, b): continue
        D = np.linalg.norm(C[a][0][:, None] - C[b][0][None], axis=2); j = np.unravel_index(D.argmin(), D.shape); g = D[j] - C[a][1] - C[b][1]
        if g < .6: print("RAY jeu", a, b, round(float(g), 2), C[a][0][j[0]].round(2).tolist())
r = lambda s: np.interp(s, [1.235, 1.8, 2.1, 2.36, 2.56, 2.68, 2.73, 2.765, 2.81, 3.04], [.8, .8, .83, .91, 1.04, 1.2, 1.36, 1.42, 1.45, 1.45])
for a in ("A", "B", "n1", "n2"):
    g = 9
    for x, y, z in C[a][0]:
        for s in np.linspace(1.235, 3.04, 40): R = max(0, np.hypot(y + 19.5, z + 79.4) - r(s)); g = min(g, np.hypot(R, x + 4.35 + s))
    print("RAY pied", a, round(g - C[a][1], 2))
