rempl('''          dict(p=ouverte(somme([nappe(tour_ba((x - .3, x + .3), -.035), "joint_noir", 30 * k, vers=(0, 0, 1)) for k, x in enumerate((b1[1], b2[1]))])), nom="AILE_BOUDIN_FOND", libelle="Fond noir des joints entre les tronçons du boudin", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1)]''',
'''          dict(p=fond_joint(b1[1]), nom="AILE_BOUDIN_FOND", libelle="Fond noir du joint entre les tronçons intérieur et médian du boudin", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1),
          dict(p=fond_joint(b2[1]), nom="AILE_BOUDIN_FOND_D", libelle="Fond noir du joint entre les tronçons médian et extérieur du boudin droit", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1, cote="d")]''')
rempl('''def boudins():''', '''def fond_joint(x):
    """fond noir d'un joint entre deux troncons : sous la peau autour du bord d'attaque, et posee sur la peau dans le dernier quart de pouce sous le bord du boudin (sinon un trait blanc se voit au bout de la fente)"""
    p = [nappe(tour_ba((x - .3, x + .3), -.035), "joint_noir", vers=(0, 0, 1))]
    for k, (f, face, s) in enumerate(((G.BOUDIN_H, "h", 1), (G.BOUDIN_B, "b", -1))): v = v_de(f, x, face) + s * np.array([.012, .15, .32]); p.append(nappe(np.array([PEAU.point(np.stack([np.full(3, -q), v], 1), .004) for q in (x - .12, x + .12)]), "joint_noir", 30 + 5 * k, vers=(0, 1 if face == "h" else -1, .2)))
    return ouverte(somme(p))


def boudins():''')
