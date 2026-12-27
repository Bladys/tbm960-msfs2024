# -*- coding: utf-8 -*-
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as P
from mathutils import Vector
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True, precision=2, linewidth=200)
for k in ("E", "C"):
    p = P.carenage(k, "mobile"); v = np.asarray(p.v); sh = [f for f, x in zip(p.f, p.m) if x in ("fuselage_ext", "stratifie_vert")]; T = BVHTree.FromPolygons(v.tolist(), [list(map(int, f)) for f in sh]); z = [f for f, x in zip(p.f, p.m) if x == "cadmium_jaune"]; print(k, len(z), "faces de coupelle, sommets par face", set(len(f) for f in z))
    for f in z[:12]:
        q = v[list(f)]; c = q.mean(0); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); h = T.find_nearest(Vector(c)); r = T.ray_cast(Vector(c + n * .0005), Vector(n), 3.0); s = (c - np.array(h[0])) @ np.array(h[1]); print("  centre", c, "normale", n, "cote de la coque (mm, >0 dehors)", round(s / P.K, 2), "rayon selon la normale touche", None if r[0] is None else round(r[3] / P.K, 1))
