# -*- coding: utf-8 -*-
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/portes/src/fuselage/"
def rem(f, L):
    s = open(f, "rb").read().decode("utf-8"); crlf = "\r\n" in s
    for a, b in L:
        if crlf: a, b = a.replace("\n", "\r\n"), b.replace("\n", "\r\n")
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(f, "wb").write(s.encode("utf-8")); print("ok", f.split("/")[-1], len(L), "crlf" if crlf else "lf")
rem(D + "pieces_fus_porte_pilote.py", [
 ("garde celle dont le milieu est le plus pres de la surface f = 0\"\"\"", "garde celle qui reste le plus pres de la surface f = 0, jugee en trois points : au milieu seul, une diagonale qui traverse la peau de .2 in autour de la glace tombe juste sur l'autre face et passe pour bonne (encoche au bord haut de la glace)\"\"\""),
 ("    F_ = F_.copy(); tot = 0\n    for _ in range(tours):\n        E = np.concatenate([F_[:, [0, 1]]", "    F_ = F_.copy(); tot = 0; ec = lambda p, q: np.max([np.abs(f(V[p] * (1 - s) + V[q] * s)) for s in (.25, .5, .75)], 0)\n    for _ in range(tours):\n        E = np.concatenate([F_[:, [0, 1]]"),
 ("        e0, e1 = np.abs(f((V[A] + V[B_]) / 2)), np.abs(f((V[C_] + V[D_]) / 2)); mo =", "        e0, e1 = ec(A, B_), ec(C_, D_); mo ="),
])
