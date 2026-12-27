# coupe du modele (blend) a une station a, ou a un x : segments par objet
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/src")
import file_attente
import bpy, numpy as np, os
import mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT = A[0], A[1]
Q = dict(a.split("=", 1) for a in A[2:])
bpy.ops.wm.open_mainfile(filepath=BL); IN = .0254
et = K.lit(Q.get("etat", "")); M = K.etat(**et); D = {}
pre = Q.get("seul", "PC_,ESC_,RAMPE_,CABINE_,KARMAN_,PEAU,EQ_,VITRE_,ISSUE_").split(",")
for o in bpy.context.scene.objects:
    if o.type != "MESH" or "os" not in o or not any(o.name.startswith(p) for p in pre): continue
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); c = np.empty(3 * n); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3)
    W = np.array(o.matrix_world); c = c @ W[:3, :3].T + W[:3, 3]; H = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    m = M[o["os"]]; H = H @ m[:3, :3].T + m[:3, 3]
    t = np.empty(3 * len(me.loop_triangles), np.int64); me.loop_triangles.foreach_get("vertices", t); D[o.name] = (H.astype(np.float32), t.reshape(-1, 3).astype(np.int32), o["os"])
np.savez_compressed(OUT, noms=np.array(list(D)), os=np.array([D[k][2] for k in D]), **{"v_" + k: D[k][0] for k in D}, **{"t_" + k: D[k][1] for k in D})
print("ecrit", OUT, len(D), "objets")
