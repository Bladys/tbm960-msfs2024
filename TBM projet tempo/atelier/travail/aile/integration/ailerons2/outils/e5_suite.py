import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "pieces_aile_gauchissement.py", [
 ('NOIR, GRIS, FONTE, BRONZE = "fond_vis", "soute_gris", "fonte_sombre", "acier_sombre"      # gris tres fonce du fond des joints ; appret gris du logement du spoiler ; ferrures du spoiler ; vis gris-bronze',
  'NOIR, GRIS, BRONZE = "fond_vis", "soute_gris", "acier_sombre"      # gris tres fonce du fond des joints ; appret gris du logement du spoiler et des joues de ses ferrures ; vis gris-bronze'),
 ("JOINT, CREUX = .32, .15      # joint avant d'extrados : jour visible entre la levre et le bord avant de l'aileron, [M] DGA 1372 : .33 in",
  "JOINT, CREUX = .29, .15      # joint avant d'extrados : jour visible entre la levre et le bord avant de l'aileron, [M] DGA 1372 : .33 in de noir equivalent, tranche de la levre comprise"),
 ('''    """fond sombre du joint avant : bande qui part de .12 in sous la levre et s'arrete contre le bord avant de l'aileron, .10 in plus bas que lui ; le nez, blanc, tourne dessous"""
    O, L, r, t = _cercles(x); h = r - CREUX + .045; T_ = lin(t - .012 / r, math.acos((L + .12 - O[0]) / h), 4); return np.concatenate([_arc(O, np.full(4, h), T_), _arc(O, np.full(2, h - .025), T_[[3, 0]])])
''', '''    """fond sombre du joint avant : bande qui s'arrete contre le bord avant de l'aileron, .10 in plus bas que lui, et remonte sous la levre, .12 in en avant de son bord : on ne voit plus la structure blanche entre les deux ; le nez, blanc, tourne dessous"""
    O, L, r, t = _cercles(x); h = r - CREUX + .045; T_ = lin(t - .012 / r, math.acos((L + .12 - O[0]) / h), 4); e = .03 / h; return np.concatenate([_arc(O, np.full(4, h), T_), _arc(O, [r + .020, r + .020, h - .025, h - .025], np.array([T_[3], T_[3] - e, T_[3] - e, T_[0]]))])
'''),
 ('fins=[PEINT] * 3 + [NOIR] * 2 + [PEINT] * 5), 32), nom="TAB_CORPS",', 'fins=[PEINT] * 3 + [NOIR] * 3 + [PEINT] * 4), 32), nom="TAB_CORPS",'),
 ('for k in (-1, 0, 1)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "alu_brut", 10), 40), nom="AILERON_FIXATIONS"', 'for k in (-1, 0, 1)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "alu_brut", 16), 40), nom="AILERON_FIXATIONS"'),
 ('for x0 in (205.1, 216.5, 238.9)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "alu_brut", 10), 40), nom="TAB_FIXATIONS"', 'for x0 in (205.1, 216.5, 238.9)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "alu_brut", 16), 40), nom="TAB_FIXATIONS"'),
 # spoiler : plaque claire dessous comme sur N2PD ; le trait sombre du neutre est une piece a part
 ("fins=[PEINT] * 3 + [NOIR, INT, PEINT])      # tranche arriere gris tres fonce : au neutre elle fait le trait sombre [M] DGA 1372 ; le reste du dessous est clair, spoiler leve [M] N2PD", "fins=[PEINT] * 4 + [INT, PEINT])      # tranche et dessous clairs, spoiler leve [M] N2PD ; le trait sombre du neutre [M] DGA 1372 vient de SPOILER_JOINT_NOIR"),
 ("min(11.6, d - 1.4)), (78.1, 6.4), (78.4, 1.2)]; d1 = 20.0 * MM", "min(11.6, d - 1.4)), (78.4, 1.2)]; d1 = 20.0 * MM"),
 ("INT, [0, 1, 1, 1, 0, 0, 2], fins=[INT] * 5 + [GRIS, INT], dec=1600)      # haut de la paroi arriere, vu au neutre sous la tranche : gris", "INT, [0, 1, 1, 1, 0, 2], dec=1600)"),
 ("[[(74.4, 1.2), (74.4, 12.9), (76.1, 12.9), (77.7, 11.5), (78.0, 6.4), (78.3, 1.2)]] * 2), INT, fins=[INT] * 4 + [GRIS, INT], dec=1900)", "[[(74.4, 1.2), (74.4, 12.9), (76.1, 12.9), (77.7, 11.5), (78.3, 1.2)]] * 2), INT, dec=1900)"),
 ('''eclate=EC, atlas="Y", niv=5))
    # languette claire''', '''eclate=EC, atlas="Y", niv=5))
    # joint sombre entre la plaque et le bord du logement, derriere elle et le long de ses deux bouts : au neutre il fait le trait noir de la photo DGA 1372 ; il s'enfonce dans le logement quand le spoiler se leve, dont la tranche et le dessous sont clairs sur N2PD
    j = coulee(bande_sp(np.r_[x0 + .02, X[1:-1], x1 - .02], [[(79.3, .3), (79.75, .3), (79.75, 5.4), (79.3, 5.4)]] * len(X)), NOIR)
    for a, b in ((x0 - .032, x0 - .016), (x1 + .016, x1 + .032)): j = j + coulee(bande_sp([a, b], [[(26.0, .3), (79.0, .3), (79.0, 5.4), (26.0, 1.6)]] * 2), NOIR)
    R.append(dict(p=lisse(j, 30), nom="SPOILER_JOINT_NOIR", os_="SPOILER_JOINT", libelle="Joint sombre derrière la plaque du spoiler, au ras du logement", ref="[M] DGA 1372", eclate=(0, 6, -5), atlas="X", densite=.5, niv=2))
    # languette claire'''),
 ('p = p + feraille(MF, adouci(JOUE, 1.6), a, b, FONTE, .03)', 'p = p + feraille(MF, adouci(JOUE, 1.6), a, b, GRIS, .03)'),
 ('p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, FONTE, .02)', 'p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, GRIS, .02)'),
 # logement du spoiler : gris [M] N2PD
 ("16), -4.5, 4.5, INT, .04) + feraille(M, cercle(0, 0, 7.2, 16), -l, l, INT, .02) + feraille(M, [(f, 3), (f, -37), (f + 4, -37), (f + 4, 3)], -21, 21, INT, .02)", "16), -4.5, 4.5, GRIS, .04) + feraille(M, cercle(0, 0, 7.2, 16), -l, l, GRIS, .02) + feraille(M, [(f, 3), (f, -37), (f + 4, -37), (f + 4, 3)], -21, 21, GRIS, .02)"),
 ("    # nervure blanche en travers, a mi-longueur : haute devant l'ouverture, basse sous la plaque", "    # nervure en travers, a mi-longueur : haute devant l'ouverture, basse sous la plaque ; grise comme tout le logement [M] N2PD"),
 ("- 1.51, .55, 14)], INT).T(M) + somme([bloc(rect(.42, w, .03), 0, .05, .012, INT)", "- 1.51, .55, 14)], GRIS).T(M) + somme([bloc(rect(.42, w, .03), 0, .05, .012, GRIS)"),
 ('libelle="Nervure blanche en travers du logement du spoiler", ref="[M] N101NX"', 'libelle="Nervure en travers du logement du spoiler", ref="[M] N101NX, N2PD"'),
 ("        p = p + coulee(S, INT)\n        for k, x in enumerate(np.arange(xa + .55", "        p = p + coulee(S, GRIS)\n        for k, x in enumerate(np.arange(xa + .55"),
])
applique(A + "mouv_aile_gauchissement.py", [
 ('''    "TAB_TIGE_1": dict(anim="tab", parent="AILERON", origine=tuple(BOULONS[0])),
''', '''    "SPOILER_JOINT": dict(anim="aileron", parent="AILE", origine=tuple(G.SPOILER_I)),
    "TAB_TIGE_1": dict(anim="tab", parent="AILERON", origine=tuple(BOULONS[0])),
'''),
 ('''def pose(M, e):
''', '''def joint_spoiler(v):
    """angle (deg, compte depuis le neutre) du joint sombre du spoiler, v : angle de la plaque compte depuis le neutre. Il descend avec elle quand l'aileron descend ; quand elle se leve il rentre, des 3 deg, sous le bord du logement"""
    return v if v <= 0 else max(-1.2 * v, -G.SPOILER_REPOS - 1.2)


def pose(M, e):
'''),
 ('''            "TAB_TIGE_1": A @ pose_tige(0, e["tab"]),''', '''            "SPOILER_JOINT": G.tourne_spoiler(joint_spoiler(float(G.loi_spoiler(e["aileron"])))),
            "TAB_TIGE_1": A @ pose_tige(0, e["tab"]),'''),
])
applique(A + "pieces_aile_peau.py", [
 ("        if p.normal[1] > .8 and p.center[0] > 199 * .0254 and abs(-p.center[1] / .0254 - float(f(p.center[0] / .0254))) < .02: p.material_index = k; n += 1",
  "        q = [me.vertices[i].co / .0254 for i in p.vertices]\n        if p.normal[1] > .8 and p.center[0] > 199 * .0254 and max(abs(-c.y - float(f(c.x))) for c in q) < .02: p.material_index = k; n += 1"),
 ('''FIXE_E, "saumon", 400)]
''', '''FIXE_E, "saumon", 400)]
    P = lambda x, d: np.stack([np.full(2, x), y_bas(np.full(2, x), a) + DB - d, a], -1); a = np.array([-160.40, float(G.AILERON_B0(238.7)) + .025]); u, v = 238.30, float(G.x_bout("saumon", a[1], "b")) - .045      # second cote du coin qui depasse la peau, au-dessus de la baie du bout d'aile : on en voyait le dos par la fente, aileron baisse
    Q += [nappe(np.stack([P(u, .014), P(v, .014)]), BLANC, 440, vers=(0, -1, 0)), nappe(np.stack([P(u, .014)[1:].repeat(2, 0) + [[0, 0, 0], [0, .014, 0]], P(v, .014)[1:].repeat(2, 0) + [[0, 0, 0], [0, .014, 0]]]), BLANC, 442, vers=(0, 0, -1)), nappe(np.stack([P(v, .014), P(v, 0)]), BLANC, 444, vers=(1, 0, 0))]
'''),
])
