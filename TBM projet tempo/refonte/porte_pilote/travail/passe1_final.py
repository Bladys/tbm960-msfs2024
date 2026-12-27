import re, sys, subprocess, os
sys.dont_write_bytecode = True
SF = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(SF, "pieces_fus_porte_pilote.py"); D = os.path.join(SF, "dessins_fus_porte_pilote.py")
S = open(os.path.join(ICI, "..", "avant", "pieces_fus_porte_pilote.py"), encoding="utf-8").read()


def ch(a, b, n=1):
    global S
    k = S.count(a); assert k == n, (k, a[:120]); S = S.replace(a, b)


ch("import trous_fus_porte_pilote as TR\n", "import trous_fus_porte_pilote as TR\nimport rubans as RB\n")
# charnieres : les parties peintes comme l'avion (nez du bras, bossages) quittent les pieces noires : une piece, une planche
ch("    br, po, tr = Piece(), Piece(), []; L = []; plaques = []\n", "    br, ne, po, bo, tr = Piece(), Piece(), Piece(), Piece(), []; L = []; plaques = []\n")
ch("br = br + X.lisse(extrusion(nz + [tuple(", "ne = ne + X.lisse(extrusion(nz + [tuple(")
ch("po = po + X.lisse(coque(np.array(S_)[::sg], \"fuselage_ext\"), 50)", "bo = bo + X.lisse(coque(np.array(S_)[::sg], \"fuselage_ext\"), 50)")
ch("    o = [T.tole(\"PP_BRAS_PLAQUE_\" + nom", "    L.append(dict(p=X.lisse(ne, 50), nom=\"PP_BRAS_NEZ\", os_=PP, atlas=\"D\", densite=1.3, eclate=(13, 0, 6), ref=\"[M] kt_pilote\", libelle=\"Bouts arrondis des deux bras de charnière, peints comme l'avion, dans la suite des plaques\"))\n    L.append(dict(p=X.lisse(bo, 50), nom=\"PP_BOSSAGES\", os_=FU, atlas=\"D\", densite=1.2, eclate=(8, 0, 6), ref=\"[M] kt_pilote\", libelle=\"Bossages de la tôle au-dessus des axes de charnière\"))\n    o = [T.tole(\"PP_BRAS_PLAQUE_\" + nom")
# joint du cadre : contour plus fidele
ch("s = pas_s(pas=3.8, tol=.022, fin=.6); h = ch(s); D0 = -.10 - 1.13 * h; k = np.interp(", "s = sections_(); h = ch(s); D0 = -.10 - 1.13 * h; k = np.interp(")
# rivets de la bande : une calotte a normales lisses suffit, un tiers des triangles
ch("riv = revolution([(-.012, r), (.030, r * .74), (.050, 0)], 6, \"fond_vis\", seuil=80)", "riv = rond_([(-.012, r * 1.62), (.036, 0)], 8, \"fond_vis\")")
ch('v = T.vis_fraisee(.44, "visserie", n=13); po2', 'v = vis_(.44, "visserie", n=11); po2')
# garnitures : plus fines, grains de cuir et de garniture
ch('def garnitures(quoi=("haut", "bas", "acc"), tri=(4060, 4120, 1580)):', 'def garnitures(quoi=("haut", "bas", "acc"), tri=(4380, 4430, 1800)):')
ch('nom="PP_GARNITURE_HAUT", os_=PP, atlas="C", densite=1.0,', 'nom="PP_GARNITURE_HAUT", os_=PP, atlas="P", densite=1.0, detail="GARNITURE",')
ch('nom="PP_GARNITURE_BAS", os_=PP, atlas="C", densite=1.0,', 'nom="PP_GARNITURE_BAS", os_=PP, atlas="P", densite=1.0, detail="CUIR",')
ch('nom="PP_ACCOUDOIR", os_=PP, atlas="C", densite=1.1,', 'nom="PP_ACCOUDOIR", os_=PP, atlas="P", densite=1.0, detail="CUIR",')
ch('nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="C", densite=.9,', 'nom="PP_HABILLAGE_CLAIR", os_=FU, atlas="P", densite=1.0, detail="GARNITURE",')
ch('nom="PP_BORDS_EMBRASURE", os_=PP, atlas="C", densite=1.2,', 'nom="PP_BORDS_EMBRASURE", os_=PP, atlas="P", densite=1.0, detail="GARNITURE",')
ch("vives(f_haut, 1), soin=conge_paroi)", "vives(f_haut, 1), soin=lambda P: np.where(bord_voyant(P, _REP[\"voyants\"], VO_P[1], f_haut) | bout_fente(P, (\"PP_PENE_HAUT\", \"PP_PENE_AV\"), f_haut), .5, np.where(conge_paroi(P), .925, 1.0)))")
ch("cache_bas, vives(f_bas, -1))", "cache_bas, vives(f_bas, -1), soin=lambda P: np.where(bord_voyant(P, [_REP[\"voyant_levier\"]], VO_G[1], f_bas), .6, 1.0))")
ch('g.add(np.nonzero(~soin)[0].tolist(), 1.0, "REPLACE"); g.add(np.nonzero(soin)[0].tolist(), .5, "REPLACE"); d.vertex_group = "w"; d.vertex_group_factor = .03', '[g.add(np.nonzero(soin == v)[0].tolist(), float(v), "REPLACE") for v in np.unique(soin)]; d.vertex_group = "w"; d.vertex_group_factor = .2          # soin : poids par sommet, 1 libre, 0 garde')
ch("L, pas=.075, part=.09, soin=None):", "L, pas=.075, part=.09, soin=None, serre=()):")
ch("V, m = accroche(V, L, .9 * pas); me = bpy.data.meshes.new(nom)", "V, m = accroche(V, L, .9 * pas); V2, m2 = accroche(V, serre, 1.25 * pas); k = m2 & ~m; V[k] = V2[k]; m |= k; me = bpy.data.meshes.new(nom)")
ch('np.where(conge_paroi(P), .925, 1.0)))', 'np.where(conge_paroi(P), .925, 1.0)), serre=[(lambda P: f_haut(P, 1), g, 0) for g in TROUS_HAUT[-3:]])')
ch('VO_G[1], f_bas), .6, 1.0))', 'VO_G[1], f_bas), 0.0, np.where(bord_vif(P, lambda q: f_bas(q, 4), f_poche, CH_BAS), .5, 1.0)), serre=[(lambda P: f_bas(P, 1), TROUS_BAS[-1], 0)])')
# diagonales : en plus des cretes, retourne celles des triangles en lame sur les zones planes (lignes sombres dans le reflet)
ch("ok = (e0 - e1 > .003) & (co(m0, mo) > .25) & (co(m1, mo) > .25) & (ha(m0, C_, A, D_) > .006) & (ha(m1, D_, B_, C_) > .006); w = np.nonzero(ok)[0]; w = w[np.argsort(-(e0 - e1)[w])]; pris, neuf, n = set(), set(), 0",
   "h0, h1 = np.minimum(ha(n0, A, B_, C_), ha(n1, B_, A, D_)), np.minimum(ha(m0, C_, A, D_), ha(m1, D_, B_, C_)); cr = (e0 - e1 > .003) & (h1 > .006); la = (e1 < .004) & (e1 < e0 + .002) & (co(m0, m1) > .992) & (h1 > 1.5 * h0)\n        ok = (cr | la) & (co(m0, mo) > .25) & (co(m1, mo) > .25); w = np.nonzero(ok)[0]; w = w[np.argsort(-np.where(cr, 1 + e0 - e1, h1 - h0)[w])]\n        if len(w):                                                                 # contre-epreuve sur neuf points : la nouvelle diagonale suit la meme face, elle ne traverse pas la coque pour toucher l'autre\n            Q = np.stack([V[C_[w]] * (1 - s) + V[D_[w]] * s for s in np.arange(1, 10) / 10], 1); G = C.gradient(f, Q[:, 1::3].reshape(-1, 3), .01).reshape(-1, 3, 3); u = m0[w] / l(m0[w])[:, None] + m1[w] / l(m1[w])[:, None]; w = w[(np.abs(f(Q.reshape(-1, 3))).reshape(-1, 9).max(1) < np.maximum(e0[w] - .002, .005)) & ((G * u[:, None]).sum(2) > .3).all(1)]\n        pris, neuf, n = set(), set(), 0          # la : lames sur une zone plane, dont la normale fait une ligne sombre")
