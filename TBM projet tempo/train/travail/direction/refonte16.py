"""refonte16 : une piece moulee dont la reduction laisse un trou est refaite avec deux triangles de moins, jusqu'a etre fermee."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r('''def moule(f, lo, hi, nom, triangles, fin="train_blanc", pas=.045, zones=(), vif=.035, M=None):
    """fonte.coule avec des aretes nettes ; champ decrit dans T (ou dans le repere de M)."""
''', '''def _fermee(o):
    """Vrai si chaque arete du maillage appartient a deux faces exactement."""
    F = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", F); F = F.reshape(-1, 3); e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); return bool((np.unique(e, axis=0, return_counts=True)[1] == 2).all())


def moule(f, lo, hi, nom, triangles, fin="train_blanc", pas=.045, zones=(), vif=.035, M=None):
    """fonte.coule avec des aretes nettes ; champ decrit dans T (ou dans le repere de M). Si la reduction du maillage perd une face, elle est refaite avec deux triangles de moins."""
''')
r('''        return _plats(coule(f, lo, hi, nom, triangles, fin, K.T2H if M is None else M, pas, zones=zones, vif=vif), f, K.T2H if M is None else M)
''', '''        for k in range(6):
            o = coule(f, lo, hi, nom, triangles - 2 * k, fin, K.T2H if M is None else M, pas, zones=zones, vif=vif)
            if _fermee(o):
                break
            if k < 5:
                jette(o)
        return _plats(o, f, K.T2H if M is None else M)
''')
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
