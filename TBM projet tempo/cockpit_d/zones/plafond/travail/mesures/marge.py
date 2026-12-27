"""De combien mes collerettes et etiquettes de plafond depassent la garniture de `coque` (mm, vers la cabine). Negatif : noye, donc invisible ou en pointilles."""
import runpy, numpy as np, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("verif.py", run_name="__main__")
S = Q["S"]; REG = Q["E"]["REG"]; z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz", allow_pickle=True); C, NO = [], []
for f in z.files:
    if not f.endswith("_b_v"): continue
    i = f[:-4]; v = np.asarray(z[i + "_b_v"], float) * 25.4; q = np.asarray(z[i + "_b_q"], int)
    if len(q): t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); C.append(v[t]); NO += [int(i)] * len(t)
C = np.concatenate(C); NO = np.array(NO); g = np.random.default_rng(3)
for n in sorted(S):
    if not (n.startswith(("SUP_024", "SUP_025", "SUP_026", "SUP_027", "SUP_028", "SUP_029", "SUP_030", "SUP_033", "SUP_035", "SUP_OUV")) or n == "SUP_PANNEAU"): continue
    V, K = S[n]; M = np.asarray(REG[n][2], float); Z = M[:3, 2] / np.linalg.norm(M[:3, 2]); P3 = V[K]; N = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); A = np.linalg.norm(N, axis=1); w = N / np.maximum(A, 1e-9)[:, None]; k = (w @ Z > .8) & (A > .01)
    if not k.any(): continue
    P3, A = P3[k], A[k]; j = g.choice(len(P3), 500, p=A / A.sum()); P = np.einsum("nk,nkc->nc", g.dirichlet((1, 1, 1), 500), P3[j]); m = ((C.min(1) <= P.max(0) + 6) & (C.max(1) >= P.min(0) - 6)).all(1); D = C[m]; no = NO[m]
    if not len(D): print("%-20s pas de garniture a moins de 6 mm" % n); continue
    e1, e2 = D[:, 1] - D[:, 0], D[:, 2] - D[:, 0]; h = np.cross(Z, e2); d = (e1 * h).sum(1); ok = np.abs(d) > 1e-9; f = np.where(ok, 1 / np.where(ok, d, 1), 0); R = []; q_ = []
    for p in P:
        s = p - D[:, 0]; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ Z); t = f * (e2 * q).sum(1); c = np.nonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (np.abs(t) < 6))[0]
        if len(c): i = c[np.argmin(np.abs(t[c]))]; R.append(-t[i]); q_.append(no[i])      # surface en p + t Z : hauteur de la piece au-dessus = -t
    R = np.array(R)
    if len(R): print("%-20s garniture en face de %3d %% des points ; hauteur min %.2f, 5 %% %.2f, mediane %.2f, max %.2f mm ; noye %2.0f %% ; nappes %s" % (n, len(R) / 5, R.min(), np.percentile(R, 5), np.median(R), R.max(), 100 * (R < .05).mean(), sorted(set(q_))))
    else: print("%-20s aucune garniture en face" % n)
