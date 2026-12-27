# places libres pour une bride de rayon R sur le flanc arrière du caisson : blender --background --python libre.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0]); R, P, N = 28.0, [], []
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(("ETIQUETTE_", "CAB_", "CAR_BAC", "PUP_CAISSON", "PUP_DESSUS")): continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000; o.data.calc_loop_triangles(); t = np.array([q.vertices[:] for q in o.data.loop_triangles])
    if not len(t): continue
    T = c[t]; g = np.array([(i, j, 1 - i - j) for i in np.linspace(0, 1, 9) for j in np.linspace(0, 1, 9) if i + j <= 1.0001]); q = np.einsum("gk,tkd->tgd", g, T).reshape(-1, 3); m = (q[:, 2] > -283) & (q[:, 2] < -239.5) & (q[:, 0] > -300) & (q[:, 0] < 120) & (q[:, 1] > 420) & (q[:, 1] < 680)
    if m.any(): P.append(q[m][:, :2]); N.append((o.name, m.sum()))
print("LIBRE pièces dans la tranche a -283..-240 :", ", ".join("%s" % n for n, _ in N)); P = np.concatenate(P)
for h in range(645, 455, -15):
    L = ""
    for x in range(-210, 91, 15):
        face = (x + 286) * .6084 - (h - 512) * .7937; d = np.hypot(P[:, 0] - x, P[:, 1] - h).min(); L += " %4d" % min(d, 999) if face > 24 + R and h - R > 442 and h + R < 660 and x + R < 98 else "    ."
    print("LIBRE h %3d :%s" % (h, L))
print("LIBRE x     :" + "".join(" %4d" % x for x in range(-210, 91, 15)))
