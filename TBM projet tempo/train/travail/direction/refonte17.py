"""refonte17 : le trou vient de la grille (maille brute) ; la grille est decalee jusqu'a obtenir un maillage ferme, au lieu de rejouer la reduction."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r('''def _fermee(o):
    """Vrai si chaque arete du maillage appartient a deux faces exactement."""
    F = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return bool((np.unique(e, axis=0, return_counts=True)[1] == 2).all())
''', '''def _ferme(F):
    """Vrai si chaque arete des triangles F appartient a deux faces exactement."""
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return bool((np.unique(e, axis=0, return_counts=True)[1] == 2).all())
''')
r('''Si la reduction du maillage perd une face, elle est refaite avec deux triangles de moins."""''', '''Si la grille laisse un trou, elle est decalee et le maillage refait."""''')
r('''        for k in range(6):
            o = coule(f, lo, hi, nom, triangles - 2 * k, fin, K.T2H if M is None else M, pas, zones=zones, vif=vif)
            if _fermee(o):
                break
            if k < 5:
                jette(o)
        return _plats(o, f, K.T2H if M is None else M)
''', '''        return _plats(coule(f, lo, hi, nom, triangles, fin, K.T2H if M is None else M, pas, zones=zones, vif=vif), f, K.T2H if M is None else M)
''')
r('''        V, F = brute(f_, lo_, hi_, pas_); return _aretes(f_, V, F, pas_), F
''', '''        for k in range(6):
            V, F = brute(f_, tuple(a - .31 * k * pas_ for a in lo_), hi_, pas_)
            if _ferme(F):
                break
        return _aretes(f_, V, F, pas_), F
''')
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
