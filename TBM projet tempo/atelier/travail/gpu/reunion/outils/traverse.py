"""jours : rayons qui traversent tout le chariot sans rien toucher, vus de cote, de face et de dessus. bl traverse.py ENSEMBLE SORTIE [pas=.04]"""
import bpy, sys, numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=") for a in A[2:]); p = float(O.get("pas", .04)); bpy.ops.wm.open_mainfile(filepath=A[0]); dg = bpy.context.evaluated_depsgraph_get(); I = .0254; sc = bpy.context.scene
B = lambda x, y, a: Vector((x * I, -a * I, y * I))
V = {"cote": (np.arange(2, -84, -p), np.arange(63, 12, -p), lambda u, v: (B(60, v, u), Vector((-1, 0, 0)))),
     "face": (np.arange(18, -18, -p), np.arange(63, 12, -p), lambda u, v: (B(u, v, 40), Vector((0, 1, 0)))),
     "dessus": (np.arange(2, -84, -p), np.arange(18, -18, -p), lambda u, v: (B(v, 90, u), Vector((0, 0, -1))))}
for n, (U, W, f) in V.items():
    im = np.zeros((len(W), len(U)), np.uint8)
    for j, v in enumerate(W):
        for i, u in enumerate(U):
            o, d = f(u, v); im[j, i] = 0 if sc.ray_cast(dg, o, d, distance=200 * I)[0] else 255
    np.save(A[1] + "/jour_%s.npy" % n, im)
    # taches fermees : pas reliees au bord de l'image
    vu = np.zeros(im.shape, bool); H, L = im.shape; T = []
    for j0, i0 in zip(*np.nonzero(im)):
        if vu[j0, i0]: continue
        pile = [(j0, i0)]; vu[j0, i0] = True; pts = []; bord = False
        while pile:
            j, i = pile.pop(); pts.append((j, i))
            for dj in (-1, 0, 1):
                for di in (-1, 0, 1):
                    J, K = j + dj, i + di
                    if not (0 <= J < H and 0 <= K < L): bord = True
                    elif im[J, K] and not vu[J, K]: vu[J, K] = True; pile.append((J, K))
        if not bord: P = np.array(pts); T.append((len(pts) * p * p, U[P[:, 1].min()], U[P[:, 1].max()], W[P[:, 0].min()], W[P[:, 0].max()]))
    for t in sorted(T, reverse=True)[:30]: print("JOUR %-7s aire %.3f in2  horizontal %.2f a %.2f  vertical %.2f a %.2f" % ((n,) + t))
    print("JOUR %s total %d taches fermees" % (n, len(T)))
