# -*- coding: utf-8 -*-
"""Deuxieme serie : fonctions entieres remplacees dans suite.txt."""
import io, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(ICI, "suite.txt"); s = io.open(S, encoding="utf-8").read()


def fonction(nom, corps):
    """Remplace la definition de premier niveau 'nom' par 'corps'."""
    global s
    m = re.search(r"^def %s\(.*?(?=^\S)" % re.escape(nom), s, re.S | re.M); assert m, nom
    s = s[:m.start()] + corps.strip("\n") + "\n\n\n" + s[m.end():]


def texte(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)


fonction("_butee", '''
def _butee(s):
    """Bloc d'acier visse au coin de la jupe : flanc de contact taille a 28 degres et perce, face avant rouge, aretes cassees."""
    n = np.array([.883, -.469]); u = np.array([.469, .883]); o = np.array([.278, -.148])

    def P(r, d): return tuple(o + u * r + n * d)
    c = adouci([(z, s * x) for x, z in (P(2.66, .02), P(3.32, .02), (1.94, 2.85), (2.17, 2.85), (2.17, 2.45), (1.80, 2.02))], .015, 95); a = np.array([s * P(3.02, 0)[0], 14.86, P(3.02, 0)[1]]); v = np.array(N_VIS[s])
    p = bloc(c, *Y_BUTEE, .015, "acier_nu", bas=.015).T(PXZ); p.m = ["rouge_vif" if min(p.v[i][2] for i in f) > 2.83 else m for f, m in zip(p.f, p.m)]
    b, t = objet(p.T(K.T2H), "butee"), objet(tige(-.2, .16, .095, 14, "bronze", 0).T(K.T2H @ repere(tuple(a), tuple(v), UY)), "trou"); booleen(b, [t]); jette(t); nettoie(b); deplie(b); return b
''')

fonction("butees", '''
def butees():
    p = Piece(); n = "acier_phosphate"
    for s in (1, -1):
        M = repere(_le_long(P_VIS[s], N_VIS[s], -.03), N_VIS[s], UY) @ rot("Z", 12)
        p = p + (revolution([(-.01, .10), (-.01, .235), (.048, .23), (.048, .10)], 16, n, ferme=True) + six_pans(.375, .165, fin=n, z0=.043) + revolution([(-.62, 0), (-.62, .11), (.06, .11)], 8, n)).T(M)
    return reunit("CORPS_BUTEES", _butee(1), _butee(-1), p)
''')

fonction("joint_jupe", '''
def joint_jupe():
    """Joint a levre, au ras de la bouche ; bord exterieur roussi par la rouille."""
    return revy([(14.475, 2.165), (14.462, 2.08), (14.53, 2.00), (14.465, 1.90), (14.728, 1.90), (14.728, 2.165)], 42, "caoutchouc_noir", ferme=True, fins=["joint_brun"] + ["caoutchouc_noir"] * 5)
''')

fonction("bague_bronze", '''
def bague_bronze():
    """Bague a collerette ou tourne le tube : cinq rainures de graisse dans l'alesage [C]."""
    ri, c = 1.362, []
    for i in range(5): c += [polaire(r, 72 * i + a) for r, a in ((ri, 0), (ri + .05, .5), (ri + .05, 6.0), (ri, 6.5))] + [polaire(ri, 72 * i + 6.5 + 65.5 * k / 6) for k in range(1, 6)]
    p = extrusion(cercle(0, 0, 1.865, 40), 14.98, 16.55, trous=[c], fin="bronze", fin_cote="bronze").T(AXEY)
    return p + revy([(14.77, 1.43), (14.77, 1.80), (14.81, 1.835), (15.00, 1.835), (15.00, 1.43)], 40, "bronze", ferme=True, fins=["joint_brun"] + ["bronze"] * 4)
''')

