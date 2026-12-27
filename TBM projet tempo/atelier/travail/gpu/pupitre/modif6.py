import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
# vis : dix cotes partout
rem('''def vis(r=3.6, h=2.0, n=8, fin=VIS):''', '''def vis(r=3.6, h=2.0, n=10, fin=VIS):''')
rem('''vis(4.4, 2.6, 10)''', '''vis(4.4, 2.6)'''); rem('''vis(2.4, 1.2, 8, "fond_vis")''', '''vis(2.4, 1.2, fin="fond_vis")'''); rem('''vis(6.0, 4.4, 10)''', '''vis(6.0, 4.4)''')
# economies cachees
rem('''[c(-2.5, -prof), c(.6, -1.4), c(8, -1.4), c(8, -3.2), c(2.6, -3.2), c(-.5, -prof - 2)]''', '''[c(-2.5, -prof), c(.6, -1.4), c(8, -1.4), c(8, -3.2), c(-.5, -prof - 2)]''')
rem('''(-.6, r + 4), (1.8, r + 4), (2.6, r + 3.2), (2.6, r), (7.0, r), (8.4, r - 1.2), (9.6, r - 6), (10.2, 20), (13.4, 19.4), (14.0, 18.6), (14.0, 15.6)], 40, ferme=True, fins=[PLAST] * 4 + ["gpu_jaune"] * 4 + [PLAST] * 4, seuil=30)''',
    '''(-.6, r + 4), (1.8, r + 4), (2.6, r + 3.2), (2.6, r), (7.0, r), (8.4, r - 1.2), (9.6, r - 6), (10.2, 19.8), (13.8, 18.8), (13.8, 15.6)], 40, ferme=True, fins=[PLAST] * 4 + ["gpu_jaune"] * 4 + [PLAST] * 3, seuil=30)''')
rem('''(20.6, 14.4), (21.2, r - 1.6), (22.6, r), (43.0, r)''', '''(20.6, 14.4), (21.8, r), (43.0, r)''')
rem('''[(-17, r), (-17, r + 9), (-1, r + 9.4), (2.4, r + 7.6), (3.8, r + 4), (2.0, r)]''', '''[(-17, r), (-17, r + 9.2), (.8, r + 9.2), (3.8, r + 5), (2.0, r)]''')
rem('''somme([bl(rc(7, 3.4, .6, 0, r - 5, pas=90), z + 10.4, z + 25, .5, "inox_poli").T(rot("Z", t)) for t in (0, 130, 230)])''', '''somme([bo((-3.5, 3.5), (r - 6.8, r - 3.4), (z + 10.4, z + 25), "inox_poli").T(rot("Z", t)) for t in (0, 130, 230)])''')
rem('''bl(cadre(-l / 2, l / 2, u, v, r, k=3), -12, 4.4, 2.2, NOIR).T(M) + bo((-l / 2 + 3, l / 2 - 3), (u + 1.2, v - 3), (-52.6, -11), NOIR).T(M)''', '''bl(cadre(-l / 2, l / 2, u, v, r, k=3), -52.6, 4.4, 2.2, NOIR).T(M)''')
rem('''i(0, Z_LAMES - 30), i(2, Z_LAMES - 30), i(2, -5.6), r(-2.4, -5.6), r(-2.4, -.6)]''', '''i(0, Z_LAMES - 30), i(2, Z_LAMES - 30), r(-2.4, -5.6)]''')
rem('''[70, A_["r"], A_["r"], 70], 9.0)''', '''[70, A_["r"], A_["r"], 70], 10.0)''')
# segments : plus de 2 in de diametre
rem('''(9.6, 0)], 32, PLAST).T(M_SEL)''', '''(9.6, 0)], 40, PLAST).T(M_SEL)''')
rem('''], 36, fins=[PLAST] * 3 + ["gpu_rouge"] * 3 + [PLAST] * 5, seuil=30)''', '''], 40, fins=[PLAST] * 3 + ["gpu_rouge"] * 3 + [PLAST] * 5, seuil=30)''')
# bouton du selecteur : seize gorges etroites, dessus bien rond
a = t.index("def selecteur_bouton():"); b = t.index("# ================================================================== poignées encastrées"); t = t[:a] + '''def selecteur_bouton():
    """bouton à seize gorges étroites, dessus rond et plat, trait blanc de repère (droit au repos)"""
    r = G.SELECTEUR["d"] / 2 - 1.5; c = lambda e, z, w=1.3: dans(M_SEL, [((r - e - (w if i % 3 == 0 else 0)) * math.cos(math.pi * i / 24), (r - e - (w if i % 3 == 0 else 0)) * math.sin(math.pi * i / 24)) for i in range(48)], z)
    return lisse(loft([c(1.2, 10.0), c(0, 11.0), c(0, 31.0), c(1.9, 33.8, 0)], PLAST), 30) + bl(rc(2.6, 15, 1.0, 0, r - 11, pas=45), 33.2, 34.4, .3, "plastique_blanc").T(M_SEL)


''' + t[b:]
open(f, "w", encoding="utf-8").write(t); print("ok")
