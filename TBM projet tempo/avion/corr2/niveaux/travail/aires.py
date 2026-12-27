import sys, pickle, numpy as np
R = pickle.load(open(sys.argv[1], 'rb')); IN = .0254
for q in [int(x) for x in sys.argv[2]]:
    A = {}
    for p in R[q]:
        a = p['P'].reshape(-1, 3, 3); A[p['noeud']] = A.get(p['noeud'], 0) + .5 * np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1).sum() / IN ** 2
    L = sorted(((v - A.get(n, 0), v, A.get(n, 0), n, R["os"][n], R["atlas"][n]) for n, v in R["vis"].items() if not n.startswith(('GPU_CABLE', 'ETIQ'))), key=lambda z: -z[0])
    print("LOD%d : aire visible perdue" % q); print("\n".join("   %6.0f sur %6.0f  %-28s %-14s %s" % (x[0], x[1], x[3], x[4], x[5]) for x in L[:int(sys.argv[3])]))
