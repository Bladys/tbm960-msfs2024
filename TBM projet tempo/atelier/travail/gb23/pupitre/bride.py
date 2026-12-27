# encombrement du presse-étoupe du câble 28 V contre le flanc du caisson, et bord de la joue noire : blender --background --python bride.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np, cotes_gb23 as G
bpy.ops.wm.open_mainfile(filepath=A[0])
def som(n): o = bpy.data.objects[n]; c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000
for n in ("CAB_ROULEAU_ETOUPES", "CAB_ALT_ETOUPES", "CAB_ROULEAU_ARRIVEE", "CAB_ALT_ARRIVEE"):
    if n not in bpy.data.objects: print("BRIDE", n, "absent"); continue
    c = som(n); print("BRIDE %-20s x %.1f..%.1f  h %.1f..%.1f  a %.1f..%.1f" % (n, *c[:, 0][[c[:, 0].argmin(), c[:, 0].argmax()]], c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max()))
    if n == "CAB_ROULEAU_ETOUPES":
        q = c[c[:, 2] > -262]; m = (q[:, :2].min(0) + q[:, :2].max(0)) / 2; r = np.linalg.norm(q[:, :2] - m, axis=1).max(); t = G.V_FACE[:2]; nn = G.N_FACE[:2]; d = (m - np.array(G.FACE_BAS)) @ nn; print("BRIDE   côté caisson : centre (x %.1f, h %.1f), rayon %.1f, a %.1f..%.1f ; centre à %.1f mm derrière la face, bord de la joue à 24 : il manque %.1f mm" % (*m, r, q[:, 2].min(), q[:, 2].max(), -d, 24 + r + d))
