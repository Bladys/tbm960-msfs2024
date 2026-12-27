import numpy as np, sys
Z = np.load(sys.argv[1]); P, N, K = Z["P"].astype(float), Z["N"].astype(float), Z["K"]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(n, axis=1); n /= A[:, None] + 1e-20
for i, m in enumerate(Z["noms"]):
    s = str(m).split("|")
    if s[1] != "Q" or s[0] not in sys.argv[2:]: continue
    k = np.nonzero(K == i)[0]; X = P[k].reshape(-1, 3); M = N[k].reshape(-1, 3); G = np.repeat(n[k], 3, 0); a = np.repeat(A[k], 3); q = {}
    for j, x in enumerate(np.round(X, 3).tolist()): q.setdefault(tuple(x), []).append(j)
    R = {}
    for x, L in q.items():
        for u in range(len(L)):
            for v in range(u):
                b, c = L[u], L[v]
                if min(a[b],a[c]) > .02 and G[b] @ G[c] > .966 and M[b] @ M[c] < .9995:
                    e = float(np.degrees(np.arccos(min(1, M[b] @ M[c])))); o = R.get(x)
                    if o is None or e > o[0]: R[x] = (round(e,1), np.round(M[b],2).tolist(), np.round(M[c],2).tolist(), round(float(np.degrees(np.arccos(min(1,G[b]@G[c])))),1), np.round(G[b],2).tolist(), round(max(a[b],a[c]),2))
    T = sorted(R.items(), key=lambda r: -r[1][0]); print(s[0], len(T)); [print("  ", np.round(x,2).tolist(), r) for x, r in T[::max(1,len(T)//22)]]
