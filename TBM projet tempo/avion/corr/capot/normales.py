import numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/capot/"
for k in ("avant", "apres"):
    d = np.load(D + "k_%s.npz" % k); p, n, m, o, noms = d["p"].astype(float), d["n"].astype(float), d["m"], d["o"], d["noms"]; f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(f, axis=1) / 2; f /= np.maximum(2 * ar, 1e-9)[:, None]
    q = (m == "capot_ext") & np.isin(noms[o], ("CAPOT_AV_SUP", "CAPOT_AV_INF", "PORTE_G", "PORTE_D", "BANDE_CENTRALE", "CAPOT_INF")); ca = np.clip((n * f[:, None]).sum(2), -1, 1); an = np.degrees(np.arccos(ca)).max(1); g = q & (an > 25)
    c = p.mean(1); print("==", k, "faces de peau dont une normale de coin s'ecarte de plus de 25 degres : %d, aire %.1f po2" % (g.sum(), ar[g].sum()))
    for a0, a1 in ((0, -15), (-15, -37), (-37, -73.5)): 
        z = g & (c[:, 2] < a0) & (c[:, 2] >= a1); print("   a %.0f a %.0f : %d faces, %.1f po2" % (a0, a1, z.sum(), ar[z].sum()), "; y %.1f a %.1f" % (c[z, 1].min(), c[z, 1].max()) if z.any() else "")
    # normale le long du creux, cote gauche
    for a in (-22., -30., -45., -62.9):
        z = q & (np.abs(p[..., 2] - a).min(1) < 1.6) & (c[:, 0] > 10) & (c[:, 1] > -16.5) & (c[:, 1] < -11); w = p[z].reshape(-1, 3); nn = n[z].reshape(-1, 3); i = np.lexsort((w[:, 1],)); el = np.degrees(np.arctan2(nn[:, 1], np.abs(nn[:, 0]))); print("   a %.1f elevation de la normale selon y :" % a, " ".join("%.1f:%.0f" % (w[j, 1], el[j]) for j in i[:: max(1, len(i) // 14)]))
