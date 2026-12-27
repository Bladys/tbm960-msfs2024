# volume balaye par les pieces mobiles sous le cone, en (R, theta relatif a la pale 1, a), pas de -9,3 a 86,1 ; et moyeu
import sys, math
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src")
import bpy, numpy as np
import cotes as C
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/train/"
bpy.ops.wm.open_mainfile(filepath=D + "avant/TBM960_HELICE.blend"); SC = bpy.context.scene; IN = .0254
print("cone", "A_AV", C.A_CONE_AV, "A_AR", C.A_CONE_AR, "R_DECOUPE", C.R_DECOUPE, "L_DECOUPE", C.L_DECOUPE, "E", C.E_CONE, [(a, round(float(C.rayon_cone(a)), 2)) for a in (-4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6, 8, 10, 12)])
for o in bpy.data.objects:
    if o.type == "MESH" and not o.name[-2:] in ("_2", "_3", "_4", "_5"): print(o.name, o["groupe"], o["os"], len(o.data.polygons))
def points(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); M = np.array(e.matrix_world); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", T); e.to_mesh_clear(); return co / IN, T.reshape(-1, 3)
def dense(P, T, pas=.12):
    out = [P]; a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; l = np.maximum(np.linalg.norm(b - a, axis=1), np.maximum(np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1))); 
    for n in (2, 4, 8, 16, 32):
        m = (l > pas * n / 2) & (l <= pas * n) if n < 32 else l > pas * 16
        for i in range(n + 1):
            for j in range(n + 1 - i): out.append(a[m] + (b[m] - a[m]) * i / n + (c[m] - a[m]) * j / n)
    return np.vstack(out)
S = {}
for b in np.arange(-9.3, 86.2, 5.3):
    SC.frame_set(int(math.floor(90 - b)), subframe=(90 - b) % 1); dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    for o in bpy.data.objects:
        if o.type != "MESH" or o["groupe"] == "CONE" or o.name[-2:] in ("_2", "_3", "_4", "_5"): continue
        fixe = o["os"] == "FIXE" and b > -9
        if fixe: continue
        P, T = points(o, dg); k = np.hypot(P[:, 0], P[:, 2]) < 12
        if not k.any(): continue
        if o.name.startswith("PALE_"): T = T[(k[T]).any(1)]
        q = dense(P, T); q = q[(np.hypot(q[:, 0], q[:, 2]) < 11)]; H = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1); S.setdefault(o.name, []).append(H.astype(np.float32))
S = {n: np.vstack(v) for n, v in S.items()}; np.savez_compressed(D + "essai/balaye.npz", **S)
for n, H in S.items():
    r = np.hypot(H[:, 0], H[:, 1]); th = np.degrees(np.arctan2(H[:, 1], H[:, 0])); print("%-22s R %.2f a %.2f  a %.2f a %.2f" % (n, r.min(), r.max(), H[:, 2].min(), H[:, 2].max()), len(H))
