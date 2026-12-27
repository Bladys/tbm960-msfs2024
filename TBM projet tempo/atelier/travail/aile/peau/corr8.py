F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
# la peau descend de 15 deg vers la levre : l'arete basse de sa tranche est .031 in devant l'arete haute ; la bande jaune commence .045 en avant pour ne jamais depasser
rem('a = np.stack([a0 + .015, a0 + JAUNE_L]', 'a = np.stack([a0 + .045, a0 + JAUNE_L]')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
