from plis_rouleau import *
Q, T = ks(C.ALTERNATIF, ang=lambda p: 12.0 if p[1] > 23.6 else 24.0); t = norme(np.diff(Q, axis=0)); p = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1))); print("alternatif", len(C.ALTERNATIF), "points ->", len(Q), "anneaux")
print("  h mm", np.round(Q[1:-1, 1] * 25.4).astype(int).tolist()); print("  plis", np.round(p, 1).tolist()); print("  pas mm", np.round(np.linalg.norm(np.diff(Q, axis=0), axis=1) * 25.4).astype(int).tolist())
P = C.ALTERNATIF; l = np.linalg.norm(np.diff(P, axis=0), axis=1) * 25.4; print("points mm", l.min().round(1), l.max().round(1), "virage total", np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))).sum().round())
B = G.BAC_G; print("bac gauche", B, "bac", G.BAC)
