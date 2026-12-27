# -*- coding: utf-8 -*-
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()
i = s.index("def _ferme(F):"); j = s.index("def fonderie(")
s = s[:i] + '''def _ferme(V, F):
    """fonte.maille retire les facettes nulles, ce qui fend la coque : soude les deux levres de chaque fente, puis rebouche ce qui reste."""
    def bord(F):
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); m = len(V); return E[~np.isin(E[:, 0] * m + E[:, 1], E[:, 1] * m + E[:, 0])]
    L = bord(F)
    if len(L):
        B = np.unique(L); d = np.linalg.norm(V[B][:, None] - V[B][None], axis=2); k = np.arange(len(V)); k[B] = B[(d < 1e-3).argmax(1)]; F = k[k][F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    suite = {int(q): int(p) for p, q in bord(F)}; R = []
    while suite:
        a, p = suite.popitem(); B = [a]
        while p is not None and p != a: B.append(p); p = suite.pop(p, None)
        R += [(B[0], B[n], B[n + 1]) for n in range(1, len(B) - 1)]
    return np.vstack([F, np.array(R, F.dtype)]) if R else F


''' + s[j:]
a = "V, F = m0(f_, lo_, hi_, pas_); F = _ferme(F); return"; assert s.count(a) == 1; s = s.replace(a, "V, F = m0(f_, lo_, hi_, pas_); F = _ferme(V, F); return")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
G = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/outils/construire_dev.py"; t = io.open(G, encoding="utf-8").read()
# la memoire garde V affine et F deja referme
print(t.count('if etat.get("lu"): return V'))
