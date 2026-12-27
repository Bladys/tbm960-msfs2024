"""Reecriture des petites pieces du module (budget et formes relevees par superposition)."""
import re
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read()


def bloc(debut, fin, neuf):
    """Remplace tout ce qui va de `debut` (inclus) a `fin` (exclu)."""
    global t
    i = t.index(debut); j = t.index(fin, i + len(debut)); t = t[:i] + neuf.strip("\n") + "\n\n\n" + t[j:]


# ------------------------------------------------------------------ outils
bloc("def vers_zx(P)", "# ------------------------------------------------------------------ boulonnerie", '''
def vers_zx(P): return [(z, x) for x, z in P]


# ------------------------------------------------------------------ plaques usinees : contours superposes, sans triangle perdu
def couvercle(contour, z, trous=(), fin="train_blanc", dec=0.0):
    """Face plane a percements."""
    e = extrusion(contour, 0, 1, trous, fin); n = len(contour) + sum(len(q) for q in trous); g = [i for i, a in enumerate(e.f) if all(x < n for x in a)]; f = Piece(); V = e.v.copy(); V[:, 2] = z
    f.v, f.f, f.uv, f.m = V, [e.f[i] for i in g], [[(a + dec, b) for a, b in e.uv[i]] for i in g], [fin] * len(g); return propre(f)


def bandes(N, dec, fin="train_blanc"):
    """Flancs entre des contours superposes [(z, contour)] de meme nombre de points."""
    m = len(N[0][1]); p = Piece(); F, UV = [], []; h = 0.0; ref = N[1][1]; l = [math.dist(ref[i], ref[(i + 1) % m]) for i in range(m)]
    for k in range(len(N) - 1):
        dz = max(math.dist((*N[k][1][0], N[k][0]), (*N[k + 1][1][0], N[k + 1][0])), .008); arc_, d = 0.0, dec
        for i in range(m):
            if arc_ > 8:
                arc_ = 0.0; d += 40
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(d + arc_, h), (d + arc_ + l[i], h), (d + arc_ + l[i], h + dz), (d + arc_, h + dz)]); arc_ += l[i]
        h += dz
    return p.ajoute([(x, y, z) for z, C in N for x, y in C], F, UV, fin)


def plaque(C, z0, z1, c, poches=(), fin="train_blanc"):
    """Plaque chanfreinee, avec des poches borgnes ouvertes vers z1 : [(contour, niveau du fond, conge)]."""
    ccw = lambda a: [tuple(q) for q in (a if aire(a) > 0 else a[::-1])]; C = ccw(C); Q = rentre(C, c); P = [(ccw(a), zf, r) for a, zf, r in poches]
    p = bandes([(z0, Q), (z0 + c, C), (z1 - c, C), (z1, Q)], 3000, fin) + couvercle(Q, z1, [a for a, _, _ in P], fin) + couvercle(Q, z0, (), fin, 200)
    for i, (a, zf, r) in enumerate(P):
        N = [(z1, a), (z1 - .022, rentre(a, .018)), (zf + r, rentre(a, .035))] + [(zf + r * (1 - math.sin(u)), rentre(a, .035 + r * (1 - math.cos(u)))) for u in (math.pi / 6, math.pi / 3, math.pi / 2)]
        p = p + bandes(N, 5000 + 500 * i, fin) + couvercle(N[-1][1], zf, (), fin, 400 + 20 * i)
    return p
''')

