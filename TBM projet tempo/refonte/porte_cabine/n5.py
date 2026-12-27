# -*- coding: utf-8 -*-
# crochets, supports, gaches et montant, avec moins de facettes sur les ecrous


def _ecrou(r, f, l, rd=1.24, n=12):
    """ecrou a six pans chanfreine sur sa rondelle, bout de vis bombe."""
    h = .74 * r; return revolution([(-.012, r * rd), (.026, r * rd), (.036, r * (rd - .10)), (.036, r * .8)], n, f, seuil=60) + bloc(cercle(0, 0, r, 6), .030, .030 + h, .032, f) + revolution([(h, .52 * r), (l, .50 * r), (l + .022, .36 * r), (l + .026, 0)], 8, "acier_nu", seuil=60)


def gaches():
    """trois gaches : un galet de bronze sur son axe entre deux joues noires epaisses, sur une embase noire d'une piece boulonnee sur la tole par quatre ecrous dores [M] faits 25, [P] N2PD, N330KT."""
    R = Piece(); z = Z_JOUE; rot_ = lambda sg: rot("X", 0 if sg > 0 else 180)
    galet = revolution([(-z + .02, .30), (-z + .12, .325), (-z + .15, R_GALET), (z - .15, R_GALET), (z - .12, .325), (z - .02, .30)], 22, "bronze", fins=["caoutchouc_noir", "caoutchouc_noir", "bronze", "caoutchouc_noir", "caoutchouc_noir"], seuil=60)
    for a in A_CR:
        M_, h = rep_gache(a); q = bloc(rect(1.08, 3.62, .20, 0, 0, 45), 0, .12, .035, "peinture_noire").T(tra(0, -h, 0) @ rot("X", -90)) + galet
        for sg in (1, -1):
            q = q + bloc(adouci([(-.50, 0), (.50, 0), (.42, h - .06), (.30, h + .22), (-.30, h + .22), (-.42, h - .06)], [0, 0, .20, .20, .20, .20], 40), -.095, .095, .032, "peinture_noire", bas=.032).T(tra(0, -h + .02, sg * (z + .095))) + _ecrou(.185, "visserie", .20).T(tra(0, 0, sg * (z + .185)) @ rot_(sg))
            for x in (-.32, .32): q = q + _ecrou(.20, "cadmium_jaune", .24).T(tra(x, -h + .115, sg * 1.44) @ rot("X", -90) @ rot("Z", 12 + 40 * x))
        R = R + q.T(M_)
    return lisse(R, 40)


def crochets():
    """les trois crochets, verrouilles : oeil sur l'axe, corps nickele epais qui s'affine, griffe en C autour du galet, pied poli plus large, attache doree a deux vis et ecrous dores en bout d'axe [M] F-HAHF, N960DH, figure 7.2.4."""
    ri, re = .425, .69; an = lambda t, r: (X_G + r * math.cos(math.radians(t)), Y_G + r * math.sin(math.radians(t))); oeil = [(.265 * math.cos(t), .265 * math.sin(t)) for t in np.radians(np.linspace(62, 268, 10))]
    dos = oeil + [(.30, -.25), (.62, -.225), (1.05, -.24), (1.40, -.285)] + [an(t, re) for t in (252, 262, 273, 284, 296)]; dedans_ = [an(t, ri) for t in (296, 283, 270, 257, 244, 231, 218, 205)] + [(1.545, .27), (1.515, .315), (1.40, .315), (1.365, .27), (1.32, .12), (1.20, .035), (1.02, .01), (.62, .01), (.42, .045), (.26, .16)]
    corps = bloc(dos + dedans_, -.54, .54, .045, "nickel", bas=.045); corps.v[:, 2] *= np.interp(corps.v[:, 0], [0, .5, 1.35, 1.6], [1.05, 1.05, .90, .94])      # plus large a l'oeil qu'a la griffe
    c = [an(t, re) for t in np.linspace(292, 362, 7)] + [an(368, re - .05), an(370, (ri + re) / 2), an(368, ri + .05)] + [an(t, ri) for t in np.linspace(362, 292, 7)]; pied = bloc(c, -.68, .68, .05, "inox_poli", bas=.05)
    lev = bloc(adouci([(1.345, .10), (1.55, .12), (1.55, .345), (1.375, .345)], [0, 0, .06, .07], 45), -.60, .60, .035, "inox_poli", bas=.035)
    att = bloc(adouci([(.30, .0), (1.02, -.02), (1.02, .085), (.40, .115)], [0, 0, .04, .05], 45), -.36, .36, .025, "cadmium_jaune", bas=.025); q = corps + pied + lev + att
    for z in (-.18, .18): q = q + _vis(.10, "cadmium_jaune", 10).T(tra(.72, .084, z) @ rot("X", -90))
    for sg in (1, -1): q = q + _ecrou(.185, "cadmium_jaune", .225, 1.30, 14).T(tra(0, 0, .775 * sg) @ rot("X", 0 if sg > 0 else 180))
    return lisse(somme([q.T(rep_crochet(a)[0]) for a in A_CR]), 40)


