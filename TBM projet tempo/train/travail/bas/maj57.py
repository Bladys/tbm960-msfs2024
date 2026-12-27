p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
# coque fermee garantie : grille decalee d'une fraction de maille si une face d'aire nulle a ete perdue
r("def _coque(V, F):", '''def _maille(m, g, lo, hi, pas):
    """Maillage ferme du champ g : si la grille tombe mal et qu'une face d'aire nulle s'est perdue, elle est decalee d'une fraction de maille."""
    for k in range(6):
        V, F = m(g, np.asarray(lo, float) - .29 * k * pas, hi, pas); E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
        if (np.unique(E[:, 0] * (F.max() + 1) + E[:, 1], return_counts=True)[1] == 2).all(): break
    return V, F


def _coque(V, F):''')
r("if biais is None: v, t = m0(g, lo, hi, pas)", "if biais is None: v, t = _maille(m0, g, lo, hi, pas)")
r("v, t = m0(lambda Q, g=g: g(Q @ S.T), q.min(0), q.max(0), pas)", "v, t = _maille(m0, lambda Q, g=g: g(Q @ S.T), q.min(0), q.max(0), pas)")
# cordons du genou : section triangulaire, la face cachee contre l'axe disparait
r("j = revx([(xo, .43), (xo, qo), (xr, qr), (xr, .43)][::c], YG, ZG, 24", "j = revx([(xo, .43), (xo, qo), (xr, qr)][::c], YG, ZG, 24")
r("3240 if haut else 3280)]", "3220 if haut else 3190)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