bloc("def rondelle(", "# ================================================================== 1. bague", '''
def rondelle(z, r, e=.05, n=10, fin="visserie"):
    return revolution([(z, 0), (z, r), (z + e, r), (z + e, 0)], n, fin, seuil=20)


def rond(z0, z1, r, n=8, fin="visserie"):
    """Cylindre sans chanfrein : futs caches et goupilles."""
    return revolution([(z0, 0), (z0, r), (z1, r), (z1, 0)], n, fin, seuil=20)


def bout_tige(z0, z1, r, n=8, fin="visserie", ch=.025):
    return revolution([(z0, 0), (z0, r), (z1 - ch, r), (z1, r - ch), (z1, 0)], n, fin, seuil=20)


def creneaux(z, d, h, fin, n=6):
    """Couronne a creneaux d'un ecrou goupille."""
    r, q = .80 * d, .47 * d; C = []
    for k in range(n):
        a = 360 / n * k; C += [polaire(r, a - 17), polaire(r, a + 17), polaire(q, a + 180 / n)]
    return extrusion(C, z, z + h, fin=fin)


def goupille_v2(z, d, a=43.0):
    """Goupille fendue d'un ecrou a creneaux : tige transversale et branches rabattues."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return rond(-1.02 * d, 1.08 * d, .10 * d, 5, "inox").T(repere((0, 0, z), (c, s, 0))) + rond(0, .62 * d, .085 * d, 4, "inox").T(repere((1.02 * d * c, 1.02 * d * s, z), (-.35, .5, -.9)))


def boulon(l, d=.25, plat=None, h=None, ecrou_="creneaux", fin="visserie", fin_e=None, tourne_=0.0):
    """Boulon complet : tete six pans, rondelles, fut, ecrou a creneaux goupille ou ecrou frein."""
    plat = plat or 1.75 * d; h = h or .62 * d; e = .05; fe = fin_e or fin; rr = .60 * plat; p = six_pans(plat, h, fin=fin).T(tra(0, 0, -e) @ rot("X", 180) @ rot("Z", tourne_)) + rondelle(-e, rr, e - .004, fin=fin) + rond(-.02, l + .02, d / 2, 8, fin)
    z = l + .004; p = p + rondelle(z, rr, .05, fin=fin); z += .05
    if ecrou_ == "creneaux":
        return p + six_pans(plat, .55 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + creneaux(z + .55 * d - .012, d, .40 * d, fe).T(rot("Z", 13)) + bout_tige(z + .5 * d, z + 1.16 * d, .44 * d, 8, fin) + goupille_v2(z + .76 * d, d)
    return p + six_pans(plat, .62 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + revolution([(z + .60 * d, 0), (z + .60 * d, .76 * d), (z + .98 * d, .70 * d), (z + 1.06 * d, .58 * d), (z + 1.06 * d, 0)], 10, fe, seuil=30) + bout_tige(z + d, z + 1.42 * d, .44 * d, 8, fin)


def filetage(z0, z1, d, n=9, fin="visserie", pas=.10):
    """Tige filetee : gorges visibles, pas elargi pour rester leger."""
    k = max(2, round((z1 - z0) / pas)); q = (z1 - z0) / k; r = d / 2; P = [(z0, 0)]
    for i in range(k):
        P += [(z0 + q * i, r * .84), (z0 + q * (i + .5), r)]
    return revolution(P + [(z1, r * .84), (z1, 0)], n, fin, seuil=70)


def roulement(M, e, re=.46, ri=.155, b=.25, n=16, fin="acier_phosphate"):
    """Roulement a rotule serti : bague exterieure sombre affleurante, joint en retrait, bague interieure claire saillante. Centre de M, axe Z ; e : demi-epaisseur du levier."""
    a, c, m = e + .014, e - .014, ri + .072; P = [(-b, ri), (-b, m), (-c, m), (-a, re - .10), (-a, re), (a, re), (a, re - .10), (c, m), (b, m), (b, ri)]
    return revolution(P, n, fin, ferme=True, seuil=20, fins=["acier_usine"] * 2 + ["gris_boitier"] + [fin] * 3 + ["gris_boitier"] + ["acier_usine"] * 3).T(M)


def sertissage(M, z, r, n=6, a0=0.0, fin="train_blanc", ouv=27.0, l=.036, h=.014):
    """Coups de sertissage autour d'un roulement : petites lamelles relevees de la peau du levier, a faible distance de la bague."""
    q = Piece(); r = r + .016
    for k in range(n):
        a = a0 + 360 / n * k; q = q + extrusion([polaire(r + l, a - ouv / 2), polaire(r + l, a + ouv / 2), polaire(r, a + ouv / 2), polaire(r, a - ouv / 2)], z - .02, z + h, fin=fin)
    return q.T(M)
''')

