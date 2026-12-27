# pieces_aile_puits.py : la levre noire des portes ne se voit que de l'exterieur ; dedans elle est peinte comme la porte [M] photo Daher b (bord clair vu de dedans) et e (trait sombre vu de dehors) ; pli net au bord du plateau
R = [
('''(-.012, -.070), (.045, -.092), (.045, -.112), (-.030, -.096)]; k = dict(ferme=False, boucle=False); C = contour_basse()
''',
 '''(-.012, -.070), (.045, -.092), (.045, -.112), (-.030, -.096)]; k = dict(ferme=False, boucle=False); C = contour_basse(); FJ = ["joint_noir", LAQUE, LAQUE]      # dehors noir ; tranche et dedans peints : la photo Daher b montre un bord clair, la photo e un trait sombre
'''),
('''T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9)).T(J_)), garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.0)[1], Pb, "joint_noir", bord=(1.9, 1.9), **k) + bande).T(B_))''',
 '''T.moulure(G.PEAU, contour_jambe(), P, "joint_noir", boucle=False, bord=(1.9, 1.9), fins=FJ).T(J_)), garde_sens((T.moulure(G.PEAU, _sans_haut(C, 50.0)[1], Pb, "joint_noir", bord=(1.9, 1.9), fins=FJ, **k) + bande).T(B_))'''),
('''_BANDE = G.pchip([0, .012, .04, .10, .20, .36, .52, .70, .95, 1.20, 1.29, 1.36], [.052, .062, .084, .110, .130, .165, .225, .335, .540, .730, .785, .80])''',
 '''_BANDE = G.pchip([0, .012, .04, .10, .20, .36, .52, .70, .95, 1.20, 1.27, 1.31], [.052, .062, .084, .110, .130, .165, .225, .335, .540, .740, .787, .80])'''),
('''_BANDE(np.clip(T.distance(P, D), 0, 1.36))''', '''_BANDE(np.clip(T.distance(P, D), 0, 1.31))'''),
('''for e in (.10, .32, .56, .92, 1.20, 1.36)]''', '''for e in (.10, .32, .56, .92, 1.21, 1.31)]'''),
('''rejoint le plateau a 37 degres sans arete vive''', '''rejoint le plateau a 37 degres, par un pli net de 2 mm de rayon'''),
]