# gaches : quatre vis a six pans sur rondelle [P] n330kt_XF agrandie
ch('    v = T.vis_fraisee(.38, "visserie", n=10, h=.075, prof=.05); A = tra(0, yp, z1) @ rot("X", -an);', '    v = rond_([(-.01, .187), (.019, .180), (.024, .10)], 12, "visserie") + X.bloc(cercle(0, 0, .148, 6), .020, .118, .020, "visserie"); A = tra(0, yp, z1) @ rot("X", -an);')
# controle : distance du maillage reduit a la surface exacte, aux centres et aux milieux des aretes des triangles vus
ch('v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data; o.data = v;', 'q = V[F_[~cachee(V)[F_].all(1)]]; q = np.concatenate([q.mean(1)] + [(q[:, a] + q[:, b]) / 2 for a, b in ((0, 1), (1, 2), (2, 0))]); e = np.abs(C._par_paquets(f, q)); print("      ecart a la surface exacte : %.4f in au 99e centile, %.3f au plus, en %s" % (np.percentile(e, 99), e.max(), np.round(q[e.argmax()], 2)), flush=True); v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data; o.data = v;')
# normales de la surface exacte et depliage a deformation minimale
ch('cache_haut, vives(f_haut, 1),', 'cache_haut, vives(f_haut, 1),'); S = re.sub(r"(\]\), 50\.0), redresse\)", r"\1, exactes_(f_haut, redresse))", S)
ch('TROUS_BAS[-1], 0)]), 50.0), nom="PP_GARNITURE_BAS"', 'TROUS_BAS[-1], 0)]), 50.0, exactes_(f_bas)), nom="PP_GARNITURE_BAS"'); ch('vives(f_acc), .07, .08), 50.0), nom="PP_ACCOUDOIR"', 'vives(f_acc), .07, .08, lambda P: np.where(bord_vif(P, lambda q: f_acc(q, 3), lambda q: np.interp(q[:, 2], _AF, _YB) - q[:, 1], .07), .5, np.where(bord_vif(P, lambda q: f_acc(q, 2), lambda q: (lambda r: r[10] - AV_ACC(q[:, 2]) - r[2])(REL(q)), .13), .75, 1.0))), 50.0, exactes_(f_acc)), nom="PP_ACCOUDOIR"')
ch("D = (C.DIRECTIONS / np.linalg.norm(C.DIRECTIONS, axis=1, keepdims=True)) @ (W_[:3, :3] / IN).T; ni = C._depliage(o, D)", "ni = deplie_(o)")
ch('nom="PP_GACHES", os_=FU', 'nom="PP_GACHES", os_=FU'); ch("L.append(dict(p=X.propre(go), nom=", "L.append(dict(p=X.lisse(X.propre(go), 50), nom=")
# phare : quatre croix noyees, une face chacune
ch('fin="fond_vis"); q = [K.de_points((M_PH @ [sx * (w / 2 + .11)', 'fin="fond_vis"); k = [i for i, f in enumerate(v.f) if all(v.v[j][2] > 0 for j in f)]; v.f, v.uv, v.m = [v.f[i] for i in k], [v.uv[i] for i in k], [v.m[i] for i in k]; v = X.propre(v); q = [K.de_points((M_PH @ [sx * (w / 2 + .11)')
ch('L.append(dict(p=T.seme(v, [m @ rot("Z", 31.0 * i) for i, m in enumerate(rep_peau(np.array(q)))]), nom="PP_PHARE_VIS"', 'L.append(dict(p=garde_sens(T.seme(v, [m @ rot("Z", 31.0 * i) for i, m in enumerate(rep_peau(np.array(q)))])), nom="PP_PHARE_VIS"')
# cadre : anneau, bague alveolee
ch("    fe = fe + anneau_(sur_cadre(26.74, -3.08), .10)\n", "    M = sur_cadre(26.74, -3.08); fe = fe + anneau_cadre(M); tamis(M, \"pp_tamis_cadre\", \"PP_FERRURES_CADRE\")\n")
i = S.index("    M = sur_cadre(s_y(2.35, False), -2.90); fe = fe + revolution("); j = S.index("\n", i)
S = S[:i] + '''    M = sur_cadre(s_y(2.35, False), -2.90); r0, r1 = .455, .845          # bague de caoutchouc alveolee : flanc et bord clairs, face couverte de picots ronds, tube d'aluminium [P] n330kt_XF agrandie
    fe = fe + revolution([(-.02, r1), (.412, r1), (.428, r1 - .020), (.405, r1 - .050)], 32, "mastic_creme", seuil=40).T(M) + revolution([(.405, r1 - .046), (.405, r0 + .02)], 32, "caoutchouc_noir").T(M) + revolution([(.405, r0 + .026), (.428, r0 + .004), (.40, r0 - .030), (.18, r0 - .036)], 28, "mastic_creme", seuil=40).T(M)
    fe = fe + revolution([(.18, .425), (.468, .425), (.482, .398), (.465, .372), (-.02, .366), (-.02, 0)], 24, "alu_brosse", seuil=60, fins=["alu_brosse"] * 4 + ["noir_mat"]).T(M)
    pi = Piece(); V, F_, U = [], [], []          # picots
    for k, r in enumerate((.535, .642, .749)):
        for q in range(round(2 * PI_ * r / .112)):
            t = (q + .5 * (k % 2)) * 2 * PI_ / round(2 * PI_ * r / .112); c = np.array([r * math.cos(t), r * math.sin(t)]); b = len(V); V += [(c[0] + .046 * math.cos(t + v), c[1] + .046 * math.sin(t + v), .402) for v in np.arange(5) * 2 * PI_ / 5] + [(c[0], c[1], .442)]; F_ += [(b + v, b + (v + 1) % 5, b + 5) for v in range(5)]; U += [[(.05 * math.cos(v * 1.2566), .05 * math.sin(v * 1.2566)), (.05 * math.cos((v + 1) * 1.2566), .05 * math.sin((v + 1) * 1.2566)), (0, 0)] for v in range(5)]
    pi.ajoute(np.array(V), F_, U, "caoutchouc_noir"); L.append(dict(p=garde_sens(X.lisse(pi.T(M), 180)), nom="PP_BAGUE_PICOTS", os_=FU, atlas="P", densite=1.2, niv=1, ouvert=1, eclate=(-3, 0, 0), ref="[P] n330kt_XF", libelle="Picots de la bague de caoutchouc alvéolée du montant avant"))''' + S[j:]