# ------------------------------------------------------------------ bague et bouchon
bloc("def bague_tete():", "# ================================================================== 2. came", '''
def bague_tete():
    """Bague 22600 : couronne blanche, quatre taraudages, quatre goupilles radiales en retrait et leurs vis d'arret ; dessous en aluminium nu."""
    B = K.DIR_BAGUE; (y0, y1), r, ri = B["y"], B["r"], B["r_int"]; y1 -= .012; n = 40
    prof = [(y0, ri), (y0, 1.80), (y0, r - .08), (y0 + .08, r), (y1 - .03, r), (y1, r - .03), (y1, ri)]; ob = objet(revolution(prof, n, "train_blanc", ferme=True, fins=["alu_brut"] + ["train_blanc"] * 6).T(K.T2H @ AXEY), "DIR_BAGUE_TETE"); C = []
    for x, z in TROUS_CAME:
        C.append(objet(rond(y1 - .40, y1 + .05, .125, 10, "acier_phosphate").T(K.T2H @ vert(x, z)), "c"))
    for x, z in AZIMUTS:
        d = np.array([x, 0, z]) / math.hypot(x, z); C.append(objet(revolution([(r - .075, 0), (r - .075, .19), (r + .06, .19), (r + .06, 0)], 12, "train_blanc", fins=["acier_usine"] + ["train_blanc"] * 2).T(K.T2H @ repere((0, (y0 + y1) / 2, 0), d, UY)), "c"))
        C.append(objet(rond(y1 - .09, y1 + .05, .06, 6, "acier_phosphate").T(K.T2H @ vert(x, z)), "c"))
    booleen(ob, C); jette(*C); nettoie(ob); return ob


def bouchon_tete():
    """Bouchon du tube tournant : disque blanc, joint torique, ecrou dore a creneaux sur le tirant de l'amortisseur."""
    y = K.TUBE_TOURNANT["y"][1]; p = revolution([(y - .10, 0), (y - .10, .770), (y + .055, .770), (y + .085, .735), (y + .085, .42), (y + .070, .40), (y + .070, 0)], 28, "train_blanc")
    p = p + revolution([(y - .02, .755), (y + .004, .800), (y + .032, .755)], 28, "joint_brun", ferme=True, seuil=90)
    p = p + rondelle(y + .066, .33, .045, 14, "or_verin") + six_pans(.50, .13, fin="or_verin").T(tra(0, 0, y + .108)) + creneaux(y + .232, .27, .085, "or_verin") + bout_tige(y + .20, y + .36, .115, 9, "acier_usine", .02) + rond(-.27, .27, .025, 5, "inox").T(repere((0, 0, y + .275), (math.cos(math.radians(30)), math.sin(math.radians(30)), 0)))
    return p.T(K.T2H @ AXEY)
''')
t = t.replace('"DIR_CAME", 2700, pas=.042)', '"DIR_CAME", 2150, pas=.042)')

bloc("def butee():", "TRAITS = [", '''
def butee():
    """Boulon de butee de l'oreille gauche, tete ronde a six pans vers l'arriere, contre-ecrou ; bague vide dans l'oreille droite [C]."""
    z, dx = K.DIR_CAME["z_ar"], K.DIR_CAME["x_oreille"] - 4.90; f = "acier_nu"; (_, xg, yg, za, zb), (_, xd, yd, zc, ze) = OREILLES
    M = repere((xg + dx, yg, z + za), (0, 0, -1), UX); p = six_pans(.40, .13, fin=f, deux_faces=True).T(tra(0, 0, .006) @ rot("Z", 10)) + filetage(.12, .50, .235, 9, f, .095) + bout_tige(za - zb - .05, .14, .117, 9, f, .03)
    p = p + rondelle(.48, .16, .05, 10, f) + six_pans(.375, .25, fin=f).T(tra(0, 0, .525) @ rot("Z", 10)) + revolution([(.76, 0), (.76, .180), (.83, .165), (.885, .110), (.905, 0)], 10, f, seuil=60)
    q = revolution([(zc - ze + .02, .125), (zc - ze + .02, .15), (-.055, .15), (-.055, .185), (.012, .180), (.012, .125)], 12, "visserie", ferme=True)
    return (p.T(M) + q.T(repere((-xd - dx, yd, z + zc), (0, 0, -1), UX))).T(K.T2H)
''')

bloc("def visserie_came():", "# ================================================================== 10.", '''
def visserie_came():
    """Quatre vis de la came : deux au fer a cheval, deux a travers la plaque a doigt ; traits de peinture rouge."""
    y = K.DIR_CAME["y"][1]; p = Piece()
    for i, (x, z) in enumerate(TROUS_CAME):
        yh = y + (EP_DOIGT if i < 2 else 0.0); p = p + (six_pans(.4375 if i > 1 else .375, .15 if i > 1 else .11, fin="visserie").T(tra(0, 0, .046) @ rot("Z", 17 * i)) + rondelle(.002, .26 if i > 1 else .20, .05, 12) + bout_tige(-.60 - (EP_DOIGT if i < 2 else 0), .03, -.12, 8, "visserie") .T(np.eye(4))).T(vert(x, z, yh))
    for (x, z), a in TRAITS:
        p = p + boite((-.125, .125), (-.024, .024), (-.02, .008), fin="rouge_vif").T(vert(x, z, y, a))
    return p.T(K.T2H)
'''.replace('bout_tige(-.60 - (EP_DOIGT if i < 2 else 0), .03, -.12, 8, "visserie") .T(np.eye(4))', 'rond(-.60 - (EP_DOIGT if i < 2 else 0), .03, .12, 8, "visserie")'))

