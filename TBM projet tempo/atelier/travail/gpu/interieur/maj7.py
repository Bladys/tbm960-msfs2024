f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:100]); t = t.replace(a, b)


# fin des cables de puissance derriere la facade, dans l'axe des deux brins du module cable (bouche s -34, h 700, sortie vers l'avant et le bas a 46 degres)
rem("(200, zg, l * .55 + s * .45), (110, 788, s), (48, 784, s)]", "(200, zg + 6, l * .55 + s * .45), (108, zg + 2, s), (62, 780, s), (13, 729, s)]")
# pistes de la carte : traits peints
rem('    ajoute("INT_CARTE", p, "Carte de commande', '''    for P in ([(34, 18), (34, 30), (52, 48), (62, 48)], [(48, 18), (48, 26), (66, 42), (66, 48)], [(82, 18), (82, 26)], [(96, 18), (96, 30), (104, 42)], [(112, 18), (112, 38)], [(124, 18), (130, 26), (130, 50), (124, 58)], [(34, 98), (34, 82), (62, 74)], [(58, 98), (70, 80)], [(82, 98), (82, 80)], [(106, 98), (90, 80)], [(130, 98), (130, 84), (112, 68)], [(140, 60), (124, 62)],
              [(168, 18), (168, 32), (176, 40)], [(196, 18), (196, 40)], [(224, 18), (224, 40)], [(252, 18), (252, 40)], [(160, 70), (170, 80), (186, 86)], [(204, 100), (222, 100), (232, 96)], [(186, 119), (186, 128), (160, 138), (118, 138)], [(10, 124), (10, 30), (20, 12)]): ligne([(a + x, z + y, l) for x, y in P], .035)
    ajoute("INT_CARTE", p, "Carte de commande''')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))
