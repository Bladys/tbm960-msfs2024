p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("""    def flanc(P):                                                                                                                      # flancs en depouille, en retrait de la ceinture de bavure, qui se fond dans le bossage des pieds [P]
        q = np.clip((P[:, 1] - .50) / .14, 0, 1); q = q * q * (3 - 2 * q); return (ext(P[:, :2]) - .004 + .026 * q + tan * q * np.maximum(np.abs(P[:, 2] - wc) - dc, 0)) / np.hypot(1, tan * q)
""", """    def flanc(P, fin=.64):                                                                                                             # flancs en depouille, en retrait de la ceinture de bavure, qui se fond dans le bossage des pieds ; fin : abscisse ou la depouille est entiere [P]
        q, k = (t * t * (3 - 2 * t) for t in (np.clip((P[:, 1] - .50) / (u - .50), 0, 1) for u in (.64, fin))); return (ext(P[:, :2]) - .004 + .026 * q + tan * k * np.maximum(np.abs(P[:, 2] - wc) - dc, 0)) / np.hypot(1, tan * k)
""")
r("f = inter(union(f, prisme([(0, 0), (1.62, 0), (1.62, .03), (.42, .56), (0, .56)], PYZ, a, b, .08), r=.10), flanc, r=.13); f = union(f, bos, r=.14)",
  "large = lambda P: flanc(P, .98); f = inter(union(f, inter(prisme([(0, 0), (1.62, 0), (1.62, .03), (.42, .56), (0, .56)], PYZ, a, b, .08), large, r=.10), r=.10), large, r=.012); f = union(f, bos, r=.14)")
r("(1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .08), r=.10), flanc, r=.03)", "(1.0, ep[1] - .01), (0, .42)], PYZ, a, b, .08), r=.10), flanc, r=.012)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