# ------------------------------------------------------------------ amortisseur de shimmy
bloc("def shimmy_socle():", "# ================================================================== 3. arbres", '''
def shimmy_socle():
    """Embase triangulaire vissee sur la bride du corps, axe etage a bande creme, gorge et tete."""
    x, ya, z = K.AMORT["fixe"]; y = Y_BRIDE + .012; C = enveloppe([(b, a, .275) for a, b in TROUS_BRIDE], 16); h = y + .28; p = plaque(C, y, h, .025, fin="acier_nu").T(tra(x, 0, z) @ PXZ)
    P = [(h - .02, 0), (h - .02, .50), (h + .025, .49), (h + .05, .31), (h + .09, .265), (ya - .60, .265), (ya - .24, .215), (ya - .235, .210), (ya + .235, .210), (ya + .25, .20), (ya + .25, .145), (ya + .335, .145), (ya + .335, .205), (ya + .35, .215), (ya + .425, .215), (ya + .44, .195), (ya + .44, 0)]
    F = ["acier_nu"] * 5 + ["mastic_creme"] * 2 + ["acier_poli"] * 2 + ["acier_nu"] + ["cadmium_jaune"] * 2 + ["acier_usine"] * 4; p = p + revolution(P, 18, "acier_nu", seuil=30, fins=F).T(vert(x, z))
    for i, (a, b) in enumerate(TROUS_BRIDE):                                                    # deux vis a tete six pans, une vis noyee affleurante [C]
        p = p + (revolution([(h - .02, 0), (h - .02, .195), (h + .006, .195), (h + .012, .185), (h + .012, .13), (h - .010, .12), (h - .010, 0)], 14, "acier_usine", seuil=30) if i == 1 else six_pans(.4375, .15, fin="visserie").T(tra(0, 0, h + .046) @ rot("Z", 11 + 23 * i)) + rondelle(h + .002, .25, .046, 12)).T(vert(x + a, z + b))
    return p.T(K.T2H)


H_DOIGT = (.17, .457, 1.17)                       # au-dessus de la plaque : fin de l'embase, debut de la partie polie, bout [C, ajuste sur la photo]


def shimmy_doigt():
    """Plaque d'acier a deux bagues emmanchees dans le pied droit de la came, doigt poli vers le haut sur une embase a conge."""
    y = K.DIR_CAME["y"][1] + .012; m = (K.AMORT["mobile"][0], K.AMORT["mobile"][2]); C = enveloppe([(z, x, .33) for x, z in (TROUS_CAME[0], TROUS_CAME[1], m)], 20); e = EP_DOIGT - .012; h = y + e; h1, h2, h3 = (h + k for k in H_DOIGT)
    p = plaque(C, y, h, .025, fin="acier_chaud").T(PXZ) + revolution([(h - .02, 0), (h - .02, .325), (h + .03, .295), (h1 - .01, .285), (h1 + .01, .272), (h1 + .10, .222), (h1 + .20, .175), (h2, .156), (h2 + .004, .152), (h3 - .03, .152), (h3, .125), (h3, 0)], 18, "acier_chaud", seuil=40, fins=["acier_chaud"] * 8 + ["acier_poli"] * 3).T(vert(*m))
    for x, z in TROUS_CAME[:2]:                                                                 # bagues : debordent dessous, dans les trous agrandis de la came
        p = p + revolution([(y - .19, 0), (y - .19, .160), (h, .160), (h, .195), (h + .014, .188), (h + .014, 0)], 12, "acier_usine").T(vert(x, z))
    return p.T(K.T2H)


def _bouts_shimmy():
    """Centres des deux yeux : en haut de la portee de l'axe fixe, en bas de la partie polie du doigt ; l'amortisseur monte donc un peu vers le doigt [E]."""
    a, m = (np.array(K.AMORT[i], float) for i in ("fixe", "mobile")); a[1] += .11; m[1] = K.DIR_CAME["y"][1] + EP_DOIGT + H_DOIGT[1] + .135; return a, m


def _axe_shimmy(k):
    """Repere pose sur l'axe fixe ou le doigt, z local vers l'autre bout, x local vers le haut."""
    a, m = _bouts_shimmy(); return repere(a, m - a, UY) if k == "fixe" else repere(m, a - m, UY)


def shimmy_corps():
    """Corps de l'amortisseur : oeil a rotule sur l'axe fixe, cylindre anodise, bouts visses, soufflet court [E]."""
    L0, L1, L = _longueurs(); f = L0 - .42; p = _oeil(.210).T(_axe_shimmy("fixe")) + _bille_oeil(.210, _bouts_shimmy()[0])
    q = revolution([(.24, 0), (.24, .135), (.36, .150), (.44, .235), (.52, .245), (.54, .305), (.57, .318), (f - .32, .318), (f - .30, .29), (f - .26, .29), (f - .24, .318), (f - .05, .318), (f - .02, .30), (f - .02, .19), (f + .03, .175), (f + .03, 0)], 20, "anodise_gris", seuil=30, fins=["acier_usine"] * 4 + ["alu_brut"] + ["anodise_gris"] * 3 + ["alu_brut"] * 5 + ["caoutchouc_noir"] * 2)
    return (p + q.T(_axe_shimmy("fixe"))).T(K.T2H)


def _oeil(ra):
    """Anneau d'un oeil a rotule (axe de l'oeil = x local)."""
    return revolution([(-.11, ra + .045), (-.11, .295), (.11, .295), (.11, ra + .045)], 16, "acier_usine", ferme=True).T(repere(O, UX, UZ))


def _bille_oeil(ra, c):
    """Bille de la rotule, dans l'axe du doigt ou de l'axe fixe."""
    return revolution([(-.125, ra + .008), (-.125, ra + .028), (0, ra + .062), (.125, ra + .028), (.125, ra + .008)], 16, "bronze", ferme=True, seuil=50).T(vert(c[0], c[2], c[1]))


def shimmy_tige():
    """Tige de l'amortisseur et son oeil, monte sur le doigt ; reste engagee dans le corps en extension [E]."""
    L0, L1, L = _longueurs(); lt = L1 - (L0 - .42) + .34; p = revolution([(.25, 0), (.25, .13), (.30, .145), (.42, .145), (.43, .112), (lt, .112), (lt, 0)], 14, "chrome", seuil=30, fins=["acier_usine"] * 4 + ["chrome"] * 2) + six_pans(.31, .10, fin="acier_usine", deux_faces=True).T(tra(0, 0, .33))
    return (_oeil(.155).T(_axe_shimmy("mobile")) + _bille_oeil(.155, _bouts_shimmy()[1]) + p.T(_axe_shimmy("mobile"))).T(K.T2H)
''')