fonction("champ_bras", '''
def champ_bras():
    f = prisme(adouci(CONTOUR_BRAS, [.05, .05, .05, .05, .10, .25, .40, .60, .30, .05, .05, .05, .05, .4, .3, .05, .05, .05]), PYZ, -X_BRAS, X_BRAS, .035)
    # retour lateral vers la gauche, jusqu'a l'oeil du galet : dans le prolongement des faces du bras, grand conge dans l'angle, aretes basses abattues
    a = [(1.56, .44), (1.24, .44)] + [(1.24 - .56 * math.sin(math.radians(t)), 1.00 - .56 * math.cos(math.radians(t))) for t in (15, 30, 45, 60, 75)] + [(X_BRAS - .04, 1.10), (.2, 1.10), (.2, -.35), (1.56, -.35)]
    f = union(f, inter(prisme(a, MOEIL, -1.2, 1.2, .02), plan(_oe(0, .498, .49), _od(0, .125, 1)), plan(_oe(0, -.21, -.362), _od(0, -.17, -1)), plan(_oe(0, -.25, .425), _od(0, -.707, .707)), plan(_oe(0, -.29, -.28), _od(0, -.707, -.707)), r=.03))
    # fourche avant qui chevauche le patin de la fonderie
    f = moins(f, prisme(adouci([(15.60, -1.5), (15.60, -3.12), (18.9, -3.12), (18.9, -1.5)], .05), PYZ, -.445, .445, .0))
    # poche arriere : ouverte en haut et derriere, fond parallele a la face avant, bout en demi-cercle
    poche = prisme(adouci([(18.9, -3.34), (16.45, -3.34), (15.95, -3.62), (14.9, -4.28), (13.5, -6.2), (18.9, -6.2)], [0, .5, .5, 0, 0, 0]), PYZ, -.52, .52, .12)
    return moins(f, inter(poche, union(plan((0, 15.98, 0), (0, -1, 0)), cylindre((0, 15.98, -7), (0, 15.98, -2), .52, 0))))
''')

fonction("bras_galet", '''
def bras_galet():
    f = moins(champ_bras(), *[cylindre((-1, y, z), (1, y, z), .155, 0) for _, y, z in K.BRAS_GALET_T], cylindre((-1, YG, ZG), (2, YG, ZG), .20, 0))
    dedans = inter(cylindre((-.47, 17, -2.6), (.47, 17, -2.6), 1.9, 0), plan((0, 0, -3.02), (0, 0, -1)))
    return fonderie(f, (-.72, 13.6, -5.6), (1.65, 18.5, -2.0), "CORPS_BRAS_GALET", 2100, pas=.035, zones=[(dedans, "primaire_vert"), (cylindre((-1, YG, ZG), (2, YG, ZG), .21, 0), "primaire_vert")], vif=.015)


def marque_bras(): return relief("SU4624 22563-000-00", 1.72, .105, lambda x, y, z: (X_BRAS + z, 17.95 - x, -3.14 - y), .024, .016)
''')

