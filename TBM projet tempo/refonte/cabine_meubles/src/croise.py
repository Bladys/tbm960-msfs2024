import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(os.path.dirname(os.path.dirname(ICI)), "avion", "src", "fuselage"); sys.path[:0] = [os.path.join(ICI, "v2"), ICI, SF]
import numpy as np
import pieces_fus_cabine_meubles as M
def croise(L):
    S = [(k, i, c[i], c[(i + 1) % len(c)]) for k, c in enumerate(L) for i in range(len(c))]
    for a in range(len(S)):
        for b in range(a + 1, len(S)):
            p, q, r, s = S[a][2], S[a][3], S[b][2], S[b][3]; d = lambda u, v, w: (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
            if d(p, q, r) * d(p, q, s) < -1e-12 and d(r, s, p) * d(r, s, q) < -1e-12: print("croise", S[a][:2], np.round(p, 3), np.round(q, 3), "|", S[b][:2], np.round(r, 3), np.round(s, 3))
v0 = M.maille
def maille(C, trous=(), pts=()):
    try: return v0(C, trous, pts)
    except AssertionError:
        print("---- contour", len(C), [len(t) for t in trous]); croise([np.asarray(C, float)] + [np.asarray(t, float) for t in trous]); return [(0, 1, 2)]
M.maille = maille
for n in (sys.argv[-1].split(",") if sys.argv[-1] != "tout" else ("doublure", "plinthe", "creux", "accoudoirs", "tablettes", "porte_gobelets", "prises", "pochette", "carte", "panneau_table", "table", "meuble", "ecran", "sol", "rails", "bords", "soute", "filet")):
    print("==", n)
    try: getattr(M, n)()
    except Exception as e: import traceback; traceback.print_exc()
