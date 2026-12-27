"""Part de chaque commande visible depuis l'oeil du pilote et du copilote : cachee par `coque` (nappes) ou par mes propres pieces."""
import runpy, numpy as np, sys, io, contextlib
ARGS = [x for x in sys.argv[1:] if x != "dessous"]; DESSOUS = "dessous" in sys.argv; b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S, M = Q["S"], Q["M"]
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz", allow_pickle=True); V_, T_, ori, n0 = [], [], [], 0
for f in z.files:
    if not f.endswith("_b_v"): continue
    i = f[:-4]; v = np.asarray(z[i + "_b_v"], float); q = np.asarray(z[i + "_b_q"], int)
    if not len(q): continue
    t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; V_.append(v); T_.append(t + n0); ori += [int(i)] * len(t); n0 += len(v)
CO = (np.vstack(V_) * 25.4)[np.vstack(T_)]; ori = np.array(ori)
noms = list(S); ME = np.concatenate([V[K] for V, K in S.values()]); qui = np.concatenate([[k] * len(S[n][1]) for k, n in enumerate(noms)])
def coupe(o, P, TR, marge=.4):                            # rayons o -> P (n,3) ; triangles (m,3,3) : premier triangle qui coupe avant P - marge mm
    R = np.full(len(P), -1); D = P - o; L = np.linalg.norm(D, axis=1); D = D / L[:, None]; a = TR[:, 0]; e1 = TR[:, 1] - a; e2 = TR[:, 2] - a; s = o - a; q = np.cross(s, e1)
    for i in range(len(P)):
        h = np.cross(D[i], e2); d = (e1 * h).sum(1); ok = np.abs(d) > 1e-9; f = np.where(ok, 1 / np.where(ok, d, 1), 0); u = f * (s * h).sum(1); v = f * (q @ D[i]); t = f * (e2 * q).sum(1); k = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 5) & (t < L[i] - marge)
        if k.any(): j = np.nonzero(k)[0]; R[i] = j[np.argmin(t[j])]
    return R
g = np.random.default_rng(1); OEIL = {"pilote": (11.4, 25.2, -135.0), "copilote": (-11.4, 25.2, -135.0)}
L_ = ARGS or [n for n in noms if n in M or n.startswith(("SUP_02", "SUP_03", "DRO")) and not n.endswith("_VIS")]; L_ = [n for n in L_ if not (n.startswith("DIS_") and int(n.split("_")[1]) > 8)]
for n in L_:
    V, K = S[n]; P3 = V[K]; N = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); A = np.linalg.norm(N, axis=1); w = N / np.maximum(A, 1e-9)[:, None]; r = []
    OE = dict(OEIL)
    if DESSOUS: c_ = (V.min(0) + V.max(0)) / 50.8; OE = {"dessous": tuple(c_ - np.array([0, 14.0, 0])), "dessous av": tuple(c_ + np.array([0, -10.0, 9.0]))}
    for e, o in OE.items():
        o = np.array(o) * 25.4; vu = ((o - P3.mean(1)) * w).sum(1) > 0; pa = np.where(vu, A * np.abs(((o - P3.mean(1)) / np.linalg.norm(o - P3.mean(1), axis=1)[:, None] * w).sum(1)), 0)
        if pa.sum() <= 0: r.append("%s : rien de face" % e); continue
        k = g.choice(len(K), 80, p=pa / pa.sum()); B = g.dirichlet((1, 1, 1), 80); P = np.einsum("nk,nkc->nc", B, P3[k]); c = coupe(o, P, CO); m = coupe(o, P, ME, .05); m[(c >= 0)] = -1; nc, cn = np.unique(ori[c[c >= 0]], return_counts=True); nm, cm = np.unique(qui[m[m >= 0]], return_counts=True); vis = float(((c < 0) & (m < 0)).mean()); r.append("%s vu %3.0f %%  coque %s  moi %s" % (e, 100 * vis, {int(a): int(b_ * 1.25) for a, b_ in zip(nc, cn)}, {noms[a]: int(b_ * 1.25) for a, b_ in sorted(zip(nm, cm), key=lambda q: -q[1])[:3]}))
    print("%-18s %s" % (n, " | ".join(r)))
