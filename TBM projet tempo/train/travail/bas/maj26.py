p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("""def _reduit(V, F, n, soin=(), force=.002):""", """def _coque(V, F):
    \"\"\"Garde les grandes coques d'un maillage : un copeau laisse entre deux coupes disparait.\"\"\"
    e = np.arange(len(V))
    while True:
        m = np.repeat(e[F].min(1), 3); q = e.copy(); np.minimum.at(q, F.ravel(), m); q = q[q]
        if (q == e).all(): break
        e = q
    c = e[F[:, 0]]; u, n = np.unique(c, return_counts=True); F = F[np.isin(c, u[n > .03 * n.max()])]; g = np.unique(F); t = np.zeros(len(V), np.int64); t[g] = np.arange(len(g)); return V[g], t[F]


def _reduit(V, F, n, soin=(), force=.002):""")
r("            v, t = _reduit(", "            v, t = _coque(v, t); v, t = _reduit(")
r("q = np.clip((s - .5) / .35, 0, 1)", "q = np.clip((s - .50) / .14, 0, 1)")
r("t = L - .95; fond", "t = L - .72; fond")
r("haut_g = [(-.655, t)]", "haut_g = [(-.579, t)]")
r("((.32, .585, .285, (0, -.904, .425)), (.207, .705, .25, (0, -.983, .176)), (.094, .835, .20, (0, -.989, -.136)), (.025, .95, .145, (-.1, -.866, -.497)),", "((.32, .585, .285, (0, -.924, .377)), (.207, .705, .25, (0, -.998, .003)), (.094, .835, .20, (0, -.913, -.404)), (.025, .95, .145, (0, -.695, -.716)),")
r("(-.004, 1.06, .065, (-.45, -.6, -.66))", "(-.004, 1.06, .065, (-.3, -.62, -.72))")
r("[.10, .11, .12, .12, .12, .115]" if "[.10, .11, .12, .12, .12, .115]" in s else "[.10, .11, .12, .12, .115]", "[.105, .12, .135, .14, .13]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
