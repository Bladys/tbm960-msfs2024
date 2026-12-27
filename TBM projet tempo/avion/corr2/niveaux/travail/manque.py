import sys, pickle, numpy as np
A = pickle.load(open('n1.pkl', 'rb')); B = pickle.load(open(sys.argv[1], 'rb')); IN = .0254
for q in (3, 4):
    ici = {p['noeud'] for p in B[q]}; C = {}
    for p in A[1]: C.setdefault(p['noeud'], []).append(p['P'])
    print("LOD%d pieces absentes, exterieur arriere droit ou proches de la tole" % q)
    for n, P in sorted(C.items()):
        P = np.concatenate(P) / IN; c = (P.min(0) + P.max(0)) / 2; d = P.max(0) - P.min(0)
        if n not in ici and A['atlas'][n] not in 'CVLI' and np.linalg.norm(d) > 4 and A['aire0'][n] > 12: print("   %-28s centre %s taille %s aire %.0f" % (n, np.round(c, 0).astype(int), np.round(d, 1), A['aire0'][n]))
