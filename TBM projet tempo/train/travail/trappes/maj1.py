# -*- coding: utf-8 -*-
import re, io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def fonction(nom,texte):
    """Remplace une fonction de premier niveau par un nouveau texte."""
    global s
    m=re.search(r"^def %s\(.*?(?=^(?:def |# -----|[A-Z_]+\b.* = ))"%nom,s,re.S|re.M); assert m,nom; s=s[:m.start()]+texte.strip("\n")+"\n\n\n"+s[m.end():]

fonction("vis",'''
def vis(r=.125, h=.07, n=8, fin="cadmium_jaune"):
    """Vis a tete bombee avec son empreinte, base en z = 0."""
    return revolution([(-.02, 0), (-.02, r), (h * .55, r * .88), (h, r * .50), (h * .30, 0)], n, fin, seuil=50)


def hexa(plat, h, z0=0.0, fin="visserie"):
    """Petit six pans plein, arete superieure chanfreinee."""
    return bloc([polaire(plat / math.sqrt(3), 60 * k) for k in range(6)], z0, z0 + h, c=.075 * plat, fin=fin)
''')
fonction("boulon",'''
def boulon(plat, h, fil=0.0, sort=0.0, fin="visserie", rond=0.0, fin_fil=None, n=6):
    """Tete ou ecrou six pans, base en z = 0 ; rond : rayon de la rondelle ; fil, sort : rayon et depassement du bout filete."""
    e = .035 if rond else 0.0; p = hexa(plat, h, e - .02, fin)
    if rond: p = p + revolution([(-.02, 0), (-.02, rond), (e, rond), (e, 0)], 12, fin)
    if fil: z = e + h - .02; p = p + revolution([(z - .03, 0), (z - .03, fil), (z + sort - .03, fil), (z + sort, fil - .03), (z + sort, 0)], n, fin_fil or fin)
    return p
''')
fonction("mastic",'''
def mastic(r, h=.09, n=8): return revolution([(-.02, 0), (-.02, r), (h * .55, r * .86), (h, r * .58), (h, 0)], n, "mastic_noir", seuil=60)
''')
# lames de porte
ech('A(revolution([(-.02, 0), (-.02, .112), (.115, .112), (.135, .092), (.135, .056), (.07, .046), (.07, 0)], 12, "cadmium_jaune"), A0, at=(.55, -x, .172))','A(revolution([(-.02, 0), (-.02, .112), (.11, .112), (.135, .088), (.135, .055), (.07, 0)], 10, "cadmium_jaune"), A0, at=(.55, -x, .172))')
ech('A(revolution([(.03, 0), (.03, .16), (-.002, .15), (.006, .055), (.006, 0)], 9, NOIR), a, at=(.66, -x, 0))','A(revolution([(.03, 0), (.03, .16), (-.002, .15), (.010, 0)], 9, NOIR), a, at=(.66, -x, 0))')
ech('A(vis(.15, .06, 9, "acier_phosphate"), a, at=(.66, -x, .182))','A(vis(.15, .06, 8, "acier_phosphate"), a, at=(.66, -x, .182))')
ech('cercle(0, 0, r, 12, math.degrees(math.asin(.145 / r)), 360 + math.degrees(math.asin(.02 / r)))','cercle(0, 0, r, 10, math.degrees(math.asin(.145 / r)), 360 + math.degrees(math.asin(.02 / r)))')
# lames fixes
ech('cercle(0, 0, r, 12, t0, t1)','cercle(0, 0, r, 9, t0, t1)')
ech('A(mastic(.34, .10, 12) + boulon(','A(mastic(.34, .10, 10) + boulon(')
ech('else: A(vis(.15, .07, 9, "cadmium_jaune" if k == 0','else: A(vis(.15, .07, 8, "cadmium_jaune" if k == 0')
ech('14 if k == 0 else 12, "acier_poli")','12 if k == 0 else 10, "acier_poli")')
# joint
ech('P = []; n = 12; R_ = lambda r, z','P = []; n = 10; R_ = lambda r, z')
# equerre
ech('A(revolution([(.42, 0), (.42, .07), (.45, .10), (.66, .10), (.66, .13), (.72, .13), (.72, .10), (1.04, .10), (1.04, 0)], 12, "cadmium_jaune")','A(revolution([(.42, 0), (.42, .07), (.45, .10), (.66, .10), (.66, .13), (.72, .13), (.72, .10), (1.04, .10), (1.04, 0)], 9, "cadmium_jaune")')
ech('A(vis(.075, .045, 8, "cadmium_jaune"), at=(u, v, -2.96))','A(vis(.075, .045, 6, "cadmium_jaune"), at=(u, v, -2.96))')
# ferrure
fonction("ferrure",'''
def ferrure(c):
    """Base en U a quatre boulons noyes dans le mastic, deux bossages carres, axe acier avec tete, rondelle, ecrou et goupille [C]."""
    q = K.accroche(c); M = cadre(c, q[2], "DUV"); s = np.linalg.solve(M, np.r_[q, 1.0])[:3] - (0, 2.0, 1.80); P = []; A = lambda p, T=np.eye(4): P.append(p.T(T))           # axe de la chape en (0 ; 2,0 ; 1,80)
    A(bloc(rect(2.38, 1.83, .34, 0, 1.975, 45), 1.10, 1.412, c=.03, fin=BLANC))                                                                          # cale entre le plateau et la base [E]
    A(bloc(adouci([(-1.15, 1.10), (-.395, 1.10), (-.395, 2.23), (.395, 2.23), (.395, 1.10), (1.15, 1.10), (1.15, 2.85), (-1.15, 2.85)], [.36, .36, 0, 0, .36, .36, .30, .30], 30), 1.40, 1.50, c=.02, fin=BLANC))
    for g in (1, -1): A(bloc(rect(.84, .44, 0, g * .83, 2.0), 1.48, 1.99, c=.035, fin=BLANC))
    for x in (.785, -.785):
        for y in (1.44, 2.50): A(mastic(.27, .07) + hexa(.36, .20, 0, "acier_phosphate") + revolution([(.17, 0), (.17, .10), (.27, .10), (.27, 0)], 6, "acier_phosphate"), tra(x, y, 1.50))
    X = repere((0, 2.0, 1.80), (1, 0, 0), (0, 0, 1)); A(revolution([(-1.62, 0), (-1.62, .10), (-1.30, .10), (-1.30, .135), (1.24, .135), (1.24, 0)], 10, "acier_nu") + tige(1.235, 1.36, .195, 12, "acier_nu") + revolution([(-1.32, 0), (-1.32, .215), (-1.24, .215), (-1.24, 0)], 12, "visserie") + hexa(.34, .16, -1.475, "acier_nu"), X)
    A(goupille((-1.52, 1.78, 1.80), (0, 1, 0), .44, "acier_nu"))
    return somme(P).T(ouvre(c) @ M @ tra(*s))
''')
fonction("bielle",'''
def bielle(c):
    """Bielle de porte : languette articulee sur l'axe de la ferrure, rotule boulonnee, tige filetee et contre-ecrou, tube clair, bague, puis chape d'acier bruni autour du levier."""
    p0, p1 = K._pt(ouvre(c), K.accroche(c)), np.array(K.bout_manivelle(c, 0)); l = float(np.linalg.norm(p1 - p0)); z = (p1 - p0) / l; d = axe(c, A0)[1]; x = norme(d - (d @ z) * z); y = np.cross(z, x); y = y if y[0] * c > 0 else -y
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p0; P = []; A = lambda p, T=np.eye(4): P.append(p.T(M @ T))                     # x : axe de la ferrure ; y : dehors ; z : vers le levier
    A(bloc(rect(.46, .42, .05, .04, 0, 90), -.36, .36, c=.02, fin=BLANC, bas=.02), np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    A(bloc([(-.4375, .14), (.4375, .14), (.4375, .88), (.28, 1.04), (-.28, 1.04), (-.4375, .88)], .10, .28, c=.02, fin=BLANC), np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    Y = repere((0, 0, .72), (0, 1, 0), (0, 0, 1)); A(revolution([(-.10, 0), (-.10, .25), (-.08, .27), (.101, .27), (.101, 0)], 16, "acier_sombre") + revolution([(-.145, 0), (-.145, .15), (-.09, .185), (.09, .185), (.09, 0)], 12, BRUNI) + tige(.26, .42, .10, 8, "visserie") + hexa(.36, .16, .14).T(rot("X", 180)) + hexa(.36, .15, .265), Y)
    zt = l - 2.25; A(revolution([(.90, 0), (.90, .105), (1.80, .105), (1.80, 0)], 10, "acier_phosphate") + hexa(.36, .17, 1.58))
    A(revolution([(1.76, 0), (1.76, .125), (1.94, .18), (zt - .10, .18), (zt + .02, .15), (zt + .02, 0)], 16, "soute_blanc") + revolution([(zt, 0), (zt, .215), (zt + .11, .215), (zt + .11, 0)], 16, "visserie") + hexa(.40, .15, zt + .10, "acier_phosphate") + revolution([(zt + .20, 0), (zt + .20, .155), (l - 1.16, .155), (l - 1.0, .21), (l - .74, .21), (l - .74, 0)], 14, BRUNI))
    w = norme(np.array([1.0, 0, 0]) - z[0] * z); C = np.eye(4); C[:3, 0], C[:3, 1], C[:3, 2], C[:3, 3] = np.cross(w, z), z, w, p1; B = lambda p: P.append(p.T(C)); q = [(-.20, -.66), (.20, -.66)] + cercle(0, 0, .23, 7, -10, 190)      # chape : axe parallele au levier
    B(bloc(q, .205, .305, c=.02, fin=BRUNI)); B(bloc(q, .205, .305, c=.02, fin=BRUNI).T(np.diag([1, 1, -1, 1.0])))
    B(boite((-.19, .19), (-.78, -.52), (-.300, .300), fin=BRUNI, chanfrein=.04)); B(tige(-.29, .29, .12, 8, "acier_nu")); B(boulon(.34, .15, .10, .10, "visserie").T(tra(0, 0, .305))); B(boulon(.34, .16, 0, 0, "visserie").T(tra(0, 0, -.305) @ rot("X", 180)))
    return somme(P)
''')
s=re.sub(r"^def six_pans_retourne.*?\n\n\n","",s,flags=re.S|re.M)
fonction("arbre",'''
def arbre():
    """Tube blanc de l'arbre et ses deux embouts tournant dans les rotules des attaches."""
    p = revolution([(-3.95, 0), (-3.95, K.R_ARBRE), (3.95, K.R_ARBRE), (3.95, 0)], 32, "train_blanc")
    p = p + revolution([(-4.02, 0), (-4.02, .40), (-4.15, .40), (-4.17, .38), (-4.17, 0)], 24, "train_blanc") + revolution([(-4.16, 0), (-4.16, .29), (-4.60, .29), (-4.62, .27), (-4.62, .13), (-4.94, .13), (-4.96, .11), (-4.96, 0)], 16, "acier_poli")
    p = p + revolution([(4.02, 0), (4.02, .40), (4.15, .40), (4.17, .38), (4.17, 0)], 24, "train_blanc") + revolution([(4.16, 0), (4.16, .29), (4.84, .29), (4.86, .27), (4.86, .20), (5.02, .175), (5.02, .145), (5.24, .05), (5.24, 0)], 16, "acier_poli", seuil=30)
    return p.T(M_ARBRE)
''')
ech('"TRAPPE_BOUTS", triangles=1900','"TRAPPE_BOUTS", triangles=1300')
fonction("traversant",'''
def traversant(x, ang, r, tete="train_blanc", ecrou_="train_blanc"):
    """Boulon qui traverse le manchon et l'arbre : tete six pans du cote 'ang' (degres depuis le haut, vers l'avant), ecrou et bout filete en face."""
    d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0]); o = np.array([0, 0, x]); return boulon(.34, .15, fin=tete).T(repere(o + d * (r - .012), d, (0, 0, 1))) + boulon(.34, .19, .085, .13, ecrou_, 0, "visserie").T(repere(o - d * (r - .012), -d, (0, 0, 1)))
''')
fonction("boulons",'''
def boulons():
    """Boulonnerie de l'arbre : boulons des manchons, vis de butee et douilles d'acier bruni des petits leviers."""
    P = []
    for s in (1, -1): P += [traversant(s * 3.33, -10, .50), traversant(s * 3.64, 260, .50, "train_blanc", "visserie")]                # l'un suivant le petit levier, l'autre en travers [C]
    P += [traversant(-1.05, 0, .50, "train_blanc", "visserie"), traversant(-1.37, 90, .50), traversant(1.86, 0, .50), traversant(2.24, 280, .50, "train_blanc", "cadmium_jaune")]          # un ecrou dans le creux du levier, un ecrou dore dans la poche de la came [C]
    for s in (1, -1):
        o = E_B * .80 + [0, 0, s * X_B]; R = repere(o, N_B, (0, 0, 1)); P += [hexa(.38, .16, .30).T(R), hexa(.38, .18, .50).T(R), tige(.44, .52, .10, 6, "visserie").T(R), revolution([(-.72, 0), (-.72, .07), (-.68, .10), (-.24, .10), (-.24, 0)], 8, "acier_phosphate").T(R)]
        q = E_B * L_B + [0, 0, s * X_B]; D = repere(q, (0, 0, s), E_B); P += [revolution([(-.38, 0), (-.38, .15), (-.29, .17), (-.29, 0)], 10, "acier_nu").T(D), revolution([(-.30, 0), (-.30, .10), (.30, .10), (.30, 0)], 8, "acier_nu").T(D), revolution([(.29, 0), (.29, .17), (.375, .17), (.40, .14), (.40, 0)], 12, "acier_nu").T(D)]
        t = norme([-.97, -.24, 0]); T = repere(q, t, (0, 0, 1)); P += [extrusion(enveloppe([(0, 0, .17), (0, .40, .17)], 10), -.13, .13, fin="acier_phosphate").T(repere(q, (0, 0, 1), np.cross(t, (0, 0, 1)))), revolution([(.36, 0), (.36, .31), (.38, .33), (.42, .33), (.44, .31), (.44, .21), (1.86, .21), (1.86, .165), (1.55, .165), (1.55, 0)], 14, BRUNI, seuil=30).T(T)]
    return somme(P).T(M_ARBRE)
''')
fonction("levier",'''
def levier():
    """Levier droit : boitier triangulaire moule, creux ouvert vers la gauche, oeil au bout."""
    x0, x1 = X_LEV - .06, -.85; C = enveloppe([(0, 0, .47), (-RL, 0, .31)], 28); n = norme([-.62, 0, 2.75])                                      # le chant libre descend en biais du manchon vers l'oeil
    corps = S.inter(S.prisme(C, I4, x0, x1, .02), S.plan((-.52, 0, x1), n)); creux = S.prisme(adouci([(-.25, .385), (-.25, -.385), (-3.10, -.235), (-3.10, .235)], [0, 0, .12, .12]), I4, x0 + .12, 1.0, .03)
    f = S.union(S.moins(corps, creux, r=.015), S.cylindre((0, 0, x0), (0, 0, x1), .50, .025), S.cylindre((-RL, 0, x0 - .02), (-RL, 0, x0 + .14), .29, .015), r=.05); f = S.moins(f, S.cylindre((-RL, 0, -3), (-RL, 0, 1), .125, .0))
    return S.coule(f, (-RL - .4, -.6, x0 - .1), (.6, .6, x1 + .1), "TRAPPE_LEVIER_D", triangles=1000, fin="train_blanc", M=M_ARBRE, pas=.035)
''')
fonction("came",'''
def came():
    """Bras de came : canal en U ouvert en bas ou entre le galet de la jambe ; sa joue avant suit le lieu du galet, le galet la pousse et ferme les portes. Plaque pleine a gauche, joues echancrees a droite, poche avec son ecrou [C]."""
    y, av, ar = piste(); x0, x1, xm = 1.47, X_CAM + .05, X_CAM - .06; f = lambda t, Q, a, b, e: [(p, float(np.interp(-min(max(p, b), a), -y, Q)) + e) for p in t]
    fa = f((-1.35, -1.9, -2.4, -2.8, -3.2, -3.6, -3.95, -4.25, -4.55), av, -1.35, -4.55, .004); fa += [(-4.80, fa[-1][1] + .004), (-5.15, fa[-1][1] + .04)]; fr = f((-1.35, -2.2, -3.0, -3.8, -4.45), ar, -1.35, -4.45, -.05); e1, e2, e3 = .13, .11, .12
    c = np.array([-.60, fa[0][1] + e1 - .03]); L = np.linalg.norm(c); u = c / L; w = np.array([u[1], -u[0]]); b = math.asin(.47 / L); n = w * math.cos(b) + u * math.sin(b); g = np.array([-n[1], n[0]])                  # tangente commune au manchon et au coin avant du canal
    h = lambda da, e: (float(((.5 - e) - n[1] * da) / n[0]), da)                                                                              # ligne de l'aile superieure, a la profondeur e
    dehors = [(p, q + e1) for p, q in fa]; k = .09; m = fr[0][1] - e2
    aile = [h(.18, 0), h(dehors[0][1], 0)] + dehors + fa[::-1] + [h(fa[0][1], e3 + k), h(fa[0][1] - .03, e3 + .03), h(fa[0][1] - k, e3), h(fr[0][1] + k, e3), h(fr[0][1] + .03, e3 + .03), h(fr[0][1], e3 + k)] + fr + [(p, q - e2) for p, q in fr[::-1]] + [h(m, e3 + k), h(m - .03, e3 + .03), h(m - k, e3), h(.18, e3)]
    plaque = [h(dehors[0][1], 0)] + dehors + [(-5.05, 3.0)] + cercle(-RL, 0, .37, 5, 201, 268) + cercle(0, 0, .5, 8, 268, 360 + math.degrees(math.atan2(n[1], n[0])))
    R = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])                                                                       # (dy, -x) couche dans le plan des joues, epaisseur suivant da
    t1 = S.prisme([(-2.50, -1.30), (-2.56, -1.48), (-2.72, -1.68), (-2.95, -1.78), (-4.80, -1.78), (-5.40, -2.38), (-5.40, -1.30)], R, 3.35, 4.7, .0); t2 = S.prisme([(-1.95, -1.30), (-1.98, -1.62), (-2.08, -1.76), (-2.25, -1.81), (-4.15, -1.81), (-4.75, -2.30), (-4.75, -1.30)], R, 1.9, 3.12, .0)
    canal = S.moins(S.prisme(aile, I4, x0, x1 - .005, .02), t1, t2, S.cylindre((-1.6, 1.42, 1.44), (1.0, 1.42, 1.44), .46, .0), r=.02)
    ner = S.prisme([(-.44, .12), (-3.42, fr[3][1] - .02), (-3.30, fr[2][1] - .10), (-.30, .34)], I4, 2.05, x1 - .005, .02); col = S.cylindre((0, 0, 1.62), (0, 0, x1), .50, .025)
    f = S.union(S.union(S.prisme(plaque, I4, xm, x1, .02), canal, ner, r=.05), col, r=.04); f = S.moins(f, S.cylindre((-RL, 0, 0), (-RL, 0, 4), .125, .0))
    return S.coule(f, (-5.35, -.7, 1.35), (.65, 4.5, 2.95), "TRAPPE_CAME", triangles=2000, fin=BRUNI, M=M_ARBRE, pas=.04, zones=[(S.cylindre((0, 0, 1.5), (0, 0, 2.62), .515, .0), "train_blanc")])
''')
ech('BLANC, NOIR, ROUGE, LAQUE = "soute_blanc", "ventre_noir", "silicone_orange", "noir_brillant"','BLANC, NOIR, ROUGE, LAQUE, BRUNI = "soute_blanc", "ventre_noir", "silicone_orange", "noir_brillant", "acier_chaud"')
ech("vis de butée et douilles de bronze","vis de butée et douilles brunies")
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