def montant():
    """ferrures fixees sur les montants : supports des verins, gaches des penes, renvois des cables, montant noir de l'arriere et sa gache."""
    # avant : support triangulaire du verin, gache du pene, galet du cable, pastille ronde de l'habillage
    M_, q = _vers(LT - 7.67, -.04, -1.48, MV.VERINS["VERIN_CAB_AV"][0]); R = (bloc(adouci([(-1.05, .42), (1.15, .42), (.38, -.66), (-.38, -.66)], [.14, .14, .16, .16]), -.17, .03, .035, "peinture_noire", bas=.035) + tige(q[2], -.12, .11, 10, "acier_nu", .02).T(tra(q[0], q[1], 0))).T(M_); dos = rot("X", 180)
    for x, y in ((-.72, .20), (.80, .20), (0, -.42)): R = R + _vis(.105).T(M_ @ tra(x, y, -.169) @ dos)
    M_, q = _vers(lieu(10.2, "av"), -.02, -2.40, MV.CABLES["CABLE_CAB_AV"][0]); R = R + (revolution([(-.09, .06), (-.09, .27), (-.06, .29), (0, .235), (.06, .29), (.09, .27), (.09, .06)], 16, "noir_satin", ferme=True, seuil=70) + tige(-.14, .36, .07, 8, "visserie", .015) + _vis(.12).T(tra(0, 0, -.139) @ dos) + bloc(rect(.60, .52, .10, 0, 0, 45), .11, .17, .015, "peinture_noire", bas=.015) + bloc(rect(.60, .10, .02, 0, .16, 90), .15, .42, .01, "peinture_noire")).T(M_ @ tra(q[0], q[1] - .28, q[2]))
    for n, z0, z1, re, f in (("PC_PENE_AV", .62, .815, .40, "cadmium_jaune"), ("PC_PENE_AR", .86, 1.14, .44, "acier_phosphate")): p, d, _ = MV.PENES[n]; R = R + tube(z0, z1, R_PENE + .035, re, 20, f, .03).T(repere(p, d, (0, 1.0, 0)))
    R = R + revolution([(.03, 0), (.03, .27), (-.02, .27), (-.045, .245), (-.045, 0)][::-1], 16, "garniture_claire", seuil=60).T(bord(lieu(11.75, "av"), -.075, -2.05)[0])
    # arriere : montant noir visible dans l'echancrure de l'habillage, equerre et axe de la rotule du verin, pastille
    c, w, s = _trajet(lieu(Y_ENT[0] - .10, "ar"), lieu(Y_ENT[1] + .08, "ar"), [S_TAB_AR - .13, S_TAB_AR + .13]); b = np.interp(s, [S_TAB_AR - .13, S_TAB_AR + .13], [-2.44, -1.96]); R = R + moul(section((.32, -1.39), (.09, -1.39), (.09, b), (.32, b), n=len(s)), "peinture_noire", c, w, False)
    M_, q = _vers(lieu(10.62, "ar"), .09, -1.74, MV.VERINS["VERIN_CAB_AR"][0]); R = R + (bloc(rect(1.50, .84, .14), -.09, .03, .03, "peinture_noire", bas=.03) + bloc(adouci([(q[0] - .42, q[1] - .36), (q[0] + .42, q[1] - .36), (q[0] + .42, q[1] + .36), (q[0] - .42, q[1] + .36)], .16), -.16, -.08, .035, "peinture_noire", bas=.01) + tige(q[2], -.14, .12, 12, "acier_nu", .02).T(tra(q[0], q[1], 0))).T(M_)
    for x in (-.60, .60): R = R + _vis(.115, "cadmium_jaune").T(M_ @ tra(x, .24, -.089) @ dos)
    R = R + revolution([(.03, 0), (.03, .235), (-.03, .235), (-.05, .21), (-.05, 0)][::-1], 16, "peinture_blanche", seuil=60).T(bord(lieu(8.55, "ar"), .09, -1.66)[0])
    # deux poulies brunes dans leur chape claire, axes argentes et entretoises dorees [M] N330KT
    M_ = bord(lieu(6.2, "ar"), -.12, -1.72)[0]; q2 = (np.linalg.inv(M_) @ bord(lieu(5.0, "ar"), -.12, -1.82)[0])[:3, 3]
    for (x, y), r in (((0, 0), .47), ((q2[0], q2[1]), .41)): R = R + (revolution([(-.11, .13), (-.11, r - .02), (-.09, r), (0, r - .07), (.09, r), (.11, r - .02), (.11, .13)], 20, FIN_POULIE, ferme=True, seuil=70) + tige(-.19, .30, .125, 12, "visserie", .02) + revolution([(-.13, .20), (-.155, .20), (-.165, .19), (-.165, .10)][::-1], 14, "nickel", seuil=60) + _vis(.13, "nickel", 10).T(tra(0, 0, -.186) @ dos)).T(M_ @ tra(x, y, 0))
    R = R + (bloc(G.enveloppe([(.15, 0, .42), (q2[0] - .1, q2[1], .38)], 10), .15, .235, .025, "alu_brut", bas=.02) + bloc(G.enveloppe([(0, -.05, .13), (q2[0], q2[1] - .05, .13)], 8), -.165, -.125, .01, "alu_brut", bas=.01)).T(M_)
    for x, y in ((.30, .62), (q2[0] - .15, .62)): R = R + (bloc(rect(.46, .46, .10, 0, 0, 45), .11, .235, .025, "alu_brut", bas=.02) + _ecrou(.125, "cadmium_jaune", .15, 1.2, 10).T(tra(0, 0, .112) @ dos)).T(M_ @ tra(x, y, 0))
    M_ = bord(lieu(3.2, "ar"), .09, -1.75)[0]; R = R + (bloc(rect(1.5, .72, .14), -.20, .03, .04, "peinture_noire", bas=.04) + tige(-.36, -.15, .17, 14, "acier_phosphate", .04).T(tra(.42, 0, 0)) + _vis(.10).T(tra(-.45, 0, -.199) @ dos)).T(M_); return lisse(R, 45)


