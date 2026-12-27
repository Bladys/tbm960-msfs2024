"""caps_cm.py : bouts de tubes dont le disque de fermeture se voit (rayons partant du bord du disque vers l'exterieur, libres sur plus de 1,2 pouce)."""
import sys, pickle; sys.argv = ["atelier.py"]; import atelier as AT, numpy as np
X, K, N, noms = pickle.load(open(AT.T + "refonte/essais/cables_moteur/dessin.pkl", "rb")); D, E = AT.tout()
A = X[:, 0]; e1 = X[:, 1] - A; e2 = X[:, 2] - A; c = X.mean(1); ra = np.linalg.norm(X - c[:, None], axis=2).max(1)
def premier(o, d):
    g = np.linalg.norm(c - o, axis=1) < ra + 1.3; a, u, v = A[g], e1[g], e2[g]; h = np.cross(d, v); q = (u * h).sum(1); ok = np.abs(q) > 1e-10; f = np.where(ok, 1 / np.where(ok, q, 1), 0); s = o - a; U = f * (s * h).sum(1); w = np.cross(s, u); V = f * (w @ d); t = f * (v * w).sum(1); m = ok & (U >= 0) & (V >= 0) & (U + V <= 1) & (t > .012); return t[m].min() if m.any() else 9.0
mi = set(AT.MIENNES); R = []
for m in sorted(D):
    if m not in mi: continue
    for t in getattr(D[m], "tubes", []):
        if not t["bouts"] and t["bouts"] is not True: continue
        P = np.c_[t["P"][:, :2], -3.85 - t["P"][:, 2]]
        for i, j, k in ((0, 1, "debut"), (-1, -2, "fin")):
            n = P[i] - P[j]; n /= np.linalg.norm(n) + 1e-9; h = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); h /= np.linalg.norm(h); b = np.cross(n, h); r = float(t["r"][i]); L = 0; Z = []
            for a in range(8):
                e = np.cos(a * np.pi / 4) * h + np.sin(a * np.pi / 4) * b; o = P[i] + e * r * .85 + n * .012; Z.append(premier(o, (n + .6 * e) / np.linalg.norm(n + .6 * e)))
            L = sum(z > 1.2 for z in Z)
            if L >= 3: R.append((L, m, k, P[i], r, t["qui"][0][0] if t["qui"] else ""))
for L, m, k, p, r, q in sorted(R, key=lambda q: -q[0]): print("%d/8 %-22s %-5s (%.2f;%.2f;s %.2f) r %.3f  %s" % (L, m, k, *p, r, q))
print(len(R), "bouts a disque visible")
