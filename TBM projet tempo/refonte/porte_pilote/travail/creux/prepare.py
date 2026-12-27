# fabrique la copie d'essai : avant.py + poche_code.py, vitrage_avant.py + retouche -> src/ (copie de tout avion/src)
import os, shutil, sys
R="H:/TBM 980/TBM 960/TBM projet tempo/refonte/"; D=R+"porte_pilote/travail/creux/"
if not os.path.isdir(D+"src"): shutil.copytree(R+"avion/src", D+"src", ignore=shutil.ignore_patterns("__pycache__"))
def fait(src,dst,L):
    s=open(D+src,encoding="utf8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n")
    for a,b in L: assert s.count(a)==1,(a[:80],s.count(a)); s=s.replace(a,b)
    open(D+"src/fuselage/"+dst,"w",encoding="utf8",newline="").write(s.replace("\n",nl)); print("ok",dst,len(s))
fait("avant.py","pieces_fus_porte_pilote.py",[
 # levre du bord exterieur : elle recouvre l arete de la coque sur tout l oblique, decrochement compris, et se fond dans le chant au coin avant haut
 # la paroi de l embrasure se lit assez loin de la glace pour le coin haut avant, ou sa crete en est a 2,65 in : plus de saut a 3,2 in (le pli pres du voyant haut)
 ("    p = -r[4]; i = np.nonzero((np.abs(r[4]) < 3.2) & (r[2] < -.4) & (r[2] > -5.0))[0]\n    if len(i): p[i] = paroi5(r[:2, i].T, r[2, i], r[12, i])\n",
  "    p = -r[4]; i = np.nonzero((np.abs(r[4]) < W_FIN[1]) & (r[2] < -.4) & (r[2] > -5.0))[0]\n    if len(i): p[i] = loin_(paroi5(r[:2, i].T, r[2, i], r[12, i]), r[4, i])\n"),
 ("k = np.nonzero((V[:, 1] > 15.6) & (V[:, 2] > -140.5) & (r[2] < -1.25) &", "k = np.nonzero((r[2] < -1.25) &"),
 ('bout_fente(P, ("PP_PENE_HAUT", "PP_PENE_AV"), f_haut), .5,', 'bout_fente(P, ("PP_PENE_HAUT", "PP_PENE_AV"), f_haut), .1,'),
 ("e = le + x; d, d2 = face(e)", "e = le + x * (1 - .85 * eff); h = h + (.010 - .38 * rentre) * (h > -.02); d, d2 = face(e)"),
 ("def conge_paroi(P):\n","def sous_levre(P): r = REL(P); return (r[14] > -1.2) & (r[17] < .9) & (np.abs(r[14] - r[3] - .22) < .22) & (levre_(r)[2] < .3)          # nappe sous la baguette du bord : sans facette qui la perce\n\n\ndef conge_paroi(P):\n"),
 ("f = i2(f, np.minimum(d - r[12], 1.22 - w), .02); f = f if nu else i2(f, -fente_air","f = i2(f, np.minimum(d - r[12] + .03, 1.22 - w), .02); f = f if nu else i2(f, -fente_air"),          # le bord moule reste sous la bague exacte de bords_embrasure
 ('    """entaille sous le renfoncement : la palette du marchepied replie y passe"""\n    x, y, a = P.T; return np.maximum(np.maximum(np.abs(a + 121.2) - 2.12, y + 9.84), 21.12 - x)\n',
  '    """bord bas du panneau avant, droit d\'un bout a l\'autre a -10.0 : il passe .11 in au-dessus de la palette du marchepied replie"""\n    return P[:, 1] + 10.0\n'),
 ('    for g in LOGE_BAS + [f_palette]: f = np.maximum(f, -g(P))\n',
  '    f = i2(f, -f_palette(P), .12)\n    for g in LOGE_BAS: f = np.maximum(f, -g(P))\n'),
 (', (lambda P: f(P, 6), f_palette, 0)]',
  ']'),
 ('c = i2(i2(i2(A_MP - a, y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - X_ALCOVE, .10)',
  'c = i2(i2(i2(i2(A_MP - a, lv - y, .42), y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - X_ALCOVE, .10)'),
 ('    """plaque argentee au fond de l\'alcove ou se range le marchepied : tole plate polie a coins ronds, posee a plat, quatre vis [P] ref_t980_bas (N330KT) [O] fait 79"""',
  '    """fond de la niche ou se range le marchepied : haut sombre, bande basse de metal brosse terne, au bord inferieur brillant, sans vis en facade [P] ref_t980_bas (N330KT) [O] fait 79"""'),
 ('(X_ALCOVE, -1.50, -122.38)',
  '(X_ALCOVE, -1.60, -122.05)'),
 ('p = X.bloc(X.rect(4.86, 3.24, .32, pas=22), -.03, .062, .022, "alu_poli_ext") + tetes(np.eye(4), [(x, y, .058) for x in (-2.12, 2.12) for y in (-1.30, 1.30)], .115, "visserie", 10)',
  'p = X.bloc(X.rect(4.90, 1.50, .16, cy=-.75, pas=30), -.03, .075, .022, "gris_radiateur") + X.bloc(X.rect(4.70, .10, .045, cy=-1.44, pas=45), .05, .125, .02, "alu_poli_ext") + X.bloc(X.rect(4.96, 1.90, .10, cy=.92, pas=45), -.03, .020, .008, "noir_mat")'),
 ("Plaque argentée au fond de l'alcôve où se range le marchepied : tôle plate polie, quatre vis",
  'Fond de la niche où se range le marchepied : haut sombre, bande basse en métal brossé terne au bord brillant'),
 ('file_(s, PR, "cadre_porte_gris", True), 85), nom="PP_JOINT_TUBE"',
  'file_(s, PR, "fonte_grise", True), 85), nom="PP_JOINT_TUBE"'),
 ('+ rainure_av() + rainure_acc(), ',
  '+ rainure_av(), '),
 ('RB.ruban(P, N, PLI_CUIR, section=RB.plat(.045), leve=.009)',
  'RB.ruban(P, N, PLI_CUIR, section=RB.plat(.045), leve=-.045)'),
 ('anneau_(R["anneau"], .12); tamis(R["anneau"], ',
  'anneau_(R["anneau"] @ tra(0, 0, -ENF_VU), .12); tamis(R["anneau"] @ tra(0, 0, -ENF_VU), '),
 ('TROUS_BAS.append(fente_(M, 2 * AN_T + .46, 2 * AN_T + .46, .20)); TROUS_BAS.append(fente_(M, 2 * AN_R + .06, 2 * AN_R + .06, 0.0))',
  'TROUS_BAS.append(fente_(M, 2 * AN_T + .46, 2 * AN_T + .46, .20 + ENF_VU)); TROUS_BAS.append(fente_(M, 2 * AN_R + .13, 2 * AN_R + .13, ENF_VU))'),
 ('ENF_AN = .16  ',
  "ENF_VU = .095                                                                        # l'anneau de la porte est noye d'autant dans son logement : sa tranche claire ne depasse plus du bord, vue de la cabine\nENF_AN = .16  "),
 ('an(0, .126), an(.009, .148), an(.026, .162), an(.050, .168)]), "chrome"), 42)',
  'an(0, .100), an(.012, .130), an(.036, .154), an(.070, .167), an(.110, .171)]), "inox"), 42)'),
 ('(zm + .085, .82, .90, 1), (zm + .03, .885, .90, 1), (zm + .008, .94, .94, 1)',
  '(zm + .115, .80, .92, 1), (zm + .080, .865, .92, 1), (zm + .038, .915, .93, 1), (zm + .008, .935, .94, 1)'),
 ("lame plate a bouts ronds, plus large vers l'axe : face miroir, chanfrein poli",
  "lame plate a bouts ronds, plus large vers l'axe : face satinee, arete ronde"),
 ('f = c2(f, bout_acc(P), .05)',
  'f = i2(f, bout_acc(P), .30)'),
 (', (lambda P: f(P, 5), bout_acc, .05)',
  ''),
 ('np.where(bord_vif(P, lambda q: f_bas(q, 4), f_poche, CH_BAS), .5, 1.0)',
  "np.where(bord_vif(P, lambda q: f_bas(q, 4), f_poche, CH_BAS), .5, np.where(bord_voyant(P, [_REP['anneau']], AN_R + .065, f_bas), .35, np.where(chant_vu(P, False), .55, 1.0)))"),
 ('def cache_haut(',
  "def chant_vu(P, clair): r = REL(P); t = tronc(r, clair); return (np.maximum(np.abs(t[0]), np.abs(t[1])) < .42) & ((P[:, 1] < -6.0) | (P[:, 2] < -139.0) | clair & (r[17] > .01) & (r[17] < .995))          # tournant de la face vers le chant, en bas et a l'arriere\n\n\ndef cache_haut("),
 ('def x_fond(a): return np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])',
  'def x_fond(a): return pch(a, [(-141.0, 24.05), (-136.0, 23.92), (-132.4, 23.74), (-125.0, 23.66), (-116.0, 23.45)])'),
 ('np.interp(a, [-141.0, -132.0, -127.0, -122.0, -118.5], [23.0, 22.95, 22.87, 22.6, 22.3])',
  'pch(a, [(-141.0, 23.0), (-132.0, 22.95), (-127.0, 22.87), (-122.0, 22.6), (-118.5, 22.3)])'),
 ('def AV_ACC(a): return np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34])',
  'def AV_ACC(a): return pch(a, [(-131.0, .10), (-125.0, .24), (-121.0, .24), (-119.8, .34)])'),
 ('.75, 1.0))), 50.0, exactes_(f_acc)), nom="PP_ACCOUDOIR"',
  '.75, 1.0))), 50.0, normales_dessus(exactes_(f_acc))), nom="PP_ACCOUDOIR"'),
 (', 50.0, exactes_(f_bas)), nom="PP_GARNITURE_BAS"',
  ', 50.0, normales_nappe(normales_reperes(exactes_(f_bas), f_bas, (\'voyant_levier\',)), False)), nom="PP_GARNITURE_BAS"'),
 ("def chant_vu(P, clair):","def bout_levre(P): r = REL(P); A, B, _ = levre_(r); return (r[14] > -1.6) & (r[0] < 20) & (r[17] > .001) & (r[17] < .99) & (np.maximum(np.abs(A), np.abs(B)) < .40)          # la ou la levre se fond dans le chant\n\n\ndef chant_vu(P, clair):"),
 ("- AN_R - .07, q[:, 2], .06)","- AN_R - .17 + .100 * np.exp(-((((np.degrees(np.arctan2(q[:, 1], q[:, 0])) - 188.0 + 180.0) % 360.0 - 180.0) / 34.0) ** 4)), q[:, 2], .06)"),
 ('ch, fa, dos = tronc(r, True); f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.28, .32]));','ch, fa, dos = tronc(r, True); ch = ch + .06 * np.exp(-((P - [18.3, 26.9, -144.8]) ** 2).sum(1) / 1.1 ** 2);          # rentre de .06 : ce coin frottait l habillage a un cinquieme de l ouverture\n    f = i2(ch, fa, np.interp(P[:, 2], [-143.2, -139.5], [.28, .32]));'),
 ("def paroi(r):\n",'W_FIN = (3.5, 4.8)                                                                    # de la paroi exacte a la simple distance a la glace\n\n\ndef loin_(p, w): b = lisse_(np.abs(w), *W_FIN); return p * (1 - b) - w * b\n\n\ndef paroi(r):\n'),
 ("k = np.nonzero((b != 0) & (np.abs(r[4]) < 3.2) & (r[2] > -5.0))[0]\n    if len(k): p[k] = paroi5(r[:2, k].T + b[k, None] * au([82.0])[1], r[2, k], r[12, k]) ",
  "k = np.nonzero((b != 0) & (np.abs(r[4]) < W_FIN[1]) & (r[2] > -5.0))[0]\n    if len(k): p[k] = loin_(paroi5(r[:2, k].T + b[k, None] * au([82.0])[1], r[2, k], r[12, k]), r[4, k]) "),
 ([x for x in open(D+"avant.py",encoding="utf8").read().split("\n") if x.startswith("BORD_COQUE =")][0]+"\n", ""),
 ("JEU_LEVRE, EP_LEVRE = .098, .138                                                     # 2,5 mm de jeu le long de la face ; 3,5 mm d'epaisseur",
  "EP_LEVRE = .138                                                                      # 3,5 mm d'epaisseur\nLEVRE_H = [(69.2, 0.9, 3.46), (70.2, 1.25, 3.46), (71.0, 1.42, 3.45), (71.8, 1.43, 3.43), (72.5, 1.36, 3.41), (73.2, 1.05, 3.36), (74.0, 0.7, 3.25), (74.8, 0.5, 3.13), (75.6, 0.4, 3.06), (77.0, 0.35, 3.02), (80.0, 0.34, 3.02), (89.8, 0.34, 3.03), (90.0, 0.345, 3.02), (91.0, 0.349, 2.96), (92.0, 0.353, 2.8), (92.6, 0.377, 2.67), (93.2, 0.412, 2.54), (93.8, 0.425, 2.43), (94.4, 0.312, 2.42), (95.0, 0.091, 2.44), (95.6, -0.356, 2.52), (96.2, -0.726, 2.64), (96.8, -0.986, 2.76), (97.4, -1.135, 2.88), (98.0, -1.35, 3.0), (98.7, -1.35, 3.11), (99.4, -1.35, 3.2), (100.2, -1.35, 3.3)]          # bout de la levre le long du contour : (abscisse, avancee, profondeur sous la peau) ; elle depasse l'arete de la coque vers l'interieur de la cabine, et sa tranche est parallele au premier mouvement de la porte : le jeu, .07 in, reste le meme et ne montre pas de noir\nFONDU_AV = (94.2, 99.8)                                                               # la levre s'epaissit et se fond dans le chant : une seule nappe du montant oblique a la limite sombre [M] t980_pilote_z"),
 ("D_BRIDE, BORD_COQUE, [v for","D_BRIDE, LEVRE_H, [v for"), ("[PROF, 21, JEU_LEVRE]","[PROF, 22, *FONDU_AV]"),
 ('"le", "pl", "kl"); NC = 17','"le", "pl", "kl", "tl"); NC = 18'),
 ("bs = np.array(BORD_COQUE).T; fin = 1 - lisse_(s, 94.6, 96.2); le = np.interp(s, bs[0], bs[1]) - JEU_LEVRE * np.interp(s, [92.7, 94.0], [.84, 1.45]) - 1.1 * (1 - fin) - 3.0 * (1 - lisse_(s, 71.6, 72.6)); kl = lisse_(s, 71.4, 74.4) * fin ",
  "bs = np.array(LEVRE_H).T; tl = lisse_(s, *FONDU_AV); le = pch(s, list(zip(bs[0], bs[1]))) - 4.0 * (1 - lisse_(s, 69.2, 69.9)); kl = lisse_(s, 70.6, 72.2) * (1 - tl) "),
 ("flou(-np.interp(s, bs[0], bs[2]).reshape(f), 2).ravel(), kl], 1)","flou(-np.interp(s, bs[0], bs[2]).reshape(f), 2).ravel(), kl, tl], 1)"),
 ('D, m = face_c(r); return (D - r[2]) / m, (r[3] - r[14] + .10) * .85, (r[2] - D) / m - EP_LEVRE ',
  'D, m = face_c(r); t = r[17]; A, B, C_ = (D - r[2]) / m, (r[3] - r[14] + .02 + .08 * lisse_(r[1], -135.2, -133.2)) * .85, (r[2] - D) / m - EP_LEVRE; k = np.nonzero(t > 0)[0]\n    if len(k): B[k] = (1 - t[k]) * B[k] + t[k] * tronc(r[:, k], True)[0]; C_[k] -= 3.0 * t[k] ** 1.5\n    return A, B, C_ '),
 ("k = np.nonzero((r[14] > -1.2) & (r[3] > -1.6))[0]\n    if len(k): A, B_, C_ = levre_(r[:, k]); f[k] = u2(f[k], np.maximum(np.maximum(np.maximum(A, B_), C_), -1.35 - r[3, k])",
  "k = np.nonzero(((r[14] > -1.2) | (r[17] > .01)) & (r[3] > -2.6) & (r[17] < .999))[0]\n    if len(k): A, B_, C_ = levre_(r[:, k]); f[k] = u2(f[k], np.maximum(np.maximum(i2(A, B_, .32 * r[17, k]), C_), -2.3 - r[3, k])"),
 ("np.where((r[14] > -1.2) & (r[3] > -1.6), levre_(r)[1], 9.0)","np.where((r[14] > -1.2) & (r[3] > -1.6) & (r[17] < .10), levre_(r)[1], 9.0)"),
 ("S_ = np.r_[72.9, 73.4, 74.0, 74.7, 75.5, np.arange(76.6, 90.5, 1.55), 91.0, 91.6, 92.2, 92.8, 93.4, 94.0, 94.6, 95.2]; q, w, _ = au(S_); n = len(S_)",
  "S_ = np.r_[71.0, 71.4, 71.8, 72.2, 72.6, 73.0, 73.4, 73.8, 74.3, 74.9, 75.6, np.arange(76.6, 88.5, 1.9), 88.9, 89.5, 90.0, 90.5, 91.0, 91.5, 92.0, 92.5, 93.0, 93.4, 93.8, 94.2, 94.6]; q, w, _ = au(S_); n = len(S_); rentre = np.interp(S_, [71.0, 72.6, 91.5, 93.0, 94.0, 94.6], [.22, 0, 0, .05, .09, .22]); eff = np.maximum(lisse_(S_, 90.5, 94.6), 1 - lisse_(S_, 71.0, 73.4))"),
 ("r = REL(K.point(q + .25 * w, -2.8)); le = r[14]; G = []","r = REL(K.point(q + .25 * w, -2.8)); le = r[14] - rentre; G = []          # les deux bouts rentrent dans le volume moule"),
 # prise de main : silhouette de la photo du joueur, dans l emprise du dessin technique
 ("""PM_H, PM_C, PM_Q = .22, .08, (1.95, 2.75, 1.75)                                       # saillie du bossage, creux derriere lui ; milieu le long du montant, demi-longueur, dont fondu
""", """PM_H, PM_Q = 1.10, (-1.15, 4.68)                                                       # saillie du bossage ; bouts le long du montant [O] g980_pil : 5,5 in sur .77, de -1.0 a 4.4 [M] t980_pilote_z : plis des bouts a -.6 et 4.7
PM_F = [(-1, 0), (0, 0), (.035, .16), (.075, .56), (.115, .86), (.15, .97), (.19, 1.0), (.79, 1.0), (.86, .92), (.915, .64), (.96, .22), (1.0, 0), (2, 0)]          # silhouette le long du montant : rampe courte et raide a coin rond, long bord droit de 3,5 in parallele au montant [O] g980_pil, bout bas court et rond [M] photo du joueur du 25/12 (930_prise_de_main_silhouette), calee sur la porte
PM_D = (-2.56, -1.00)                                                                 # profondeurs ou le dessous quitte sa pleine saillie, puis retrouve la paroi devant la glace : entre les deux, la face qui porte la poche
"""),
 ("""    return 1 - lisse_(np.abs(q - PM_Q[0]), PM_Q[1] - PM_Q[2], PM_Q[1])
""","""    return pch((q - PM_Q[0]) / (PM_Q[1] - PM_Q[0]), PM_F)
"""),
 ("""k = np.nonzero((np.abs(q - PM_Q[0]) < PM_Q[1]) & (v > -3.5)""","""k = np.nonzero((q > PM_Q[0]) & (q < PM_Q[1]) & (v > -3.5)"""),
 ("""    if len(k): c = lambda x, l: np.where(np.abs(x) < l, np.cos(np.clip(x / l, -1, 1) * PI_ / 2) ** 2, 0.0); d = r[2, k]; b[k] = fond_pm(q[k]) * (PM_H * (1 - lisse_(d, -2.45, -1.25)) - PM_C * c(d + 1.70, .48))
""","""    if len(k): t = np.clip((r[2, k] - PM_D[0]) / (PM_D[1] - PM_D[0]), 0, 1); b[k] = PM_H * fond_pm(q[k]) * (1 - np.interp(t, _PMT, _PMV))
"""),
 ("""def bosse_pm(P, r):""","""_PMT = np.linspace(0, 1, 201); _PMV = np.cumsum(np.interp(_PMT, [0, .2, .8, 1], [0, 1, 1, 0])); _PMV = (_PMV - _PMV[0]) / (_PMV[-1] - _PMV[0])          # face droite entre deux conges


def bosse_pm(P, r):"""),
 ("(r[2] > -4.4) & (r[2] < -1.2) & (P", "(r[2] > -4.4) & (r[2] < -.98) & (P"),
 ("vers la glace ; negative dans le creux", "vers la glace"),
 ("""f = i2(f, np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d, 1.22 - w), -q - .20), .03)""","""f = i2(f, np.minimum(np.minimum(2.39 - 4 * np.maximum(0, .35 - pw) - .573 * w + .819 * d + PM_V * fond_pm(qv(P)[0]) * montant_(P), 1.22 - w), peau_pm(P, q, fa)), .03)"""),
 ("""def paroi_m(P, r):""","""def peau_pm(P, q, fa):
    \"\"\"positif a plus de .2 in sous la paroi ; dans la prise de main, sous sa face cote siege aussi : le vide de la poche ne la perce pas\"\"\"
    e = -q - .20; w = fond_pm(qv(P)[0]) * montant_(P); k = np.nonzero(w > .002)[0]
    if len(k): e[k] = np.minimum(e[k], -i2(fa[k], q[k], .24 + .18 * w[k]) - .20 + .5 * (1 - lisse_(w[k], 0, .06)))
    return e


def paroi_m(P, r):"""),
 ("""def montant_(P):""","""PM_V = .10                                                                            # le plein de la garniture recule d'autant au droit de la prise : place de la poche


def montant_(P):"""),
 ("""- .573 * w + .819 * d, 1.22 - w), -q - .20); l =""","""- .573 * w + .819 * d + PM_V * fond_pm(qv(P)[0]) * montant_(P), 1.22 - w), peau_pm(P, q, fa)); l ="""),
("def repare(me):", open(D+"poche_code.py",encoding="utf8").read()+"def repare(me):"),
 ("soin=None, serre=()):\n","soin=None, serre=(), greffe=None):\n"),
 ("v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data;","V, F_ = greffe(V, F_) if greffe else (V, F_); v = bpy.data.meshes.new(nom); v.from_pydata(V.tolist(), [], F_.tolist()); a = o.data;"),
 ("np.where((np.abs(bosse_pm(P, REL(P))) > .01) |","np.where((bosse_pm(P, REL(P)) > .01) & (fond_pm(qv(P)[0]) < .985), .12, np.where(sous_levre(P), .3, np.where((np.abs(bosse_pm(P, REL(P))) > .01) |"),
 (".55, np.where(conge_paroi(P), .925, 1.0)))",".55, np.where(bout_levre(P), np.where(REL(P)[0] > 0, .06, .3), np.where(chant_vu(P, True), np.where(np.linalg.norm(P - _REP['voyants'][0][:3, 3], axis=1) < 1.4, .2, .5), np.where(conge_paroi(P), .925, 1.0)))))))"),
 ('def garnitures(quoi=("haut", "bas", "acc"), tri=(4760, 4330, 1800)):','def garnitures(quoi=("haut", "bas", "acc"), tri=(5500, 4330, 1800)):'),
 ("for g in TROUS_HAUT[-3:]]), 50.0, exactes_(f_haut, redresse)), nom=\"PP_GARNITURE_HAUT\"","for g in TROUS_HAUT[-3:]], greffe=greffe_poche), 50.0, normales_poche(normales_nappe(normales_reperes(exactes_(f_haut, redresse), f_haut, ('voyants',)), True))), nom=\"PP_GARNITURE_HAUT\"")])
fait("vitrage_avant.py","pieces_fus_vitrage.py",[(" + [(pr(e - .13), d * un) for e, d in FOND]; return couronne(k, np.stack([x for x, _ in X_], 1), np.stack([d for _, d in X_], 1), CREME)",
""" + [(pr(e - .13), d * un) for e, d in FOND]
    H_ = k.point(b); q, v = (H_[:, 2] + 129.2) * .809 - (H_[:, 1] - 22.2) * .588, (H_[:, 2] + 129.2) * .588 + (H_[:, 1] - 22.2) * .809; z = (q > -1.3) & (q < 5.2) & (v > -4); z = (z | np.roll(z, 1) | np.roll(z, -1))[:, None]          # au droit de la poche pour les doigts de la porte (pieces_fus_porte_pilote, PO_*) : la partie enterree sous la garniture s'arrete juste derriere la levre, qui ne change pas
    for i, e, d in ((4, .02, -.80), (5, .14, -.70), (6, .14, -.45)): X_[i] = (np.where(z, pr(e), X_[i][0]), np.where(z[:, 0], d, X_[i][1]))
    return couronne(k, np.stack([x for x, _ in X_], 1), np.stack([d for _, d in X_], 1), CREME)""")])
