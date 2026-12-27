P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r('''    """Plaque de la ceinture de bavure, qui depasse des flancs de 0,022 : piece et champ."""
    S, c, e = (np.diag([-1.0, 1, -1, 1]), -WCH, EPH) if haut else (np.eye(4), WC, EP); return extrusion(C, c - e, c + e, [cercle(*TROU, .30, 12)], "train_blanc").T(S), prisme(C, S, c - e, c + e, 0)
''', '''    """Plaque de la ceinture de bavure, qui depasse des flancs de 0,022 : piece et champ. Son trou, plus large que le lamage, se referme au milieu de l'ame : il reste cache."""
    S, c, e = (np.diag([-1.0, 1, -1, 1]), -WCH, EPH) if haut else (np.eye(4), WC, EP); q, x = .30, (-TROU[0] if haut else TROU[0]); p = extrusion(C, c - e, c + e, [cercle(*TROU, q, 12)], "train_blanc")
    k = np.abs(np.hypot(p.v[:, 0] - TROU[0], p.v[:, 1] - TROU[1]) - q) < 1e-6; p.v[k, 2] = c + .1 * (p.v[k, 2] - c); return p.T(S), moins(prisme(C, S, c - e, c + e, 0), cylindre((x, TROU[1], -1), (x, TROU[1], 1), q, 0))
''')
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj79 ok")