ch('X.bloc(X.rect(1.72, 1.02, .30, pas=30), -.05, .09, .03, "peinture_noire").T(M)', 'X.bloc(X.rect(1.72, 1.02, .30, pas=22.5), -.05, .09, .03, "peinture_noire").T(M)')
ch('L.append(dict(p=fe, nom="PP_FERRURES_CADRE"', 'L.append(dict(p=garde_sens(X.lisse(fe, 50)), nom="PP_FERRURES_CADRE"')
# la pointe rouge suit la bague du bouton (PP_BAGUE_BOUTON) : ce n'est plus une etiquette
i = S.index('    for n, c in (("pp_hold_pointe_g", -.5)'); j = S.index("    return []", i); S = S[:i] + S[j:]
# planches : sur D ne restent que la tole peinte par la livree et ses bords
DEHORS = {"PP_PEAU", "PP_BRAS_PLAQUES", "PP_BRAS_NEZ", "PP_BOSSAGES"}
S = re.sub(r'nom="(PP_[A-Z_]+)", os_=([A-Z_"]+), atlas="[CD]"', lambda m: m.group(0) if m.group(1) in DEHORS else 'nom="%s", os_=%s, atlas="P"' % m.groups(), S)
# tour 3 : surfaces gardees pour y asseoir ferrures et anneaux ; bord d'embrasure ouvert dessous, qui sort franchement de la garniture ; poche au contour plus rond
ch('    L.append(dict(p=X.lisse(gr + fo, 45), nom="PP_HABILLAGE_GRIS"', '    _SOL["gris"] = arbre_(gr); L.append(dict(p=X.lisse(gr + fo, 45), nom="PP_HABILLAGE_GRIS"')
ch('    for u, c in ((-.42, -.07), (-.17, .007), (-.03, .017), (.025, .011), (.045, -.02), (.045, -.12), (-.10, -.16)): G.append(K.point(bord5(C_, dl + u, dl, c), dl + u))\n    p = coque(np.stack(G, 1), "garniture_claire", True);', '    _SOL["tour"] = (C_, dl)\n    for u, c in ((-.215, -.05), (-.17, .008), (-.03, .017), (.025, .011), (.045, -.02), (.045, -.07)): G.append(K.point(bord5(C_, dl + u, dl, c), dl + u))\n    p = vers_centre(coque(np.stack(G, 1), "garniture_claire", True, boucle=False));')
ch('    return dict(p=X.lisse(p, 55), nom="PP_BORDS_EMBRASURE"', '    return dict(p=garde_sens(X.lisse(p, 55)), nom="PP_BORDS_EMBRASURE"')
ch('for v in chaikin(POCHE)])', 'for v in chaikin(POCHE, 3)])')
# accoudoir et panneau avant, repris sur n330kt_ml_pil : bouche d'air tournee vers le haut, fente sombre plus large entre le nez et le panneau, dessus du panneau bas arrondi, surpiqure qui remonte au bout
ch("NEZ_P, NEZ_N = np.array([22.12, 5.6, -119.3]), _n([-.45, .10, -.88])", "NEZ_P, NEZ_N = np.array([22.12, 5.6, -119.3]), _n([-.43, .28, -.86])")
ch("q = (P - NEZ_P) @ M_NEZ[:3, :3]; nez = i2(_NZ(q[:, :2]), q[:, 2], .16); t = np.interp", "nez = nez_(P); t = np.interp")
ch("return (P[:, 2] + 117.75 + (5.0 - P[:, 1]) * .36", "return (P[:, 2] + 117.95 + (5.0 - P[:, 1]) * .36"); ch("f_av(P) - .07, .05)", "f_av(P) - .33, .05)")
ch("v = 22.2 - .062 * (y + 3.5); return v +", "v = 22.2 - .062 * (y + 3.5); h = np.clip(1 - (-3.44 - .035 * (a + 125.0) - y) / .26, 0, 1); return .26 * (1 - np.sqrt(1 - h * h)) + v +")
ch("(-122.3, 3.03), (-120.9, 3.02), (-119.7, 3.05)]", "(-122.3, 3.03), (-120.9, 3.02), (-119.9, 3.10), (-119.2, 3.32), (-118.6, 3.62)]")
ch("VIS_DOREES = [(87.23, -.70),", "VIS_DOREES = [(87.23, -.745),"); ch("(76.0, -.80), (82.0, -.77), (88.2, -.77), (89.5, -.80), (91.4, -.83)", "(76.0, -.82), (80.0, -.87), (88.2, -.87), (89.8, -.85), (91.4, -.83)")
# tour 3, suite : section du montant arriere relevee sur trois photos calees : le chant s'ouvre peu (.14, la direction ou part la porte), son arete est nette et proche du bord
ch("PENTE_C = [(0.0, .25), (40.0, .43), (41.0, .45), (55.5, .45), (57.4, .37), (59.2, .26), (60.2, .0),", "PENTE_C = [(0.0, .25), (40.0, .43), (41.0, .45), (42.6, .42), (45.2, .20), (47.0, .13), (57.4, .13), (59.2, .11), (60.2, .0),")
ch("(42.8, -2.0, -3.3), (46.0, -2.05, -3.4), (50.0, -2.05, -3.4), (56.6, -2.0, -3.42), (59.0, -1.6, -3.34),", "(42.8, -1.95, -3.3), (46.0, -1.30, -3.4), (50.0, -1.15, -3.4), (56.6, -1.15, -3.42), (59.0, -1.05, -3.34),")
ch("f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.55, .32]))", "f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.28, .32]))")
ch('"PP_PENE_AR": [(2.16, .80, .42, .09, 0.0), (2.10, .28, .90, .06, -.12)]', '"PP_PENE_AR": [(2.16, .84, .84, .10, 0.0), (2.16, .52, 1.08, .10, -.125)]')
# panneau sous l'accoudoir : son bord arriere tourne en grand rayon vers la paroi sombre [M] n330kt_ml_pil
ch("x - x_mp(y, a), .14)", "x - x_mp(y, a), .45)")
# trois raccords demandes par la coque du poste (A_LIRE_MAINTENANT, 7 h)
ch("def habillage():\n", """REPLI_S, REPLI_M = np.arange(90.0, 101.01, .5), [1.0, 0.991, 0.97, 0.93, 0.868, 0.8, 0.721, 0.645, 0.592, 0.545, 0.488, 0.455, 0.466, 0.509, 0.6, 0.686, 0.765, 0.832, 0.892, 0.935, 0.965, 0.988, 1.0]          # la joue de la casquette passe devant l'habillage : entre 90 et 101 il est moins profond


def repli_(s, d):
    \"\"\"profondeur d de l'habillage a l'abscisse s, ramenee vers la peau en face de la joue gauche de la casquette\"\"\"
    return -.88 + (d + .88) * np.interp(tr_(s), REPLI_S, REPLI_M)


def habillage():
""")
ch("PR = retour(habit(s), K.point(au(s)[0])[:, 1]); return file_", "PR = retour(habit(s), K.point(au(s)[0])[:, 1]); PR[..., 1] = repli_(s[:, None], PR[..., 1]); return file_")
ch("z = np.linspace(c - 1.6, c + 1.6, 4); p = p + file_(z, [(.10, -.84)", "z = np.linspace(c - 1.6, c + 1.6, 6); G = np.array([(.10, -.84)")
ch('(.16, -1.33), (.16, -.84)], "fond_vis")', '(.16, -1.33), (.16, -.84)]); PR = np.repeat(G[None], len(z), 0); PR[..., 1] = np.where(PR[..., 1] < -.88, repli_(z[:, None], PR[..., 1]), PR[..., 1]); p = p + file_(z, PR, "fond_vis")')
# joue arriere et seuil : le siege du pilote occupe x 18,75 a 21,06 ; rien de la porte n'y entre
ch("yh = F.Y_TABLETTE + .15; xi = F.X_BAS\n", "yh = F.Y_TABLETTE + .15\n")
ch("TOUR + BAS[0])):                                               # a l'avant, la joue", "TOUR + BAS[0])):\n        xi = F.X_BAS if a > 60 else X_SIEGE + .15                                            # a l'avant, la joue")
ch("MUR_AV_A, MUR_AV_X = ", "X_SIEGE = 21.40                                                                      # bord exterieur du siege du pilote plus un jeu de 8 mm\nMUR_AV_A, MUR_AV_X = ")
ch("xe = P[:, 0]; n = len(a); y = Y_SEUIL; V = []", "xe = P[:, 0]; n = len(a); y = Y_SEUIL; V = []; xs = np.interp(a, [-126.3, -125.3], [X_SIEGE, X_SEUIL]); k = np.clip((-125.3 - a) / 1.0, 0, 1); yl = (y - .34) * (1 - k) - 12.30 * k; y2 = (y - .12) * (1 - k) - 12.24 * k; xb = F.X_BAS - .15          # le seuil recule devant le siege, puis descend dessous")
ch("s = np.linspace(TOUR + BAS[0] - .22, TOUR + BAS[1] + .22, 12); q, w, _ = au(s, .02)", "s = np.linspace(TOUR + BAS[0] - .22, TOUR + BAS[1] + .22, 22); q, w, _ = au(s, .02)")
ch("((xe, y), (X_SEUIL + .06, y), (X_SEUIL, y - .06), (X_SEUIL, y - .34), (X_SEUIL + .06, y - .34), (X_SEUIL + .06, y - .10), (xe, y - .05))", "((xe, y), (xs + .06, y), (xs, y - .06), (xs, yl), (xs + .06, yl), (xs + .06, y - .10), (xe, y - .05))")
ch("((X_SEUIL - .01, y - .12), (F.X_BAS - .15, y - .12), (F.X_BAS - .15, y - .95), (F.X_BAS - .01, y - .95), (F.X_BAS - .01, y - .20), (X_SEUIL - .01, y - .20)): V.append(np.stack([np.full(n, x),", "((xs - .01, y2), (xb, y2), (xb, y - .95), (xb + .14, y - .95), (xb + .14, y2 - .08), (xs - .01, y2 - .08)): V.append(np.stack([np.broadcast_to(x, n),")
# coques ouvertes voulues : decalcomanies, bandes, et coques dont le dos est contre une autre piece (jamais vu : outils/jamais_vues.py)
ch("        if q is None or nom in q: L += f()\n    return L", '''        if q is None or nom in q: L += f()
    for o in L:
        if o["nom"] in ("PP_BAGUE_BOUTON", "PP_BORDS_EMBRASURE", "PP_BOUCHE_AIR", "PP_COUTURES", "PP_COUTURE_ACC", "PP_LISERE", "PP_TIRETTE"): o.setdefault("ouvert", 1)          # bandes, et coques dont le dos est colle a la garniture
    return L''')
