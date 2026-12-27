# -*- coding: utf-8 -*-
"""Petites marques de la fonderie : aretes dont les deux faces font un angle notable alors qu'elles sont petites (esquilles), et faces dont la normale s'ecarte de la moyenne des voisines. marques.py -- <blend> [objet] [cx,cy,cz:rayon]"""
import bpy, bmesh, sys, numpy as np, math
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import cotes_train as K
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); o = bpy.data.objects[a[1] if len(a) > 1 else "CORPS_FUT"]; IN = .0254; H2T = np.linalg.inv(K.T2H)
B = np.array(o.matrix_world); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces)
def T(v): c = B[:3, :3] @ np.array(v) + B[:3, 3]; c = np.array([c[0], c[2], -c[1]]) / IN; return H2T[:3, :3] @ c + H2T[:3, 3]
bm.verts.ensure_lookup_table(); P = np.array([T(v.co) for v in bm.verts]); L = []
for f in bm.faces:
    i = [v.index for v in f.verts]; p = P[i]; n = np.cross(p[1] - p[0], p[2] - p[0]); ar = np.linalg.norm(n) / 2; n = n / (2 * ar + 1e-15); f.tag = False; L.append((f, p.mean(0), n, ar, p))
N = {f.index: n for f, _, n, _, _ in L}; A = {f.index: ar for f, _, _, ar, _ in L}
if len(a) > 2:
    c, r = a[2].split(":"); c = np.array([float(x) for x in c.split(",")]); r = float(r)
    for f, m, n, ar, p in sorted(L, key=lambda q: np.linalg.norm(q[1] - c)):
        if np.linalg.norm(m - c) > r: break
        ang = [math.degrees(math.acos(np.clip(n @ N[g.index], -1, 1))) for e in f.edges for g in e.link_faces if g is not f]; l = [np.linalg.norm(p[k] - p[(k + 1) % 3]) for k in range(3)]; print("  face", np.round(m, 2), "n", np.round(n, 2), "aire %.4f h %.3f" % (ar, 2 * ar / max(l)), "angles", np.round(ang).astype(int), "mat", f.material_index)
else:
    R = []
    for f, m, n, ar, p in L:
        V = {g.index for v in f.verts for g in v.link_faces} - {f.index}; w = sum(N[g] * A[g] for g in V); w = w / (np.linalg.norm(w) + 1e-15); d = math.degrees(math.acos(np.clip(n @ w, -1, 1))); l = max(np.linalg.norm(p[k] - p[(k + 1) % 3]) for k in range(3)); h = 2 * ar / l
        if d > 50 and h < .08: R.append((d, h, l, m, n))
    S = []
    for f, m, n, ar, p in L:
        l = [np.linalg.norm(p[k] - p[(k + 1) % 3]) for k in range(3)]; h = 2 * ar / max(l); g = [(math.degrees(math.acos(np.clip(n @ N[x.index], -1, 1))), e.calc_length() / IN) for e in f.edges for x in e.link_faces if x is not f]
        lg = sorted(g, key=lambda q: -q[1])[:2]                                                  # les deux grands cotes d'une aiguille
        if min(q[0] for q in lg) > 25: S.append((min(q[0] for q in lg), h, max(l), m, n, [round(q[0]) for q in g]))
    S.sort(key=lambda q: -q[0] * q[2]); print("SEULES", len(S))
    for d, h, l, m, n, g in S[:70]: print("  seule %3.0f deg  h %.3f l %.2f  a" % (d, h, l), np.round(m, 2), "n", np.round(n, 2), g)
    R.sort(key=lambda q: -q[0] * q[2]); print("ESQUILLES", len(R))
    for d, h, l, m, n in R[:60]: print("  %3.0f deg  h %.3f l %.2f  a" % (d, h, l), np.round(m, 2), "n", np.round(n, 2))
