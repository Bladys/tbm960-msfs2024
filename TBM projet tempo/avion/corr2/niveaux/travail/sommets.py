import sys, pickle, numpy as np
R = pickle.load(open(sys.argv[1], 'rb'))
for q in [int(x) for x in sys.argv[2]]:
    A = {}
    for p in R[q]:
        a = A.setdefault(p['noeud'], [0, 0, 0]); a[0] += p['som']; a[1] += len(p['I']); a[2] += p['pos']
    s = np.array(list(A.values())).sum(0); print("LOD%d : %d pieces, %d sommets, %d triangles, %d positions" % (q, len(A), *s)); print("  ".join("%s %d/%d/%d" % (n, *a) for n, a in sorted(A.items(), key=lambda z: -z[1][0])[:int(sys.argv[3])]))
    at = {}
    for n, a in A.items(): z = at.setdefault(R["atlas"][n], [0, 0]); z[0] += a[0]; z[1] += a[1]
    print(at)
