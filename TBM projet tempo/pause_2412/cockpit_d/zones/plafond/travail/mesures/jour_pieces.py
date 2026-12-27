"""Jours a travers mes propres pieces : pour chaque commande du plafond et des disjoncteurs, vues de pres sous plusieurs angles ; compte les pixels de fond dans la silhouette de la piece et rend une image des pires."""
import runpy, io, contextlib, numpy as np, math, sys
ARGS = sys.argv[1:]; sys.argv = ["verif.py"]; b = io.StringIO()
with contextlib.redirect_stdout(b): J = runpy.run_path("../travail/mesures/jour.py", run_name="j")
S, TR, CL = J["S"], J["TR"], J["CL"]; W, H = 420, 420
TR0, CL0, NO0 = TR, CL, np.cross(TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0])
def coupe_pres(o, f, z0=.2):
    """Triangles qui passent derriere l'oeil : coupes au plan proche (sinon une grande tole disparait)."""
    Z = (TR0 - o) @ f; dv = (Z > z0).all(1); x = np.nonzero((Z > z0).any(1) & ~dv)[0]; T, C, N = [], [], []
    for i in x:
        p, z = TR0[i], Z[i]; q = []
        for a in range(3):
            b = (a + 1) % 3
            if z[a] > z0: q.append(p[a])
            if (z[a] > z0) != (z[b] > z0): k = (z[a] - z0) / (z[a] - z[b]); q.append(p[a] + k * (p[b] - p[a]))
        for k in range(1, len(q) - 1): T.append([q[0], q[k], q[k + 1]]); C.append(CL0[i]); N.append(NO0[i])
    if not T: return TR0[dv], CL0[dv], NO0[dv]
    return np.concatenate([TR0[dv], np.array(T)]), np.concatenate([CL0[dv], np.array(C)]), np.concatenate([NO0[dv], np.array(N)])
def rendu(o, c, champ, nom=None):
    f = c - o; L = np.linalg.norm(f); f /= L; TR, CL, N = coupe_pres(o, f); d = np.cross(f, np.array([0, 0, 1.0]) if abs(f[2]) < .9 else np.array([1.0, 0, 0])); d /= np.linalg.norm(d); u = np.cross(d, f); k = W / 2 / math.tan(math.radians(champ / 2)); P = TR - o; X, Y, Z = P @ d, P @ u, P @ f; ok = (Z > .199).all(1)
    x, y = W / 2 + k * X / np.maximum(Z, .2), H / 2 - k * Y / np.maximum(Z, .2); x0, x1, y0, y1 = np.floor(x.min(1)), np.ceil(x.max(1)), np.floor(y.min(1)), np.ceil(y.max(1)); ok &= (x1 >= 0) & (x0 < W) & (y1 >= 0) & (y0 < H); ar = (x[:, 1] - x[:, 0]) * (y[:, 2] - y[:, 0]) - (y[:, 1] - y[:, 0]) * (x[:, 2] - x[:, 0]); de_face = ((TR[:, 0] - o) * N).sum(1) < 0; ok &= (np.abs(ar) > 1e-9) & de_face      # le jeu ne dessine pas le dos des faces
    B = np.full((H, W), 1e9); I = np.zeros((H, W, 3), np.uint8); I[:] = (255, 0, 255); N = N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; om = np.abs((N * f).sum(1)) * .6 + .4
    for i in np.nonzero(ok)[0]:
        a0, a1, b0, b1 = max(int(x0[i]), 0), min(int(x1[i]), W - 1), max(int(y0[i]), 0), min(int(y1[i]), H - 1); gx, gy = np.meshgrid(np.arange(a0, a1 + 1) + .5, np.arange(b0, b1 + 1) + .5); q = ((x[i, 1] - gx) * (y[i, 2] - gy) - (y[i, 1] - gy) * (x[i, 2] - gx)) / ar[i]; r = ((x[i, 2] - gx) * (y[i, 0] - gy) - (y[i, 2] - gy) * (x[i, 0] - gx)) / ar[i]; s = 1 - q - r; m = (q >= -1e-6) & (r >= -1e-6) & (s >= -1e-6)
        if not m.any(): continue
        zz = np.where(m, 1 / np.maximum(q / Z[i, 0] + r / Z[i, 1] + s / Z[i, 2], 1e-9), 1e9); D = B[b0:b1 + 1, a0:a1 + 1]; g = zz < D; D[g] = zz[g]; I[b0:b1 + 1, a0:a1 + 1][g] = np.clip(CL[i] * om[i], 0, 255).astype(np.uint8)
    n = int((B > 1e8).sum())
    if nom:
        from PIL import Image; Image.fromarray(I).save(J["OUT"] + nom)
    return n, I
if __name__ == "__main__":
    OE = {"pilote": np.array([11.4, 25.2, -135.0]), "copilote": np.array([-11.4, 25.2, -135.0])}; R_ = []; filtre = ARGS
    G = sorted({n.split("_FIXE")[0] for n in S if n.startswith(("SUP_", "DIS_", "DRO_")) and n not in ("SUP_PANNEAU", "DIS_PLAQUE", "DIS_BANDE", "DIS_COFFRET")}); vus = set()
    for n in G:
        if filtre and not any(n.startswith(f) for f in filtre): continue
        V = np.concatenate([S[k][0] for k in S if k == n or k.startswith(n + "_FIXE")]) / 25.4; c = (V.min(0) + V.max(0)) / 2; t = float(np.linalg.norm(V.max(0) - V.min(0)))
        for ou, o in OE.items():
            d = o - c; L = np.linalg.norm(d); o2 = c + d / L * min(L, max(6.0, 2.2 * t)); champ = 2 * math.degrees(math.atan(.62 * t / np.linalg.norm(o2 - c))); k, I = rendu(o2, c, champ); mm = t * 25.4 * 1.24 / W; R_.append((k * mm * mm, n, ou, k, mm)); 
            if k > 3:
                from PIL import Image; Image.fromarray(I).save(J["OUT"] + "jp_%s_%s.png" % (n, ou))
    for a, n, ou, k, mm in sorted(R_, reverse=True)[:60]:
        if k: print("%-22s %-9s %6d px  %7.2f mm2  (%.2f mm par px)" % (n, ou, k, a, mm))
    print(len(R_), "vues")