def voyant(M_, r, zt, zr, ri=None, rg=None, zg=None):
    """un voyant : tube noir et grille de trois bandes blanches (fixes), glace, plaque a bandes vertes et rouges qui glisse d'un demi-pas. M_ : Z vers l'observateur, Y vers le haut ; zt : dessus du tube, zr : plaque ; rg, zg : rayon et faces de la glace."""
    ri = ri or r + .03; tu = anneau(zr + .075, zt, ri, ri + .08); g = extrusion(cercle(0, 0, rg or ri - .012, 18), *(zg or (zt - .10, zt - .06)), fin="verre_feu"); M45 = rot("Z", 45); f = Piece(); rb = ri + .03
    for c in (-PAS_B, 0, PAS_B): q = [(rb * math.cos(t), rb * math.sin(t)) for t in np.linspace(math.asin(-.98 if c < 0 else (c - L_FIXE / 2) / rb), math.asin(.98 if c > 0 else (c + L_FIXE / 2) / rb), 4)]; f = f + extrusion(q + [(-u, v) for u, v in q[::-1]], zr + .048, zr + .090, fin="peinture_blanche")      # chaque bande va jusqu'au tube : disque plein jusqu'au bord du trou [M] N330KT, F-HAHF
    # plaque mobile : fermee, les bandes vertes sont dans les jours ; elle monte de .177 po, soit un demi-pas en travers des bandes
    y = np.sort(np.r_[[v + s * L_ROUGE / 2 for v in (-2 * PAS_B, -PAS_B, 0, PAS_B) for s in (-1, 1)], .44]); m0 = -L_B / 2; b = ri + .08; lo = [math.sqrt(max(b * b - max(abs(v - m0) - .07, 0) ** 2, .02)) for v in y]; V, Fa, U, Mt = [], [], [], []
    for v, l in zip(y, lo): V += [(m0 - l, v, zr), (m0 + l, v, zr), (m0 + l, v, zr + .03), (m0 - l, v, zr + .03)]
    for i in range(len(y) - 1):
        vert = i % 2 == 1
        for q in range(4): k = (q + 1) % 4; Fa.append((4 * i + q, 4 * i + 4 + q, 4 * i + 4 + k, 4 * i + k)); U.append([(q, y[i] + .1 * i), (q, y[i + 1] + .1 * i), (q + .5, y[i + 1] + .1 * i), (q + .5, y[i] + .1 * i)]); Mt.append("vert_vif" if vert else "rouge_vif")      # un ilot par bande : le rouge ne deborde pas sur le vert
    n = 4 * len(y); Fa += [(0, 1, 2, 3), (n - 1, n - 2, n - 3, n - 4)]; U += [[(0, 0), (1, 0), (1, .1), (0, .1)]] * 2; Mt += ["vert_vif"] * 2; m = Piece().ajoute(V, Fa, U, Mt); return (tu + f.T(M45)).T(M_), g.T(M_), m.T(M_ @ M45)


def voyants():
    """les cinq voyants du dehors et les cinq du dedans : (fixes dehors, fixes dedans, glaces, plaques mobiles)."""
    A_, B_, V_, M__ = Piece(), Piece(), Piece(), Piece()
    for y, a in VOY_EXT: f, g, m = voyant(sur_peau(y, a, 0, (0, 0, -1.0)), R_VE, -.062, -.155, rg=R_VE - .012, zg=(-.030, -.008)); A_, V_, M__ = A_ + f, V_ + g, M__ + m
    for i, (p, n) in enumerate(VOY_INT):
        M_ = repere(p, -np.array(n), (0, 0, 1.0)); f, g, m = voyant(M_, R_VI, -.08, -.385, R_VI - .005); B_ = B_ + f + revolution([(-.10, R_VI), (-.10, R_VI + .085), (.010, R_VI + .085), (.030, R_VI + .058), (.028, R_VI + .016), (.010, R_VI)], 20, "garniture_grise" if i < 4 else "noir_satin", ferme=True, seuil=60).T(M_); V_, M__ = V_ + g, M__ + m
    return lisse(A_, 45), lisse(B_, 45), V_, M__