fonction("boulons_galet", '''
def boulons_galet():
    """Deux boulons transversaux qui tiennent le bras sur le patin, et le boulon goupille qui bloque l'axe du galet."""
    n, v = "acier_phosphate", "visserie"; p = Piece(); ron = revolution([(-.012, .15), (-.012, .30), (.048, .295), (.048, .15)], 16, n, ferme=True)
    for k, (_, y, z) in enumerate(K.BRAS_GALET_T):
        G = repere((X_BRAS, y, z), UX, UY) @ rot("Z", 17 + 23 * k); D = repere((-X_BRAS, y, z), (-1, 0, 0), UY) @ rot("Z", 8 + 31 * k)
        p = p + (ron + six_pans(.50, .20, fin=n, z0=.043) + revolution([(-2 * X_BRAS - .43, 0), (-2 * X_BRAS - .43, .115), (-2 * X_BRAS - .40, .148), (.06, .148)], 10, n)).T(G) + (ron + six_pans(.50, .29, fin=n, z0=.043)).T(D)
    # boulon de l'axe : tete derriere en haut, ecrou a creneaux et goupille devant en bas [C]
    A = MOEIL @ tra(-.10, 0, .49) @ rot("Z", 10); B = MOEIL @ tra(-.10, 0, -.40) @ rot("X", 180) @ rot("X", -9.6) @ rot("Z", 22); r2 = revolution([(-.012, .11), (-.012, .235), (.035, .235), (.035, .11)], 14, v, ferme=True)
    p = p + (r2 + crenele(.4375, .27, .115, v).T(tra(0, 0, .035)) + revolution([(-.6, .118), (.37, .118), (.40, .09), (.40, 0)], 10, v)).T(A) + (r2 + six_pans(.4375, .17, fin=v, z0=.033)).T(B)
    g = balaye([(-.30, 0, .245), (.20, 0, .245), (.27, .02, .25), (.30, .03, .16), (.30, .035, .05)], .028, 6, v) + balaye([(.20, .02, .235), (.27, -.03, .24), (.33, -.05, .30), (.30, -.05, .40)], .024, 6, v)
    return p + (g + revolution([(-.035, .02), (-.035, .062), (.035, .062), (.035, .02)], 8, v, ferme=True).T(tra(-.32, 0, .245) @ rot("X", 90))).T(A)
''')

fonction("galet", '''
def galet():
    """Galet en tonneau qui pousse les bras de came de l'arbre des trappes ; tete d'axe claire au bout."""
    x, R, n = K.GALET_T[0], R_GALET, "caoutchouc_noir"
    p = revx([(x - .36, .22), (x - .36, .375), (x - .335, .41), (x - .19, .465), (x - .018, R), (x - .012, R - .012), (x + .012, R - .012), (x + .018, R), (x + .19, .465), (x + .335, .41), (x + .36, .375), (x + .36, .22)], YG, ZG, 30, n, ferme=True, fins=[n] * 4 + ["or_anodise"] * 3 + [n] * 5)
    p = p + revx([(-.61, 0), (-.61, .19), (x + .37, .19), (x + .37, .25), (x + .475, .25), (x + .50, .225), (x + .50, 0)], YG, ZG, 18, "acier_nu", fins=["acier_sombre"] * 2 + ["teflon"] * 4)
    return p + revx([(1.545, .195), (1.545, .30), (x - .355, .30), (x - .355, .195)], YG, ZG, 18, "primaire_vert", ferme=True)
''')

