# pieces_aile_jambe.py : blocs du compas en cadmium pale [M] photo Daher b
R = [
('''q = bloc(c, -d2, d2, .035, "cadmium_jaune", bas=.035, trous=t).T(M) if patte is None else bloc([(u0, ha), (patte[0], ha), (patte[0], hb), (u0, hb)], -d2, d2, .03, "cadmium_jaune", bas=.03).T(M)''', '''q = bloc(c, -d2, d2, .035, "cadmium_pale", bas=.035, trous=t).T(M) if patte is None else bloc([(u0, ha), (patte[0], ha), (patte[0], hb), (u0, hb)], -d2, d2, .03, "cadmium_pale", bas=.03).T(M)'''),
('''[0, .30, .30, 0], 45), -patte[1], patte[1], .03, "cadmium_jaune", bas=.03, trous=t).T(M)''', '''[0, .30, .30, 0], 45), -patte[1], patte[1], .03, "cadmium_pale", bas=.03, trous=t).T(M)'''),
('''q = bloc([(1.90, -.33), (2.09, -.33), (2.09, .33), (1.90, .33)], -.32, .32, .012, "cadmium_jaune").T(M)''', '''q = bloc([(1.90, -.33), (2.09, -.33), (2.09, .33), (1.90, .33)], -.32, .32, .012, "cadmium_pale").T(M)'''),
('''q = q + bloc(k, z0, z1, .025, "cadmium_jaune", bas=.025).T(M)''', '''q = q + bloc(k, z0, z1, .025, "cadmium_pale", bas=.025).T(M)'''),
('''(-.17, .36), .30) + vis6(.24, "cadmium_jaune").T(repere(c + P(0, 0, .385), UZ, UX)) + creneaux(.44, .22, .10, "cadmium_jaune")''', '''(-.17, .36), .30) + vis6(.24, "cadmium_pale").T(repere(c + P(0, 0, .385), UZ, UX)) + creneaux(.44, .22, .10, "cadmium_pale")'''),
]
