F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
# le creux de 4 mm se voyait depuis le logement (rectangle clair a x 186) : 1,3 mm seulement, et le dessus du panneau s'amincit sous le bras de la charniere
rem('np.interp(g, [.90, 1.10, 1.16, 1.30], [0, .14, .14, 1])', 'np.interp(g, [.90, 1.10, 1.16, 1.30], [0, .045, .045, 1])')
rem('K = C.copy(); K[..., 1] += D - np.maximum(D - .079, .045);', 'K = C.copy(); ep = np.full(D.shape, .079); ep[np.ix_((t > T_SP[1][0] + .05) & (t < T_SP[1][1] - .05), range(NC - 3, NC))] = .02; K[..., 1] += D - np.maximum(D - ep, .045);')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
