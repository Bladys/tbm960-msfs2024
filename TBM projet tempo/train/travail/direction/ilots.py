import sys, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Z = np.load(sys.argv[1])
for n in sys.argv[2].split(","):
    V, F, m, noms = Z[n + "|V"], Z[n + "|F"], Z[n + "|m"], Z[n + "|noms"]; W, idx = np.unique(np.round(V, 5), axis=0, return_inverse=True); G = idx.ravel()[F]
    a = np.r_[G[:, 0], G[:, 1]]; b = np.r_[G[:, 1], G[:, 2]]; k, c = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(W),) * 2), directed=False); c = c[G[:, 0]]; L = []
    for i in range(k):
        s = c == i
        if s.any(): P = W[np.unique(G[s])]; L.append((int(s.sum()), sorted({str(noms[x]) for x in m[s]}), np.round(P.max(0) - P.min(0), 2).tolist()))
    L.sort(key=lambda x: -x[0]); print(n, len(F)); [print("   %5d  %-46s %s" % (x[0], ",".join(x[1])[:46], x[2])) for x in L[:int(sys.argv[3])]]
