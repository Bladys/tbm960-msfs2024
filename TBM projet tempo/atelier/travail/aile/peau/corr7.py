F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
# bande jaune : l'abscisse de la levre etait prise au milieu du rang alors que le plan t est biais : debord de .02 in derriere la levre, filet jaune vu de dessus
rem('a, g = colonnes(x[:, NC // 2], t); D =', 'a, g = colonnes(x[:, NC // 2], t); a = a + (G.LEVRE(x) - G.LEVRE(x[:, NC // 2])[:, None]) * (np.arange(NC) < 4); D =')
rem('a = np.stack([a0 + .005, a0 + JAUNE_L]', 'a = np.stack([a0 + .015, a0 + JAUNE_L]')
# poche de la charniere simple du spoiler : seulement au-dessus de la peau d'intrados (aucune boite visible dans le logement sur N101NX)
rem('np.clip((g - .90) / .20, 0, 1) * sum(h', 'np.clip((g - 1.18) / .12, 0, 1) * sum(h')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
