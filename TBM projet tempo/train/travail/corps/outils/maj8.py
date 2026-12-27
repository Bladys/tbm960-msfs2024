# -*- coding: utf-8 -*-
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()
i = s.index("class _Passe:"); j = s.index("def galbe(")
s = s[:i] + '''def _ferme(F):
    """Rebouche les fentes que laissent les facettes nulles retirees par fonte.maille : la coque doit rester fermee."""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); m = int(F.max()) + 1; L = E[~np.isin(E[:, 0] * m + E[:, 1], E[:, 1] * m + E[:, 0])]; suite = {int(q): int(p) for p, q in L}; R = []
    while suite:
        a, p = suite.popitem(); B = [a]
        while p is not None and p != a: B.append(p); p = suite.pop(p, None)
        R += [(B[0], B[k], B[k + 1]) for k in range(1, len(B) - 1)]
    return np.vstack([F, np.array(R, F.dtype)]) if R else F


def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", pas=.05, zones=(), vif=.035):
    """Comme fonte.coule, avec des aretes usinees nettes et une coque sans fente."""
    m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        V, F = m0(f_, lo_, hi_, pas_); F = _ferme(F); return _aretes(f_, V, F, pas_), F
    fd.maille = m1
    try:
        return coule(f, lo, hi, nom, triangles, fin, K.T2H, pas, zones=zones, vif=vif)
    finally:
        fd.maille = m0


''' + s[j:]
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
G = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils/construire_dev.py"; t = io.open(G, encoding="utf-8").read()
a = 's[s.index("def _aretes"):s.index("def fonderie")]'; assert t.count(a) == 1
io.open(G, "w", encoding="utf-8", newline="\n").write(t.replace(a, 's[s.index("def _aretes"):s.index("def _ferme")]'))
