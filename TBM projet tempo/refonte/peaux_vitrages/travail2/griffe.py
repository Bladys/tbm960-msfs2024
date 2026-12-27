import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
from PIL import Image
t = np.arange(-182, -136, .1); s = np.linspace(0, 5, 251); A, B = np.meshgrid(t, s, indexing="ij"); P = K.nappe(A, B); N = K.normale(A, B)
an = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))
kt = an(N[1:], N[:-1]) / np.linalg.norm(P[1:] - P[:-1], axis=2)
ks = an(N[:, 1:], N[:, :-1]) / np.maximum(np.linalg.norm(P[:, 1:] - P[:, :-1], axis=2), .004)
d2 = np.linalg.norm(N[2:] - 2 * N[1:-1] + N[:-2], axis=2)
print("kt p99 %.2f max %.2f a %s" % (np.percentile(kt, 99), kt.max(), P[np.unravel_index(kt.argmax(), kt.shape)]))
i = np.argsort(-d2.ravel())[:4000]; vu = []
for k in i:
    a, b = np.unravel_index(k, d2.shape)
    if all(abs(a - c) + abs(b - d) > 25 for c, d in vu): vu.append((a, b)); print("t %.1f s %.2f P %s d2 %.4f ks %.1f" % (t[a + 1], s[b], np.round(P[a + 1, b], 2), d2[a, b], ks[a, min(b, 249)]))
    if len(vu) > 10: break
im = np.clip(ks / 40, 0, 1)
Image.fromarray((im.T[::-1] * 255).astype(np.uint8)).resize((1380, 500)).save(sys.argv[2] + "_ks.png")
Image.fromarray((np.clip(d2 / .003, 0, 1).T[::-1] * 255).astype(np.uint8)).resize((1380, 500)).save(sys.argv[2] + "_d2.png")
# zebre vu de cote : reflexion, oeil a 60 po dehors
oeil = np.array([60, 0, -150.]); V = P - oeil; V /= np.linalg.norm(V, axis=2, keepdims=True); R = V - 2 * (V * N).sum(2, keepdims=True) * N; el = np.arctan2(R[..., 1], np.hypot(R[..., 0], R[..., 2])); z = (np.sin(el * 14 * 2 * np.pi / 1.6) > 0)
Image.fromarray((z.T[::-1] * 200 + 30).astype(np.uint8)).resize((1380, 500)).save(sys.argv[2] + "_z.png")
V, W = K._sections(np.array([-160., -163, -165.4, -168, -171])); np.set_printoptions(precision=2, suppress=True)
for v, w in zip(V, W): print(v.reshape(-1).round(2)[:18].reshape(6, 3).tolist(), w)
np.savez(sys.argv[2] + ".npz", t=t, s=s, P=P, N=N)
