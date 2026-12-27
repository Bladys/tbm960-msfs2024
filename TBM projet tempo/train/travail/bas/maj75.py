P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r("def arc_t(c, q, a0, a1, x, n):\n", '''def ame(p, c, a0, a1, f=.8, n=6):
    """Prolongement d'une tresse a l'interieur de sa voisine p : les anneaux de p compris entre deux angles autour du pivot c = (Y, Z), resserres de f. Les deux glissent l'une dans l'autre quand le pivot tourne."""
    V = p.v.reshape(-1, n, 3); q = V.mean(1); g = np.degrees(np.arctan2(q[:, 1] - c[0], q[:, 2] - c[1])); k = np.nonzero((g > a0) & (g < a1) & (np.hypot(q[:, 1] - c[0], q[:, 2] - c[1]) < 1.13))[0]; V = q[k][:, None] + (V[k] - q[k][:, None]) * f; m = len(k)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]
    return Piece().ajoute(V.reshape(-1, 3), F, [[(.02 * i, .02 * (i // 2)) for i in range(len(x))] for x in F], [TRESSE if len(x) == 4 and i % n in (1, 4) else LISIERE for i, x in enumerate(F)])


def arc_t(c, q, a0, a1, x, n):
''')
r("le fixe un peu plus mince et loge dans le mobile", "celui de la piece fixe se resserre et se loge dans l'autre")
r("+ arc_n((YH, ZH), 1.085, -14, -18, .04, 2) + arc_n((YH, ZH), 1.085, -24, -62, .04, 6), [.115, .125, .15, .165] + [.14] * 6, [.045] * 4 + [.030] * 6)", "+ arc_n((YH, ZH), 1.085, -14, -20, .04, 2), [.115, .125, .15, .15], [.045, .045, .045, .034]) + ame(tresse_haut(), (YH, ZH), -66, -17)")
r("    return q + tresse(F, e=.036, k=[1.0] * 5 + [1.06, 1.14] + [1.22] * 5) + balaye(", "    F = tresse(F, e=.036, k=[1.0] * 5 + [1.06, 1.14] + [1.22] * 5)\n    return F if boucle else q + F + balaye(")
r("def tresse_bas():\n", "def tresse_bas(boucle=False):\n")
r("+ arc_n((YB, ZB), 1.018, 49, 52, .03, 2) + arc_n((YB, ZB), 1.018, 57, 83, .03, 4), [.12, .12, .125, .115] + [.10] * 4, [.045, .045, .042, .030] + [.024] * 4)", "+ arc_n((YB, ZB), 1.018, 49, 52, .03, 2), [.12, .12, .125, .11], [.045, .045, .042, .030]) + ame(tresse_bas(True), (YB, ZB), 47, 86)")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj75 ok")