# doigts des penes : un metal brosse clair se voit au fond du noir, un miroir n'y renvoie que du noir
ch('X.enveloppe([(*p, r), (*q, s)], 10), -e, e, ch, "acier_poli")', 'X.enveloppe([(*p, r), (*q, s)], 10), -e, e, ch, "alu_brosse")'); ch('-.092, .092, .015, "acier_poli")', '-.092, .092, .015, "alu_brosse")')
# montant avant de l'encadrement, repris sur n330kt_ml_pil et n330kt_XF : limite clair-sombre au ras de la platine du cordon, platine plus haute, bague alveolee a cheval sur la limite ; ferrure et tige de retenue basse
ch("Y_CLAIR_AV, Y_CLAIR_AR = 2.6, 12.62", "Y_CLAIR_AV, Y_CLAIR_AR = 2.28, 12.62")
ch('M = rep_chant(S_CORDON, -1.96, -.004) @ RX; fe = fe + X.bloc(X.rect(1.62, .44, .17, cy=-.02, pas=30)', 'M = rep_chant(s_y(1.32, False), -1.96, -.004) @ RX; fe = fe + X.bloc(X.rect(1.80, .44, .19, cy=-.02, pas=30)')
ch('X.bloc(X.rect(.33, .20, .02, cy=.18, pas=90), -.075, -.040, .005, "alu_brosse").T(M)', 'X.bloc(X.rect(.33, .20, .02, cx=S_CORDON - s_y(1.32, False), cy=.18, pas=90), -.075, -.040, .005, "alu_brosse").T(M)')
ch("[(-.46, .05, .02), (.46, .05, .02)], .065", "[(-.535, .05, .02), (.535, .05, .02)], .070")
ch("M = sur_cadre(s_y(2.35, False), -2.90); r0, r1", "M = sur_cadre(s_y(1.73, False), D_BAGUE); r0, r1")
# le meme montant est plus large vers la cabine : apres un pli a 3,1 in sous la peau il tourne et s'elargit vers le bas ; mesure sur les deux photos de N330KT calees l'une et l'autre dans notre repere (travail/cale_xf.py, tri_xf.py : elles s'accordent a 2 mm sur la platine, le trou du cordon et le bord clair)
i = S.index("HC = [("); j = S.index("\n", i); S = S[:i] + """_hc = lambda d3, d4, d5, d6: [(-.04, -2.10), (-.08, -2.20), (-.16, -2.45), (-.26, d3), (-.32, d4), (-.14, d5), (.23, d6), (.40, d6 + .05), (.78, -3.10), (1.15, -2.75)]
HC1, HC2, HC3 = _hc(-2.78, -3.08, -3.36, -3.60), _hc(-2.80, -3.14, -3.72, -4.25), _hc(-2.90, -3.30, -4.05, -4.70)                  # montant avant, a la hauteur des charnieres (y 7), a la limite claire (y 2,3), en bas""" + S[j:]
ch("(104.9, HC), (117.6, HC)", "(104.9, HC1), (110.0, HC2), (117.0, HC3)")
ch("ec=((S_CORDON,), .21, .17, 1.88)", "ec=((S_CORDON,), .21, .17, 2.45)")
ch("((-2.44, .20), (-2.38, .06), (-2.22, -.12), (-1.98, -.175), (-1.45, -.225)", "((-2.60, .20), (-2.56, .04), (-2.42, -.15), (-2.05, -.205), (-1.45, -.225)")
i = S.index("    M = sur_cadre(s_y(-2.05, False), -2.42)"); j = S.index("\n", i); S = S[:i] + "    p, t = support_tige(); fe = fe + p; L.append(t)" + S[j:]
ch("def x_fond(a):", "S_TIGE, D_SUP, D_BAGUE = (s_y(-4.19, False), -2.60), -2.62, -3.6                                    # tige basse : fente de la porte (abscisse, profondeur) ; profondeurs de la ferrure et de la bague alveolee sur l'encadrement\n\n\ndef x_fond(a):")
# une seule teinte pour tout le bas des parois, comme la cabine et la porte cabine : TBM_PAROI_BASSE
ch('PP, FU = "PORTE_PILOTE", "FUSELAGE"\n', 'PP, FU = "PORTE_PILOTE", "FUSELAGE"\nPAROI_BASSE = os.environ.get("TBM_PAROI_BASSE", "claire")          # choix du joueur, le meme qu\'en cabine : "claire", cuir beige gris ; "sombre", noir ebene comme F-HAHF, N330KT et N980\nFIN_BAS, FIN_MOULE = dict(claire=("z_cuir_paroi", "z_moule_paroi"), sombre=("z_cuir_ebene", "z_moule_ebene"))[PAROI_BASSE]\nPLI_CUIR = dict(claire="passepoil_clair", sombre="passepoil_sombre")[PAROI_BASSE]          # ligne du pli de l\'accoudoir : ton sur ton          # garniture basse et accoudoir ; bas des montants et joues\n')
ch('"PP_GARNITURE_BAS", tri[1], "garniture_noire"', '"PP_GARNITURE_BAS", tri[1], FIN_BAS'); ch('"PP_ACCOUDOIR", tri[2], "cuir_noir"', '"PP_ACCOUDOIR", tri[2], FIN_BAS')
ch('gr = gr + bande(a, b, "fond_vis",', 'gr = gr + bande(a, b, FIN_MOULE,'); ch('fo = fo + coque(np.stack(V, 1), "garniture_noire")', 'fo = fo + coque(np.stack(V, 1), FIN_MOULE)')
ch("Habillage gris presque noir du bas des deux montants, et joue sombre jusqu'à", "Habillage du bas des deux montants, dans la teinte du bas des parois, et joue jusqu'à")
open(M, "w", encoding="utf-8", newline="\n").write(S)
subprocess.run([sys.executable, "-X", "utf8", "-B", os.path.join(ICI, "..", "outils", "remplace.py"), M, os.path.join(ICI, "neuf1.py")], check=True)
S = open(M, encoding="utf-8").read(); print("restent sur C ou D :", re.findall(r'nom=("?[A-Za-z_]+"?), os_=[A-Za-z_"]+, atlas="[CD]"', S))
# dessins : le tamis des anneaux
S = open(os.path.join(ICI, "..", "avant", "dessins_fus_porte_pilote.py"), encoding="utf-8").read()
i = S.index("    # ---- pointe rouge sous l'arc"); j = S.index("    # ----", i + 20); S = S[:i] + S[j:]; S = re.sub(r"pp_hold_pointe_g=\([^)]*\), pp_hold_pointe_d=\([^)]*\)", "pp_tamis=(1.80, 1.80)", S); assert "hold_pointe" not in S, [l for l in S.splitlines() if "hold_pointe" in l]
ch("    # ---- placard 1 : limites d'emploi", '''    # ---- tamis noir des deux anneaux du raccord d'air : toile de fils croises, bord plein
    l, h = TAILLES["pp_tamis"]; t = Toile(l, h); a, b = t.p(-l / 2, h / 2), t.p(l / 2, -h / 2); t.d.ellipse([*a, *b], fill=(13, 13, 14, 255)); fil = Image.new("RGBA", t.im.size, vide); fd = ImageDraw.Draw(fil); pas, e = .072, .026
    for k in range(-40, 41):
        for sg, c in ((1, (70, 70, 72, 255)), (-1, (92, 92, 94, 255))): fd.line([t.p(k * pas * 1.4142 - sg * 2, -2), t.p(k * pas * 1.4142 + sg * 2, 2)], fill=c, width=round(e * q))
    m = Image.new("L", t.im.size, 0); r = .868; ImageDraw.Draw(m).ellipse([*t.p(-r, r), *t.p(r, -r)], fill=255); t.im.paste(fil, (0, 0), Image.composite(fil.getchannel("A"), Image.new("L", t.im.size, 0), m)); t.garde("pp_tamis"); t.garde("pp_tamis_cadre")

    # ---- placard 1 : limites d'emploi''')
open(D, "w", encoding="utf-8", newline="\n").write(S)
