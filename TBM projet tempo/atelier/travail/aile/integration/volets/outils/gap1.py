# -*- coding: utf-8 -*-
"""jeux locaux : pied du pitot, semelle du carenage E sous la peau, cables pres de la chape basse E"""
import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_mecavolet as P
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; np.set_printoptions(suppress=True, precision=2, linewidth=200); bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return c, t.reshape(-1, 3)
M = P._axe(2); I = np.linalg.inv(M)
for n in ("EQ_PITOT_MAT", "EQ_PITOT_EMBASE"):
    c, t = lit(n); b = np.array([float(G.y_bas(q[0], q[2])) for q in c]); d = c[:, 1] - b; s = d > -.05; L = np.c_[c[s], np.ones(s.sum())] @ I.T / P.K
    print(n, "au-dessus de la peau (po) max", d.max(), "boite H", c[s].min(0), c[s].max(0), "boite locale X Y Z", L[:, :3].min(0), L[:, :3].max(0))
c, t = lit("MVOLET_CARENAGE_FIXE_E"); vi, ti = lit("AILE_INTRADOS"); T = BVHTree.FromPolygons(vi.tolist(), ti.tolist()); k = G.RAIL_E; res = []
for tr in t:
    q = c[tr]
    for w in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (1/3, 1/3, 1/3)):
        p = w @ q; 
        r = T.ray_cast(Vector(p + [0, -3, 0]), Vector((0, 1, 0)), 6)
        if r[0] is not None: res.append((r[0].y - p[1], *k.sht(np.array([p]))[0], float(G.y_bas(p[0], p[2])) - r[0].y))
R = np.array(res); s = R[:, 2] > 232; R = R[s]; o = np.argsort(R[:, 0]); print("carenage E : ecart sous la peau (mm), s, h, t, corde peau (mm)"); 
for i in o[:14]: print(np.r_[R[i, 0] * 25.4, R[i, 1:4], R[i, 4] * 25.4])
print("part des points entre 0 et 3 mm sous la peau :", ((R[:, 0] > 0) & (R[:, 0] < .12)).mean())
c, t = lit("COMMANDE_CABLES"); Q = G.RAIL_E.sht(c); s = (np.abs(Q[:, 2]) < 40) & (Q[:, 0] < -150); print("cables pres du rail E, s h t :"); print(Q[s].min(0), Q[s].max(0)); 
u = np.unique(np.round(Q[s] / 4) * 4, axis=0); print(u[:60])
