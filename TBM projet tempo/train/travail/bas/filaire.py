# filaire.py <blend> OBJET COMPAS_BAS|COMPAS_HAUT|T x0,x1,s0,s1 sortie.png [sens=1] : aretes du maillage vues suivant w (repere du compas), couleur = normale des coins
import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); import bpy, cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[1]]; IN = .0254; T2H = np.array(K.T2H)
me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); M = np.array(o.matrix_world); c = c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; H2T = np.linalg.inv(T2H); c = c @ H2T[:3, :3].T + H2T[:3, 3]
if A[2] != "T":
    P, G = np.array(K.COMPAS_BAS_T if A[2] == "COMPAS_BAS" else K.COMPAS_HAUT_T), np.array(K.COMPAS_GENOU_T); s = (G - P) / np.linalg.norm(G - P); w = np.array([0, -s[2], s[1]]); d = c - P * [0, 1, 1]; c = np.stack([c[:, 0], d @ s, d @ w], 1)
me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); sens = float(A[5]) if len(A) > 5 else 1
np.savez(A[4].replace(".png", ".npz"), v=c, t=t); x0, x1, s0, s1 = [float(q) for q in A[3].split(",")]; R = 1600 / (x1 - x0)
print("FILAIRE", len(t), "triangles")