# ------------------------------------------------------------------ arbres
bloc("def arbre(s):", "# ================================================================== 4. leviers", '''
def arbre(s):
    """Arbre 5100 : quatre trains de cannelures, deux gorges pour les boulons de serrage, deux portees rectifiees, corps mat."""
    P = [(0, 0), (0, .235), (1.29, .235), (1.31, RA), (1.92, RA), (1.93, RA - .014), (2.10, RA - .014), (2.11, RA - .007), (4.545, RA - .007), (4.56, RA - .02), (4.585, RA), (5.18, RA), (5.21, .235), (6.40, .235), (6.40, 0)]
    p = revolution(P, 16, "acier_usine", fins=["acier_usine"] * 3 + ["acier_poli"] + ["acier_phosphate"] * 2 + ["acier_nu"] * 2 + ["acier_phosphate"] * 2 + ["acier_poli"] + ["acier_usine"] * 3); n = 22; C = []
    for k in range(n):
        C += [polaire(RA - .004, 360 / n * k), polaire(.272, 360 / n * (k + .5))]
    for a, b in ((-.012, .46), (.63, 1.26), (5.25, 5.82), (5.99, 6.412)):
        p = p + extrusion(C, a, b, fin="acier_usine")
    return p.T(K.T2H @ tra(s * XA, YA0, ZA) @ AXEY)
''')
open(S, "w", encoding="utf-8", newline="\n").write(t)
print(len(t.splitlines()))
