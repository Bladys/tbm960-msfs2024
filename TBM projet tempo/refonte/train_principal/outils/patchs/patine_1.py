# -*- coding: utf-8 -*-
# patine_aile.py : porte basse (dehors), train (planche J), logements (planche P). Le corps complet d'ATLAS_J est remplace.
import re, os
_f = os.environ["FD_PATINE"]; _t = open(_f, encoding="utf-8").read().replace("\r\n", "\n")
_i = _t.index("def ATLAS_J(F):"); _j = _t.index("def ATLAS_X(F):"); _ancien = _t[_i:_j]
_nouveau = '''def _metaux_train(F, g, k=1.0):
    """metaux, caoutchoucs et plastiques du train et de ses logements : une trace dans les creux, rien d'autre."""
    for f in ("acier_nu", "acier_phosphate", "acier_usine", "acier_sombre", "cadmium_jaune", "visserie", "bronze", "acier_poli"): creux(F, F.est(f), .13 * k, (.080, .050, .026), .56, g, .35)
    m = F.est("alu_brosse", "alu_brut", "inox", "inox_poli", "plaque_alu", "or_verin", "jante_levre"); voile(F, m, .011, 1.4, g + 1); creux(F, m, .08 * k, (.085, .070, .050), .54, g + 2, .5)
    n = F.est("caoutchouc_noir", "flexible_noir", "tuyau_annele", "gaine_noire", "joint_caoutchouc", "joint_noir", "silicone_bleu", "nylon_bleu", "plastique_blanc", "manchon_rouge"); voile(F, n, .010, 1.4, g + 3); poussiere(F, n, .04, POUSSIERE, g + 4, 1.4)


def RELIEF_J(F):
    """porte basse : tissage croise tres fin, noye sous la peinture, sur la moitie interieure du biseau [M] photo Daher b ; hauteur [E]. Relief seul, sans couleur."""
    h = np.zeros(F.num.shape, np.float32); m = F.est("porte_tissee")
    if m.any(): y, a = F.P[..., 1][m], F.P[..., 2][m]; p = .130; s, t = (y + a) / (1.4142 * p), (y - a) / (1.4142 * p); h[m] = .0016 * np.maximum(0, np.cos(6.2832 * s)) * (.45 + .55 * np.cos(6.2832 * (t / 2.6 + .5 * np.floor(s + .5))))
    return h


def ATLAS_J(F):
    """jambe, roue, frein, faces interieures des portes : un train bien entretenu, lave souvent. La salete n'existe que la ou une piece en fait : graisse des axes, poussiere de frein dans les creux de la jante et de l'etrier. Jamais de nuage, jamais une bande qui passe d'une piece a l'autre."""
    x, y, a = F.P[..., 0], F.P[..., 1], F.P[..., 2]; E = np.asarray(G.ESSIEU, float); r = np.hypot(x - G.X_JAMBE, a - G.A_JAMBE)
    b = F.est("train_laque", "porte_tissee", "train_blanc", "moyeu_clair", "composite_blanc", "nid_blanc", "aile_int_blanc", "noir_mat"); voile(F, b, .008, 2.2, 461); creux(F, b, .14, (.105, .080, .054), .48, 462, .5)
    j = b & (np.abs(x - G.X_JAMBE) < 3.6); bas = marche(y, E[1] + 24, E[1] + 4); av = np.clip(F.N[..., 2], 0, 1)      # la jambe et ses pieces, sans les portes, qui sont a 5 in de l'axe
    g = j & (np.abs(y - G.Y_BAS_FUT) < .36) & (r < 2.76); k = g * marche(np.abs(y - G.Y_BAS_FUT), .34, .02) * marche(r, 1.1, 1.6) * np.clip(.55 + .45 * br(F, g, (.5, .16, .5), 4, 463), 0, 1.2); F.teinte(k * .16, (.230, .130, .050), .36)      # film de graisse au bord du fut, la ou le tube coulisse : 70 mm autour de l'axe au plus
    for p, ra in ((G.COMPAS_H0, .80), (G.COMPAS_B0, .80), (G.COMPAS_S0, .70), (G.VERIN_TIGE0, 1.0), (G.BIELLE_FUT0, .65)): foyer(F, j, p, ra, .10, (.120, .085, .050), .36, .35, 464, axe=(1, 0, 0))
    poussiere(F, j, .045); k = j * marche(y, E[1] + 9, E[1] + 1) * np.clip(-.20 + .5 * br(F, j, .22, 3, 466), 0, 1); F.teinte(k * .07, (.150, .118, .082), .52)      # fines projections de la roue sur la demi-fourche
    eclats(F, j, .045, (.005, .020), .10 + 1.5 * bas * (.35 + av) + .4 * av, 467); eclats(F, j & (y < E[1] + 11), .040, (.004, .008), .2 + av, 468, (((.028, .024, .020), 1.0),))
    # chrome et verins
    h = F.est("chrome"); F.orm[..., 1] = np.where(h, np.clip(F.orm[..., 1] + .020 * np.clip(br(F, h, (.10, 3.0, .10), 3, 475), 0, 3), .04, .4), F.orm[..., 1]); F.teinte(h * marche(y, G.Y_BAS_FUT - 1.2, G.Y_BAS_FUT) * (r < 1.6) * .09, (.160, .110, .060), .20)
    v = F.est("verin_gris", "verin_bronze", "or_verin"); voile(F, v, .014, .9, 476); creux(F, v, .12, (.070, .044, .022), .56, 477, .6); poussiere(F, v, .04)
    # pneu : axe parallele a x par l'essieu
    X = x - G.X_JAMBE; R, th = np.hypot(y - E[1], a - E[2]), np.arctan2(a - E[2], y - E[1]); Q = np.stack([X, R * np.cos(th), R * np.sin(th)], -1).astype(np.float32); u, s = F.est("pneu_use"), F.est("pneu"); g = u | s
    filets, long_, fin = _q(u, np.stack([X, R * 0, R * 0], -1).astype(np.float32), (.09, 1, 1), 3, 481), _q(g, Q, 2.8, 4, 482), _q(g, Q, .22, 3, 483)
    F.teinte(u * np.clip(.34 + .14 * filets + .03 * long_ + .05 * fin, 0, .6), (.034, .031, .028), .78); F.teinte(u * marche(np.abs(X), 1.6, 2.4) * np.clip(.16 + .04 * long_, 0, .4), (.052, .047, .041), .80)
    F.teinte(g * marche(F.ao + .05 * fin, .56, .26) * np.clip(.20 + .08 * long_, 0, .5), (.085, .073, .057), .84); F.teinte(s * np.clip(.05 + .02 * long_ + .02 * fin, 0, .2), (.045, .041, .036), .72)
    F.teinte(s * marche(R, 7.0, 8.2) * np.clip(.12 + .04 * long_, 0, .3), (.052, .047, .041), .76); F.teinte(s * marche(R, 5.5, 4.9) * .35, (.014, .013, .012), .50); rayures(F, u, 140, (.12, .9), (.020, .019, .018), .82, 0, 484, None, .5)
    # jante, frein, disque : la poussiere noire de freinage reste au fond des creux, du cote du frein
    n = F.est("jante_grise"); voile(F, n, .008, 1.2, 485); creux(F, n, .16, (.058, .050, .042), .54, 486, .4); eclats(F, n, .10, (.005, .014), None, 487, (((.120, .114, .104), .6), ((.040, .036, .032), .4)))
    F.teinte(n * marche(x, G.ROUE_X["joint"] - .4, G.ROUE_X["rebord_ext"]) * marche(F.ao, .80, .40) * .12, SUIE, .56)
    c = F.est("frein_gris"); voile(F, c, .010, .9, 491); creux(F, c, .16, (.075, .066, .056), .52, 492, .4); F.teinte(c * marche(F.ao, .62, .30) * .10, SUIE, .56); poussiere(F, F.est("garniture_frein"), .10, (.120, .100, .080), 494, .5)
    d = F.est("disque_acier"); sillons = _q(d, np.stack([R, R * 0, R * 0], -1).astype(np.float32), (.07, 1, 1), 3, 495); F.orm[..., 1] = np.where(d, np.clip(F.orm[..., 1] + .055 * sillons, .14, .7), F.orm[..., 1]); F.c[d] *= (1 + .08 * np.clip(sillons[d], -2, 2))[:, None]; F.teinte(d * marche(R, 4.30, 4.56) * .40, (.120, .082, .056), .54); F.teinte(d * marche(R, 2.7, 2.4) * .34, (.090, .066, .048), .56)
    _metaux_train(F, 501)


# ------------------------------------------------------------------ logements du train (planche P)
_LOG = dict(stations=(53.4, 62.2, 71.0), lisses=(-151.6, -158.4), av=-145.0, toit=.10, raid_ar=(42.6, 47.0, 48.1, 53.4, 57.8, 62.2, 66.6, 71.0, 81.2), raid_av=(57.8, 66.6, 74.6, 81.2), bout=84.3)      # memes cotes que pieces_aile_puits.py (STATIONS, AV, TOIT, p_raidisseurs, p_tranchee)


def _rivets_logement(F):
    """distance de chaque pixel des parois blanches au rivet dessine le plus proche, en pouces (9 ailleurs). Rangees regulieres le long des nervures, lisses, raidisseurs et cornieres ; aucune geometrie [E] pas et places."""
    from scipy import ndimage as ND
    d = np.full(F.num.shape, 9.0, np.float32); b = F.est("puits_blanc") & (F.P[..., 0] > 35.5) & (F.P[..., 0] < 84.6)
    if not b.any(): return d
    P, N = F.P[b], F.N[b]; x, y, a = P[:, 0], P[:, 1], P[:, 2]; gx, ga = np.arange(33, 88.1, .5), np.arange(-169, -143.4, .5); XX, AA = np.meshgrid(gx, ga, indexing="ij")
    def haut(c): return ND.map_coordinates(G.peau(XX.ravel(), AA.ravel(), c, 0)[:, 1].reshape(XX.shape).astype(np.float32), [(x - gx[0]) / .5, (a - ga[0]) / .5], order=1, mode="nearest")
    yh, yb = haut("h") - _LOG["toit"], haut("b"); ame = G.LONGERON_AR(x) + .15; e = np.full(len(x), 9.0, np.float32); rang = lambda s, pas: ((s / pas + .5) % 1 - .5) * pas

    def pose(m, s, t, pas): np.minimum(e, np.where(m, np.hypot(rang(s, pas), t), 9.0), out=e)
    toit = (N[:, 1] < -.7) & (y > yh - .10)
    for q in _LOG["stations"]:
        for k in (-.40, .40): pose(toit & (x > 48), a, x - q - k, 1.0)
    for q in _LOG["lisses"]: pose(toit & (x > 48.4), x, a - q + .32, 1.0)
    pose(toit, x, a - ame - .42, 1.0); pose(toit & (x > 50.7), x, a - _LOG["av"] + .42, 1.0)
    ar = (N[:, 2] > .7) & (np.abs(a - ame) < .14); avn = (N[:, 2] < -.7) & (np.abs(a - _LOG["av"]) < .14)
    for m, raid in ((ar, _LOG["raid_ar"]), (avn, _LOG["raid_av"])):
        pose(m, x, y - yh + .45, 1.0); pose(m & ((x < 56) | (x > 67)), x, y - yb - .42, 1.0)
        for q in raid: pose(m & (y > yb + .8) & (y < yh - .8), y, x - q - .30, 1.0)
    for q in _LOG["stations"]: m = (np.abs(N[:, 0]) > .7) & (np.abs(x - q) < .10); pose(m, a, y - yh + .42, 1.0); pose(m, y, a - ame - .42, 1.0); pose(m, y, a - _LOG["av"] + .42, 1.0)
    m = (N[:, 0] < -.7) & (np.abs(x - _LOG["bout"]) < .10); pose(m, a, y - yh + .42, 1.0); pose(m, y, a - ame - .40, 1.0); pose(m, y, a - _LOG["av"] + .40, 1.0)
    d[b] = e; return d


def RELIEF_P(F):
    """rivets a tete ronde de 4,2 mm, en relief seul."""
    F.rivets = d = _rivets_logement(F); return .026 * np.sqrt(np.clip(1 - (d / .083) ** 2, 0, 1)).astype(np.float32)


def ATLAS_P(F):
    """logements du train : structure peinte en blanc, propre. Un cerne fin autour des rivets, un peu de graisse aux paliers, la trace a peine visible du pneu au plafond de la poche."""
    x, y, a = F.P[..., 0], F.P[..., 1], F.P[..., 2]; b = F.est("puits_blanc", "train_laque", "composite_blanc", "noir_mat", "primaire_vert"); voile(F, b, .008, 2.4, 601); creux(F, b, .13, (.115, .092, .066), .48, 602, .6)
    d = getattr(F, "rivets", None); d = _rivets_logement(F) if d is None else d; F.teinte(np.exp(-((d - .098) / .020) ** 2) * .30, (.200, .180, .150), .48)
    for p in (G.ROTULE_AV, G.ROTULE_AR, G.VERIN_FIXE): foyer(F, b, p, 1.5, .10, (.120, .084, .048), .36, .5, 603, axe=(0, 0, 1))
    poussiere(F, b & (F.N[..., 1] > .4), .07, (.250, .212, .160), 604, .8)
    q = F.est("fuselage_ext"); creux(F, q, .06, (.060, .052, .042), .55, 605, .8); c = np.asarray(G.PUITS_ROUE["centre"], float); r = np.hypot(x - c[0], a - c[1]); m = q & (r < G.PUITS_ROUE["r"] + 1.5) & (F.N[..., 1] < -.5); F.teinte(m * np.exp(-((r - 7.4) / 1.9) ** 2) * np.clip(.55 + .25 * br(F, m, (.5, .5, .5), 3, 606), 0, 1) * .085, (.085, .076, .064), .40)
    _metaux_train(F, 611)


'''
R = [
(_ancien, _nouveau),
('''np.clip(.05 + .45 * br(F, r, (1.6, 1.2, 1.6), 4, 441), 0, 1); F.teinte(k * .20, TERRE, .46)      # porte basse, pres du sol''',
 '''np.clip(.05 + .45 * br(F, r, (.5, .35, .5), 4, 441), 0, 1); F.teinte(k * .05, TERRE, .42)      # porte basse, pres du sol : une trace, pas un nuage'''),
('''    eclats(F, r, .10, (.006, .024), marche(y, G.ESSIEU[1] + 16, G.ESSIEU[1] - 6), 442,''', '''    eclats(F, r, .030, (.005, .018), marche(y, G.ESSIEU[1] + 16, G.ESSIEU[1] - 6), 442,'''),
]
