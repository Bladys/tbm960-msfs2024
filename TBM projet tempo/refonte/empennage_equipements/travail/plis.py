"""python plis.py <npz> : sommets ou deux coins presque paralleles a leurs faces portent des normales differentes (pli de reflet)"""
import numpy as np, sys
Z = np.load(sys.argv[1]); P, N, K = Z["P"].astype(float), Z["N"].astype(float), Z["K"]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(n, axis=1); n /= A[:, None] + 1e-20
for i, m in enumerate(Z["noms"]):
    s = str(m).split("|")
    if s[1] != "Q" or not s[0].startswith(sys.argv[2] if len(sys.argv) > 2 else "QUEUE"): continue
    k = np.nonzero(K == i)[0]; X = P[k].reshape(-1, 3); M = N[k].reshape(-1, 3); G = np.repeat(n[k], 3, 0); a = np.repeat(A[k], 3); q = {}
    for j, x in enumerate(np.round(X, 3).tolist()): q.setdefault(tuple(x), []).append(j)
    R = []
    for x, L in q.items():
        for u in range(len(L)):
            for v in range(u):
                b, c = L[u], L[v]
                if a[b] > .02 and a[c] > .02 and G[b] @ G[c] > .966 and M[b] @ M[c] < .9995: R.append((round(float(np.degrees(np.arccos(min(1, M[b] @ M[c])))), 1), np.round(x, 1).tolist()))
    R.sort(key=lambda r: -r[0])
    if R: print(s[0], len(R), R[:6])
