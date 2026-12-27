p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("(ext(P[:, :2]) - .004 + .026 * q + tan * k * np.maximum(np.abs(P[:, 2] - wc) - dc, 0)) / np.hypot(1, tan * k)",
  "(ext(P[:, :2]) - .004 + (.026 * q + tan * k * np.maximum(np.abs(P[:, 2] - wc) - dc, 0)) * dedans(P)) / np.hypot(1, tan * k)")
r("    def flanc(P, fin=.64):", """    def dedans(P):                                                                                                                     # pas de depouille sur la face interieure des pieds : la levre du passage en part droit [P]
        x = np.abs(P[:, 0]); return 1 - np.clip((x - .85) / .20, 0, 1) * np.clip((1.60 - x) / .10, 0, 1) * np.clip((1.35 - P[:, 1]) / .20, 0, 1)

    def flanc(P, fin=.64):""")
r("ARCHE = [(-1.21, .50), (-1.17, .76), (-1.05, .945), (-.85, 1.12),", "ARCHE = [(-1.21, .50), (-1.18, .82), (-1.06, 1.020), (-.85, 1.13),"); r("(.88, 1.110), (1.02, .990), (1.08, .925), (1.17, .77), (1.21, .50)]      # passage entre les pieds du compas inferieur", "(.88, 1.135), (1.02, 1.055), (1.10, .970), (1.18, .80), (1.21, .50)]      # passage entre les pieds du compas inferieur")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
