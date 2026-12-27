import sys, os
sys.dont_write_bytecode = True
R = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); SF = os.path.join(R, "avion", "src", "fuselage"); os.environ["PP_CACHE"] = "1"
for p in (os.path.join(R, "avion", "src"), SF): sys.path.insert(0, p)
import numpy as np, pieces_fus_porte_pilote as M
M.trous_(); f = M.f_haut; C = M.C
for iv, W in enumerate(M._REP["voyants"]):
    o = W[:3, 3]; V, F = C.maille(f, tuple(o - .9), tuple(o + .9), .075); L = M.vives(f, 1); V2, m = M.accroche(V, L, .9 * .075); q0, q = (V - o) @ W[:3, :3], (V2 - o) @ W[:3, :3]; h = np.hypot(q[:, 0], q[:, 1]); dv = np.linalg.norm(V2 - V, axis=1); r = M.VO_P[1]
    k = np.nonzero((np.abs(np.hypot(q0[:, 0], q0[:, 1]) - r) < .10) & (np.abs(h - r) > .02) & (q[:, 2] > -.12) & m)[0]; print("voyant", iv, "sommets cales pres du bord mais ailleurs que sur lui :", len(k))
    for i in k[:6]:
        a = [(j, round(float(np.linalg.norm(M.accroche(V[i:i + 1], [L[j]], .9 * .075)[0] - V[i])), 3)) for j in range(len(L)) if M.accroche(V[i:i + 1], [L[j]], .9 * .075)[1][0]]; print("   ", q0[i].round(3), "->", q[i].round(3), "aretes", a, "sur", len(L))
    k = np.nonzero((np.abs(np.hypot(q0[:, 0], q0[:, 1]) - r) < .06) & ~m & (np.abs(q0[:, 2]) < .2) & (np.abs(f(V, 1)) < .05))[0]; print("    sommets du bord non cales :", len(k), [q0[i].round(3).tolist() for i in k[:5]])
print([i for i, l in enumerate(L)], "indices des voyants dans TROUS_HAUT", len(M.TROUS_HAUT))
print("---- detail")
W = M._REP["voyants"][2]; o = W[:3, 3]; g = M.TROUS_HAUT[-1]; nu = lambda P: f(P, 1)
for q in ([0.232, 0.295, -0.057], [0.22, 0.375, -0.051], [0.264, 0.337, -0.047]):
    P = (o + W[:3, :3] @ np.array(q))[None]; print(q, "f %.3f nu %.3f g %.3f" % (f(P)[0], nu(P)[0], g(P)[0])); Q = P.copy()
    for i in range(14):
        a, b, A, B = nu(Q), g(Q), C.gradient(nu, Q), C.gradient(g, Q); aa, bb, ab = (A * A).sum(1), (B * B).sum(1), (A * B).sum(1); D = np.maximum(aa * bb - ab * ab, 1e-2 * aa * bb + 1e-12); s = np.clip(((a * bb - b * ab) / D)[:, None] * A + ((b * aa - a * ab) / D)[:, None] * B, -.04, .04); Q = Q - s
        if i % 2: print("     tour", i, "f %.4f g %.4f" % (nu(Q)[0], g(Q)[0]), "deplace %.3f" % np.linalg.norm(Q - P), ((Q - o) @ W[:3, :3])[0].round(3), "grad f", (A[0] @ W[:3, :3]).round(2), "g", (B[0] @ W[:3, :3]).round(2))
