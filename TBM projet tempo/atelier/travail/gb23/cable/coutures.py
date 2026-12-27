"""coutures UV du corps de la fiche : aretes dont les deux faces n'ont pas la meme place en UV"""
import sys
sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun"]
import chemin, file_attente
import bpy, numpy as np, mouv_gb23_cable as C
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; m = o.data; uv = m.uv_layers[0].data; I = np.linalg.inv(C.FICHE_REPOS); M = np.array(o.matrix_world); E = {}
def loc(v): p = M[:3, :3] @ np.array(m.vertices[v].co) + M[:3, 3]; p = np.array([p[0], p[2], -p[1]]) / .0254; return I[:3, :3] @ p + I[:3, 3]
for f in m.polygons:
    L = list(f.loop_indices)
    for a, b in zip(L, L[1:] + L[:1]): i, j = m.loops[a].vertex_index, m.loops[b].vertex_index; E.setdefault(tuple(sorted((i, j))), []).append((f.index, {i: np.array(uv[a].uv), j: np.array(uv[b].uv)}))
n = 0
for (i, j), L in E.items():
    if len(L) != 2: continue
    d = max(np.linalg.norm(L[0][1][k] - L[1][1][k]) for k in (i, j)); P, Q = loc(i), loc(j)
    if d > 1e-5:
        n += 1; na, nb = (np.array(m.polygons[L[k][0]].normal) for k in (0, 1)); ang = np.degrees(np.arccos(np.clip(na @ nb, -1, 1)))
        if ang < 25 and P[2] > 3.5: print("couture z %.2f %.2f  x %.2f %.2f  y %.2f %.2f  angle %.1f  longueur %.2f" % (P[2], Q[2], P[0], Q[0], P[1], Q[1], ang, np.linalg.norm(P - Q)))
print("coutures", n, "sur", len(E))
