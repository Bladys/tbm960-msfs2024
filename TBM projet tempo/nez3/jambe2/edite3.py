exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/jambe2/edite1.py", encoding="utf-8").read().split('ed("pieces_train_bas.py"')[0])
ed("pieces_train_corps.py", [
 # flanc de la corne en retrait de .07 sous la plaque ; plaque a bord bas en V
 ('''[(1.04, 2.577), (.7, 2.59), (.2, 1.2)], [.5, .1, 0], .235, .145,''', '''[(1.04, 2.53), (.7, 2.53), (.2, 1.2)], [.5, .1, 0], .235, .145,'''),
 ('''    # boite : plaque fermee en bas, quatre coins arrondis (.16 a .20), bord bas a .22 du bord de jupe ; flanc arriere droit et arete vive, dessus en dos d'ane [P] [C] [V] film de 2025
''', '''    # boite : plaque fermee en bas, quatre coins arrondis (.16 a .20) ; bord bas en V, a .24 (avant), .06 (milieu, ou il se perd) et .30 (arriere) du bord de jupe ; flanc arriere droit et arete vive, dessus en dos d'ane ; la corne reste .07 en retrait [P] [C] [V] film de 2025
'''),
 ('''(16.47, 1.04), (Y_BORD + .22, 1.04), (Y_BORD + .22, -.66)], [.16, .4, .5, .15, .16, .18, .20]), PYZ''', '''(16.47, 1.04), (Y_BORD + .24, 1.04), (Y_BORD + .06, .15), (Y_BORD + .30, -.66)], [.16, .4, .5, .15, .16, .18, .5, .20]), PYZ'''),
 ('''d = _u2v(g(P), td(P), r); d = _u2v(d, boite(P), .05 + .10 * np.clip((z - .72) / .3, 0, 1) + .13 * np.exp(-((z - .19) / .26) ** 2) * np.clip((15.1 - y) / .2, 0, 1)); d = _u2v(d, tg(P), r * (1 - .5 * np.clip((x - 2.1) / .25, 0, 1)))
''', '''d = _u2v(g(P), td(P), r); d = _u2v(d, tg(P), r * (1 - .5 * np.clip((x - 2.1) / .25, 0, 1))); d = _u2v(d, boite(P), .04 + .05 * np.clip((z - .72) / .3, 0, 1))
'''),
 ('''Sous Y 16,7 son fond remonte en pente douce''', '''Sous Y 17,3 son fond remonte en pente douce (l'alesage de la jupe, rayon 1,88, monte jusque-la)'''),
 ('''t = 16.7 - P[:, 1]; a = f(P)''', '''t = 17.3 - P[:, 1]; a = f(P)'''),
 ('''    p = p + balaye([(.555, 18.12, -2.150)''', '''    for k, (_, y, z) in enumerate(K.BRAS_GALET_T):                                                                                      # a gauche les tetes sont noyees sous un dome de mastic [P] N330KT, N960DH [V]
        q = revolution([(.02, .335), (.14, .350), (.225, .325), (.272, .235), (.292, .10), (.295, 0)], 14, "mastic_noir", seuil=80); t = np.arctan2(q.v[:, 1], q.v[:, 0]); q.v[:, :2] *= (1 + .035 * np.sin(2 * t + 2.3 * k) + .02 * np.sin(3 * t + k))[:, None]; p = p + q.T(repere((X_BRAS, y, z), UX, UY))
    p = p + balaye([(.645, 16.70, -2.190), (.645, 16.46, -2.205), (.645, 16.22, -2.300), (.645, 16.04, -2.395)], [.02, .055, .060, .035], 6, "mastic_noir")
    p = p + balaye([(.555, 18.12, -2.150)'''),
])
