# quel triangle se trouve sous un pixel d'une vue de l'etabli ? bl pixel.py SF blend "ox,oy,oz" "tx,ty,tz" champ LxH "x,y;x,y"
import sys, os
sys.dont_write_bytecode = True
SF, src, o_, t_, champ, dim, pts = sys.argv[sys.argv.index("--") + 1:][:7]; os.environ.setdefault("PP_CACHE", "1")
for p in (os.path.dirname(SF), SF, os.path.dirname(os.path.abspath(__file__))): sys.path.insert(0, p)
import bpy, numpy as np, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import fonte as C, pieces_fus_porte_pilote as M
from normales_diag import lit, R, IN
v3 = lambda s: np.array([float(x) for x in s.split(",")]); o, t = v3(o_), v3(t_); W, H = (int(x) for x in dim.split("x")); z = (o - t) / np.linalg.norm(o - t); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); k = math.tan(math.radians(float(champ)) / 2) * 2 / W
for nom, f, s in (("PP_GARNITURE_HAUT", M.f_haut, M.redresse), ("PP_GARNITURE_BAS", M.f_bas, None), ("PP_ACCOUDOIR", M.f_acc, None)):
    ob = bpy.data.objects[nom]; V, F_ = lit(ob); T = BVHTree.FromPolygons(V.tolist(), F_.tolist()); ns = {}
    for n, a in (("N0", s or (lambda o, N: N)), ("exact", M.exactes_(f, s))): ob.data = ob.data.copy(); M.normales_(ob, 50.0, a); N = np.empty(len(F_) * 9, np.float32); ob.data.corner_normals.foreach_get("vector", N); ns[n] = (N.reshape(-1, 3) @ R).reshape(-1, 3, 3)
    for p in pts.split(";"):
        a, b = (float(q) for q in p.split(",")); d = -z + x * (a - W / 2) * k + y * (H / 2 - b) * k; d /= np.linalg.norm(d); h = T.ray_cast(Vector(o), Vector(d))
        if h[0] is None: continue
        i = h[2]; P = V[F_[i]]; n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); print(nom, p, "point", np.round(h[0], 3), "distance %.1f" % h[3], "triangle", i, np.round(P, 2).tolist(), "face", np.round(n, 2))
        for q in range(3): c = P[q] + (P.mean(0) - P[q]) * .1; print("      coin %d  face-N0 %3.0f  face-exact %3.0f  gradient-exact %3.0f  f %.4f" % (q, *[np.degrees(np.arccos(np.clip(u, -1, 1))) for u in (n @ ns["N0"][i, q], n @ ns["exact"][i, q], C.gradient(f, c[None], .02)[0] @ ns["exact"][i, q])], f(P[q][None])[0]))
