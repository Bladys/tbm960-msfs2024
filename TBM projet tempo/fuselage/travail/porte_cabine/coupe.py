# Blender : coupes planes du modele -> npz ; dessin par coupe_dessin.py. args : fichier.blend sortie.npz etat=cabine:0 plan plan ... (plan = a:-215 | y:5 | b:av:10 (section au bord, cote:y) )
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente
import bpy, json, numpy as np
import mouvement_fus as KM
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); et = KM.lit(next((q[5:] for q in A[2:] if q.startswith("etat=")), "")); M = KM.etat(**et); plans = [q for q in A[2:] if ":" in q and "=" not in q]
PL = []
for q in plans:
    c = q.split(":")
    if c[0] == "a": PL.append((np.array([0, 0, float(c[1])]), np.array([1., 0, 0]), np.array([0, 1., 0])))
    elif c[0] == "y": PL.append((np.array([0, float(c[1]), 0]), np.array([0, 0, 1.]), np.array([1., 0, 0])))
    elif c[0] == "x": PL.append((np.array([float(c[1]), 0, 0]), np.array([0, 0, 1.]), np.array([0, 1., 0])))
    else:
        import pieces_fus_porte_cabine as P; m = P.bord(P.lieu(float(c[2]), c[1]), 0, 0)[0]; PL.append((m[:3, 3], m[:3, 2], m[:3, 1]))
out = [[] for _ in PL]; noms = []
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    me = o.data; me.calc_loop_triangles(); c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; m = M.get(o["os"], np.eye(4)); c = c @ m[:3, :3].T + m[:3, 3]; t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); noms.append((o.name, o["os"])); n = len(noms) - 1
    for i, (O, ex, ey) in enumerate(PL):
        h = (c - O) @ np.cross(ex, ey); g = h[t]; s = g > 0; k = s.any(1) & ~s.all(1)
        for f, q, z in zip(t[k], g[k], s[k]):
            p = []
            for a, b in ((0, 1), (1, 2), (2, 0)):
                if z[a] != z[b]: w = q[a] / (q[a] - q[b]); x = c[f[a]] * (1 - w) + c[f[b]] * w - O; p.append((x @ ex, x @ ey))
            if len(p) == 2: out[i].append((*p[0], *p[1], n))
np.savez(A[1], plans=np.array(plans), noms=np.array([a for a, b in noms]), os=np.array([b for a, b in noms]), **{"s%d" % i: np.array(q, float).reshape(-1, 5) for i, q in enumerate(out)}); print("coupes", [len(q) for q in out])
