F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
rem('libelle="Talon fixe d\'emplanture, entre le karman et le bout du volet", ref="[E] raccord au karman", eclate=(-3, 0, -6), atlas="W")]', 'libelle="Talon fixe d\'emplanture, entre le karman et le bout du volet", ref="[E] raccord au karman", eclate=(-3, 0, -6), atlas="W"), levre_talon()]')
rem('def talon():', '''def levre_talon():
    """levre mince qui prolonge la peau d'intrados sous la base du carenage interieur, devant le nez du volet rentre : pas de fente le long du carenage"""
    a1 = plan_a(FIXE_I, G.LEVRE_B); a0 = a1 - 2.8; c = np.concatenate([bord_carenage("I", a1 - .02, a0, FIXE_I[1], 6), bord_plan_t((FIXE_I[0], FIXE_I[1] - 1.0), a0, a1 - .02)])
    return dict(p=T.tole("AILE_TALON_LEVRE", PEAU, c, d0=-EPL, maille=(6.0, 2.4), bord=(6.0, 2.4), fin_dos=BLANC), nom="AILE_TALON_LEVRE", libelle="Lèvre du talon, sous le carénage du rail intérieur", ref="[M] XO125 au RIAT 2019 : aucune fente ; [E] forme", eclate=(-3, -3, -6), atlas="W")


def talon():''')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