fonction("valve", '''
def valve():
    """Raccord rouge visse dans la paroi arriere de la jupe, sous le bras : embase six pans, coude, embout d'acier a bille tourne vers le bas."""
    x = -.10; M = repere((x, 15.60, 0), (0, 0, -1), UY); rg = "rouge_vif"
    p = (revolution([(2.0, .215), (2.36, .215), (2.36, .0)], 12, "acier_nu") + six_pans(.40, .13, fin=rg, z0=2.345) + revolution([(2.46, .155), (2.50, .172), (2.62, .172), (2.65, .15), (2.65, 0)], 14, rg)).T(M)
    b = np.array([x, 15.31, -3.10]); d = norme(np.array([0, -.62, -.40])); p = p + balaye(coude([(x, 15.60, -2.60), (x, 15.60, -2.88), tuple(b)], .16), .135, 12, rg)
    return p + (six_pans(.30, .10, fin=rg, z0=-.02) + revolution([(.07, .095), (.12, .105), (.17, .075), (.20, .075), (.225, .10), (.27, .105), (.31, .075), (.325, 0)], 12, "visserie", seuil=50)).T(repere(tuple(b - d * .05), d, UX))


# ================================================================== 10. plaques collees au dos du fut
def _tole(Q, ny, e=.022, bord=.012):
    """Plaque mince collee sur le fut, avec les memes facettes que l'etiquette posee dessus : l'image ne s'enfonce nulle part."""
    f = champ_corps(perce=False); l, h = Q["l"] - .006, Q["h"] - .006; nx = max(2, round(Q["l"] / .28)); X = (np.arange(nx + 1) / nx - .5) * l; Y = Q["y"] + (np.arange(ny + 1) / ny - .5) * h; S = np.arange(-3.0, -.6, .01); R = K.R_CORPS
    Z = np.zeros((ny + 1, nx + 1))
    for j, y in enumerate(Y):
        P = np.stack([np.repeat(X, len(S)), np.full(len(S) * (nx + 1), y), np.tile(S, nx + 1)], 1); d = f(P).reshape(nx + 1, -1); k = np.argmax(d < 0, axis=1); i = np.arange(nx + 1); Z[j] = S[k - 1] + d[i, k - 1] / (d[i, k - 1] - d[i, k]) * .01
    Z = Z - e / np.sqrt(np.maximum(1 - (X / (R + .01)) ** 2, .05)); g = bord / (X[1] - X[0]); Z[:, 0] += (Z[:, 0] - Z[:, 1]) * g; Z[:, -1] += (Z[:, -1] - Z[:, -2]) * g; X = X.copy(); X[0] -= bord; X[-1] += bord; Y = Y.copy(); Y[0] -= bord; Y[-1] += bord
    m = (nx + 1) * (ny + 1); V = [(X[i], Y[j], Z[j, i]) for j in range(ny + 1) for i in range(nx + 1)]; V += [(x, y, z + .045) for x, y, z in V]; I = lambda i, j: j * (nx + 1) + i; F, UV = [], []
    for j in range(ny):
        for i in range(nx):
            q = (I(i, j), I(i, j + 1), I(i + 1, j + 1), I(i + 1, j)); F.append(q); UV.append([(-V[t][0], V[t][1]) for t in q]); q = tuple(t + m for t in q[::-1]); F.append(q); UV.append([(V[t][0] + 10, V[t][1]) for t in q])
    T = [I(i, 0) for i in range(nx + 1)] + [I(nx, j) for j in range(1, ny + 1)] + [I(i, ny) for i in range(nx - 1, -1, -1)] + [I(0, j) for j in range(ny - 1, 0, -1)]; arc = 0.0
    for a, b in zip(T, T[1:] + T[:1]):
        l_ = math.dist(V[a], V[b]); F.append((a, b, b + m, a + m)); UV.append([(20 + arc, 0), (20 + arc + l_, 0), (20 + arc + l_, .045), (20 + arc, .045)]); arc += l_
    return Piece().ajoute(V, F, UV, "plaque_grise")


def plaques():
    a, b = _tole(PLAQUE_H, 3), _tole(PLAQUE_B, 1); b.m = ["joint_brun"] * len(b.m); return a + b
''')

texte('dict(nom="corps_amortisseur", sur="CORPS_FUT"', 'dict(nom="corps_amortisseur", sur="CORPS_PLAQUES"')
texte('dict(nom="corps_identification", sur="CORPS_FUT"', 'dict(nom="corps_identification", sur="CORPS_PLAQUES"')
texte('o=K.t(2.61, 26.52, 1.74), n=K.dt(0, -.677, .736), x=K.dt(1, 0, 0), l=1.40, h=.20,', 'o=K.t(2.20, 26.17, 1.416), n=K.dt(0, -.677, .736), x=K.dt(1, 0, 0), l=1.24, h=.18,')
texte('        d(boulons_galet(), "CORPS_BOULONS_GALET"', '        d(marque_bras(), "CORPS_MARQUE_BRAS", "Référence en relief du bras arrière", "[C]", _ecl(Z=-5), niv=1, ouvert=1),                       # meme raison\n        d(boulons_galet(), "CORPS_BOULONS_GALET"')
texte('        d(valve(), "CORPS_VALVE"', '        d(plaques(), "CORPS_PLAQUES", "Plaque métallique et étiquette collées derrière le fût", "[P] [C]", niv=3),\n        d(valve(), "CORPS_VALVE"')
# la plaque est definie avant son emploi dans DECORS : PLAQUE_H et PLAQUE_B restent au niveau du module
io.open(S, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
