P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r("for t in np.radians(np.linspace(50.3, 19.3, 5))]", "for t in np.radians(np.linspace(50.3, 22.3, 5))]")
r("def torons(A, l, e=.045):", "def torons(A, l, e=.045, pas=.12):")
r("[o, c, o, o, c, o, o, c, o, o, c, o], .12, S)", "[o, c, o, o, c, o, o, c, o, o, c, o], pas, S)")
a = t.index("    return cosse((.03, 9.06, 3.09), (0, 1.0, -.10)"); b = t.index("\n", a)
print(t[a:b][:400])
t = t[:a] + '''    F = tresse_bas(True); V = F.v.reshape(-1, 6, 3); q, p = V[-1].mean(0), V[-2].mean(0); d = norme(p - q); n = np.cross(d, norme(V[-1][0] - V[-1][3])); n = n if n[2] > 0 else -n; y = np.array([0, .1, 1.0])      # bout de la boucle : point, direction et normale du ruban
    A = [((.03, 9.36, 3.105), y), ((.03, 9.47, 3.110), y), ((.03, 9.575, 3.116), norme(2 * norme(y) + n)), (q - .012 * d, n), (q + .05 * d, n)]
    return cosse((.03, 9.06, 3.09), (0, 1.0, -.10), (0, .10, 1.0), lf=.19, hf=.24, creux=((0, .055, .115, .07),)) + torons(A, [.12, .12, .125, .13, .11], [.045, .045, .044, .040, .024], .06) + ame(F, (YB, ZB), 47, 89)''' + t[b:]
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj76 ok")
