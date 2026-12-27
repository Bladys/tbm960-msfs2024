# -*- coding: utf-8 -*-
"""Contours arrondis pour le mastic creme : un point milieu sur courbe cubique entre deux sections."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=open(F,encoding="utf-8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r('''def cordon(c):
''','''def milieux(L, k=99):
    """Ajoute entre deux lignes voisines d'un tableau (abscisse, valeurs) le point milieu d'une courbe cubique, sur les k premiers intervalles : contour arrondi au lieu d'une ligne brisee."""
    L = np.array(L, float); D = np.gradient(L, L[:, 0], axis=0); M = (L[1:] + L[:-1]) / 2 + (D[:-1] - D[1:]) * np.diff(L[:, 0])[:, None] / 8
    L = np.vstack([L, M[:k]]); return L[np.argsort(L[:, 0])]


def cordon(c):
''')
r('''    for n, (a, w) in enumerate(zip(A, l)):
        u0, r = (float(np.interp(a, R, [q[k] for q in g])) for k in (0, 1)); m, w1 = .012 * (-1) ** n * (w > .1), max(w * .45, .052); f =''','''    for a, w, m in milieux([(a, w, .012 * (-1) ** n * (w > .1)) for n, (a, w) in enumerate(zip(A, l))], 9):
        u0, r = (float(np.interp(a, R, [q[k] for q in g])) for k in (0, 1)); w1 = max(w * .45, .052); f =''')
r("(d0 + .42 * (d1 - d0), .013 + .006 * (n % 2))","(d0 + .42 * (d1 - d0), h)")
r("for n, (a, d1, d0) in enumerate(T)]","for a, d1, d0, h in milieux([(*q, .013 + .006 * (n % 2)) for n, q in enumerate(T)])]")
open(F,"w",encoding="utf-8",newline="\n").write(s); print(len(s))
