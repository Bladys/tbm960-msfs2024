p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("""    def corps(P):
        x, s, w = P.T; a = np.abs(w - wc); G = np.stack([x, s], 1); q = np.clip((s - .50) / .14, 0, 1); q = q * q * (3 - 2 * q)                # la ceinture se fond dans le bossage des pieds [P]
        lat = (ext(G) - .004 + .026 * q + tan * q * np.maximum(a - dc, 0)) / np.hypot(1, tan * q); vif""", """    def flanc(P):                                                                                                                      # flancs en depouille, en retrait de la ceinture de bavure, qui se fond dans le bossage des pieds [P]
        q = np.clip((P[:, 1] - .50) / .14, 0, 1); q = q * q * (3 - 2 * q); return (ext(P[:, :2]) - .004 + .026 * q + tan * q * np.maximum(np.abs(P[:, 2] - wc) - dc, 0)) / np.hypot(1, tan * q)

    def corps(P):
        x, s, w = P.T; a = np.abs(w - wc); G = np.stack([x, s], 1); lat = flanc(P); vif""")
r("np.where(vif, .06, .14))      # flancs en depouille, en retrait de la ceinture de bavure ; bords en boudin, plus vifs sur le dessus du compas superieur [P]", "np.where(vif, .06, .14))      # bords en boudin, plus vifs sur le dessus du compas superieur [P]")
r("sorted((c * (x0 + .03), c * (x1 - .03)))                              # arriere dans le prolongement de l'oreille ; le gousset reste en retrait de la ceinture", "sorted((c * (x0 + .03), c * (x1 + .02)))                              # arriere dans le prolongement de l'oreille")
r("f = union(f, prisme([(0, 0), (1.62, 0), (1.62, .03), (.42, .56), (0, .56)], PYZ, a, b, .08), r=.10); f = union(f, bos, r=.14); s0, w0, n = .13, .568, 18; q = .265", "f = inter(union(f, prisme([(0, 0), (1.62, 0), (1.62, .03), (.42, .56), (0, .56)], PYZ, a, b, .08), r=.10), flanc, r=.03); f = union(f, bos, r=.14); s0, w0, n = .13, .568, 18; q = .265")
r("f = union(f, prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .08), r=.10); f = union(f, bos, r=.14); s0, w0, q = PASTILLE; n = 28", "f = inter(union(f, prisme([(0, 0), (1.0, 0), (1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .08), r=.10), flanc, r=.03); f = union(f, bos, r=.14); s0, w0, q = PASTILLE; n = 28")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
