F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
# le bras de la charniere simple (SPOILER_APPUI, volet d'aile leve) balaie a g 1.05..1.25 la face meme du panneau : petit creux de 4 mm la, poche entiere plus en avant, au-dessus de la peau d'intrados
rem('np.clip((g - 1.18) / .12, 0, 1) * sum(h', 'np.interp(g, [.90, 1.10, 1.16, 1.30], [0, .14, .14, 1]) * sum(h')
rem('(184.97, 187.53, 1.05))', '(184.97, 187.53, 1.12))')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
