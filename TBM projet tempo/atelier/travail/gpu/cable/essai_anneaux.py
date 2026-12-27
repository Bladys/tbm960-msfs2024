import sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]; os.environ.setdefault("FAMILLE", "gpu")
import chemin, file_attente, numpy as np, math
import pieces_gpu_cable as P, mouvement as K
ET = (.2, .3, .4, .5, .6, .7, .8, 1.0); ec = lambda s: P.ecart(s, P.L_TOT)
ab = P.abscisses(2.3, P.L_TOT - 1.2, P.FRETTES); ab = ab[ab > P.S_J]
def rings(F): return P.anneaux(P.SOL, P.S_J, P.L_TOT + 1.0, 17.5, 5.0, etats=(.3, .55, .8, 1.0), forces=[s + k * P.L_TIRET / 2 for s in F for k in (-1, 1)] + P.FRETTES[8:])
def lifts(S):
    H = []
    for co, pa in zip((1, -1), P.RANGS):
        V = P.brin(P.SOL, S, co, ec)[1]; h = []
        for s in ab:
            p = P.tirets(V, S, pa, [s], etats=ET); q = p.v.reshape(-1, 4, 3); i = int(np.clip(np.searchsorted(S, s, side="right") - 1, 0, len(S) - 2)); m = []
            for z, j in zip(q, pa): a = V[i, j]; n = np.cross(V[i + 1, (j + 1) % 6] - V[i, j], V[i + 1, j] - V[i, (j + 1) % 6]); n /= np.linalg.norm(n); m.append(abs((z.mean(0) - (V[i, j] + V[i, (j + 1) % 6] + V[i + 1, j] + V[i + 1, (j + 1) % 6]) / 4) @ n))
            h.append(max(m))
        H.append(h)
    return np.array(H).max(0)
S0 = rings([]); print("sans rien de force :", len(S0), "anneaux"); h0 = lifts(S0); print(" ".join("%.1f:%.3f" % (s - P.S_J, h) for s, h in zip(ab, h0)))
act = [s for s in ab if s > P.S_J + 21]; S1 = rings(act); h1 = lifts(S1); print("actuel :", len(S1), "anneaux"); print(" ".join("%.1f:%.3f" % (s - P.S_J, h) for s, h in zip(ab, h1)))
tout = rings(ab); h2 = lifts(tout); print("tout force :", len(tout), "anneaux"); print(" ".join("%.1f:%.3f" % (s - P.S_J, h) for s, h in zip(ab, h2)))
F = list(ab); S, h = tout, h2
while len(S) > 51:
    best = None
    for s in F:
        G_ = [x for x in F if x != s]; S_ = rings(G_); h_ = lifts(S_); c = (np.maximum(h_ - .015, 0) ** 2).sum() / max(len(S) - len(S_), .3)
        if best is None or c < best[0]: best = (c, s, G_, S_, h_)
    F, S, h = best[2:]; print("sans %.1f -> %d anneaux, plus grand decollement %.3f, moyenne %.3f" % (best[1] - P.S_J, len(S), h.max(), h.mean()), flush=True)
print("garde :", [round(float(s - P.S_J), 1) for s in F]); print(" ".join("%.1f:%.3f" % (s - P.S_J, x) for s, x in zip(ab, h)))
