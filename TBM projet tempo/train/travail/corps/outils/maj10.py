# -*- coding: utf-8 -*-
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
r("    return np.vstack([F, np.array(R, F.dtype)]) if R else F\n\n\ndef fonderie(", "    F = np.vstack([F, np.array(R, F.dtype)]) if R else F; u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)\n\n\ndef fonderie(")
r("V, F = m0(f_, lo_, hi_, pas_); F = _ferme(V, F); return", "V, F = _ferme(*m0(f_, lo_, hi_, pas_)); return")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
