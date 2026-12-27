# -*- coding: utf-8 -*-
"""Embase de la nervure arrondie et montee au niveau du bout haut [C] ; triangles en aiguille : normales reprises de la face voisine (traits sombres pres des trous)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''prisme([(1.2, -.48), (1.98, -.48), (2.17, -.22), (2.17, .22), (1.98, .48), (1.2, .48)], PXZ, 15.90, 18.42, .06), r=.10)''',
  '''prisme([(1.2, -.50), (1.98, -.50), (2.20, -.20), (2.20, .20), (1.98, .50), (1.2, .50)], PXZ, 15.90, 18.52, .13), r=.12)''')
r('''    w = A[f] * ang; tri = np.argsort(v, kind="stable"); vt = v[tri]; c = math.cos(math.radians(angle))
''', '''    w = A[f] * ang; tri = np.argsort(v, kind="stable"); vt = v[tri]; c = math.cos(math.radians(angle))
    # triangles en aiguille dont un coin a pris la normale d'une paroi voisine : normales de la face qui partage leur grand cote
    F = v.reshape(-1, 3); g = G / np.maximum(A, 1e-18)[:, None]; L = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2); h = A / L.max(1); bord = {(F[i, k], F[i, (k + 1) % 3]): (i, k) for i in range(len(F)) for k in range(3)}
    faux = np.nonzero((h < .02 * IN) & (L.max(1) > 12 * h) & ((N.reshape(-1, 3, 3) * g[:, None]).sum(2).min(1) < .7))[0]
    for i in faux[np.argsort(-h[faux])]:
        k = int(L[i].argmax()); j = bord.get((F[i, (k + 1) % 3], F[i, k]))
        if j and g[i] @ g[j[0]] > .7:
            na, nb = N[3 * j[0] + (j[1] + 1) % 3], N[3 * j[0] + j[1]]; N[3 * i + k], N[3 * i + (k + 1) % 3], N[3 * i + (k + 2) % 3] = na, nb, na + nb
        else: N[3 * i:3 * i + 3] = g[i]
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
