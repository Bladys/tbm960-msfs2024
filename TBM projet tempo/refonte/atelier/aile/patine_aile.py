# -*- coding: utf-8 -*-
"""Patine des ailes et du train principal : un avion de 2024 bien entretenu, lave souvent, qui vole. Outils et repere : patine.py ; F.P est en pouces dans H, etat de repos (volets rentres, train sorti et detendu), aile gauche.
Ce que montrent les photos (F-HAHF, N961PG, N4MD, N883CA, N101NX) : peaux nettes, film gris a peine visible sous l'aile, boudins mats un peu blanchis au bord d'attaque, graisse brune sur les vis et au bord des glissieres,
poussiere noire de frein sur la demi-jante exterieure et l'etrier, projections de la roue sur la fourche, les portes et le plafond du puits. Rien de rouille, rien de casse."""
import numpy as np
from scipy.spatial import cKDTree
from patine import *
import cotes_aile as G
from surface_aile import a_ba

POUSSIERE, TERRE, GRAISSE, SUIE = (.330, .300, .250), (.200, .165, .120), (.115, .062, .022), (.040, .035, .031)


def _q(m, V, maille, octaves, graine):
    """bruit3 dans un repere choisi (rayon, angle...), calcule seulement sur le masque."""
    out = np.zeros(m.shape, np.float32)
    if m.any(): out[m] = bruit3(V[m], maille, octaves, graine)
    return out


def _metaux(F, g, k=1.0):
    for f in ("acier_nu", "acier_phosphate", "acier_usine", "cadmium_jaune", "visserie", "vis_noire", "bronze", "acier_poli"): creux(F, F.est(f), .13 * k, (.080, .050, .026), .56, g, .35)
    m = F.est("alu_brosse", "alu_brut", "inox", "inox_poli", "plaque_alu", "or_verin", "verin_bronze", "bielle_alu"); voile(F, m, .011, 1.4, g + 1); creux(F, m, .08 * k, (.085, .070, .050), .54, g + 2, .5)
    n = F.est("caoutchouc_noir", "flexible_noir", "tuyau_annele", "gaine_noire", "joint_caoutchouc", "joint_noir", "silicone_bleu", "nylon_bleu", "plastique_blanc", "manchon_rouge"); voile(F, n, .010, 1.4, g + 3); poussiere(F, n, .04, POUSSIERE, g + 4, 1.4)


def _peinture(F, g):
    """peinture exterieure : brillance un peu inegale, poussiere tres legere dessus, film gris etire par le vent dessous."""
    p = F.est("fuselage_ext", "vis_peinte"); creux(F, p, .06, (.060, .052, .042), .55, g + 2, .8)      # peau brillante et unie : ni voile, ni poussiere, ni film gris ; il ne reste que l'ombre des creux
    b = p & (F.N[..., 1] < -.3)
    x, a = F.P[..., 0], F.P[..., 2]; r = b & (np.abs(x - G.X_JAMBE) < 22) & (a < -166); eclats(F, r, .008, (.008, .026), np.exp(-((x - G.X_JAMBE) / 9.0) ** 2), g + 4, (((.140, .140, .138), .7), ((.330, .330, .320), .3)))      # gravillons lances par la roue sous l'aile et le volet
    return p


def ATLAS_W(F):
    """peaux, boudins, winglet, cloison, marche."""
    p = _peinture(F, 401); x, a = F.P[..., 0], F.P[..., 2]
    B = G.BOUCHON; d, e = B["a"] - a, np.abs(x - B["x"]); m = p & (F.N[..., 1] > .3) & (d > 0) & (d < 26) & (e < 5)      # trace de carburant sechee derriere le bouchon
    if m.any(): k = np.where(m, np.exp(-(e / (1.3 + .05 * d)) ** 2) * np.exp(-d / 10.0) * np.clip(.4 + .5 * br(F, m, (.5, .5, 6.0), 4, 411), 0, 1), 0); F.teinte(k * .04, (.300, .240, .130), .24)
    # boudins de degivrage : noir uni et lustre, sans nuage ni insecte [M] N961PG, N4MD, F-HAHF ; couleur et rugosite dans famille.py (FINITIONS, "degivreur")
    s = F.est("antiderapant"); k = s * np.clip(.10 + .22 * br(F, s, (1.6, 1.0, 5.0), 3, 417), 0, 1); F.teinte(k * .05, (.150, .130, .105), .86); _metaux(F, 421)      # marche : gris anthracite uni [M] F-HAHF 960 en vol ; le pas de quelqu'un, a peine
def RELIEF_W(F):
    """boudins de degivrage : les tubes gonflables, couches en envergure, se devinent dans le reflet [M] F-HAHF (EBACE, boudin exterieur gauche au soleil : cinq a six traits paralleles au bord d'attaque). Pas 1,2 in, creux .055 mm [E]. Rien dans la couleur : le caoutchouc reste noir uni."""
    m = F.est("degivreur"); h = np.zeros(m.shape, np.float32); lab, n = ND.label(m, np.ones((3, 3))); m &= (np.bincount(lab.ravel(), minlength=n + 1) * F.px ** 2 > 30.0)[lab]      # les grands ilots seulement : pas les vis
    if not m.any(): return h
    X, V, PAS = np.arange(29.0, 233.0, 1.5), np.arange(-7.0, 4.51, .05), 1.2; C = G.PEAU.point(np.stack([-np.repeat(X, len(V)), np.tile(V, len(X))], 1)).reshape(len(X), len(V), 3); P = np.asarray(F.P[m], float); e = np.array([.3, 1, 1.0])
    j = cKDTree((C * e).reshape(-1, 3)).query(P * e, workers=-1)[1] % len(V); i = (P[:, 0] - X[0]) / 1.5; v = j.astype(float); lit = lambda w: np.stack([ND.map_coordinates(C[..., k], [i, w], order=1, mode="nearest") for k in range(3)], 1)
    for _ in range(3): t = lit(v + .5) - lit(v - .5); v = np.clip(v + ((P - lit(v)) * t).sum(1) / np.maximum((t * t).sum(1), 1e-9), 0, len(V) - 1)
    v = V[0] + .05 * v; x = P[:, 0]; bord = lambda f, face: np.interp(x, X, G.uv(X, f(X), face)[:, 1]); d = np.minimum(v - bord(G.BOUDIN_H, "h"), bord(G.BOUDIN_B, "b") - v)
    s = (v + .03 * bruit3(F.P[m], (26, 60, 60), 2, 419)) / PAS + .5; g = np.abs(s - np.round(s)) * PAS; w = max(.20, 1.7 * F.px); force = np.clip(1 + .30 * bruit3(F.P[m], (17, 2, 2), 2, 420), .35, 1.3)
    h[m] = marche(d, .60, 1.05) * force * (-.0022 * (.20 / w) * np.exp(-(g / (.5 * w)) ** 2))      # rien sur la bandelette des vis
    q = ND.binary_dilation(m, iterations=3) & F.vide; ii = ND.distance_transform_edt(~m, return_distances=False, return_indices=True); h[q] = h[ii[0][q], ii[1][q]]; return h      # trois pixels de marge : pas de fausse pente au bord de l'ilot


def ATLAS_Y(F):
    """volets, ailerons, spoilers, carenages, faces exterieures des portes du train."""
    p = _peinture(F, 431); y = F.P[..., 1]; r = p & (y < G.ESSIEU[1] + 17); k = r * marche(y, G.ESSIEU[1] + 16, G.ESSIEU[1] - 4) * np.clip(.05 + .45 * br(F, r, (.5, .35, .5), 4, 441), 0, 1); F.teinte(k * .05, TERRE, .42)      # porte basse, pres du sol : une trace, pas un nuage
    eclats(F, r, .030, (.005, .018), marche(y, G.ESSIEU[1] + 16, G.ESSIEU[1] - 6), 442, (((.150, .148, .144), .6), ((.050, .044, .036), .4)))
    for q in (G.RAIL_I, G.RAIL_C, G.RAIL_E):                                        # joint des demi-carenages : la graisse des galets finit la, etiree vers l'arriere
        w = np.asarray(q.sht(F.P[p].reshape(-1, 3)), np.float32); s = np.full(p.shape, 999.0, np.float32); t = s.copy(); s[p], t[p] = w[:, 0], np.abs(w[:, 2]); m = p & (t < 95) & (s > -6) & (s < 190) & (F.N[..., 1] < .2)
        if m.any(): k = np.where(m, np.exp(-np.maximum(s, 0) / 55.0) * np.clip(-.15 + .55 * br(F, m, (.35, .35, 3.2), 4, 443), 0, 1), 0); F.teinte(k * .07, (.130, .100, .066), .34)
    _metaux(F, 451)


def _metaux_train(F, g, k=1.0):
    """metaux, caoutchoucs et plastiques du train et de ses logements : une trace dans les creux, rien d'autre."""
    for f in ("acier_nu", "acier_phosphate", "acier_usine", "acier_sombre", "ecrou_sombre", "cadmium_jaune", "cadmium_pale", "visserie", "bronze", "acier_poli"): creux(F, F.est(f), .13 * k, (.080, .050, .026), .56, g, .35)
    m = F.est("alu_brosse", "alu_brut", "inox", "inox_poli", "plaque_alu", "or_verin"); voile(F, m, .011, 1.4, g + 1); creux(F, m, .08 * k, (.085, .070, .050), .54, g + 2, .5)
    n = F.est("caoutchouc_noir", "flexible_noir", "tuyau_annele", "gaine_noire", "joint_caoutchouc", "joint_noir", "silicone_bleu", "nylon_bleu", "plastique_blanc", "manchon_rouge"); voile(F, n, .010, 1.4, g + 3); poussiere(F, n, .04, POUSSIERE, g + 4, 1.4)


def RELIEF_J(F):
    """porte basse : tissage croise tres fin, noye sous la peinture, sur la moitie interieure du biseau [M] photo Daher b ; hauteur [E]. Relief seul, sans couleur."""
    fl = F.est("pneu") & (np.abs(np.hypot(F.P[..., 1] - G.ESSIEU[1], F.P[..., 2] - G.ESSIEU[2]) - 6.72) < .66)      # flanc du pneu : l'ombre cuite sous les lettres en relief restait, noire, a partir du niveau 1 ou elles n'existent plus ; l'ombre de la gomme voisine la recouvre
    if fl.any(): d = int(.16 / F.px) * 2 + 1; q = np.where(fl, ND.maximum_filter(np.where(fl, F.ao, 0), size=d), 1); F.ao[fl] = np.maximum(F.ao[fl], ND.minimum_filter(q, size=d)[fl])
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
    t = F.est("chrome_dur"); yt = E[1] + 12.92 + 1.10      # trait du racleur : 1,10 in au-dessus du collier [M] photo Daher b (.655 de la partie visible, amortisseur enfonce de 69 %)
    if t.any():
        q = np.clip(br(F, t, (5.0, .030, 5.0), 3, 478), -2, 3); F.orm[..., 1] = np.where(t, np.clip(F.orm[..., 1] + .020 * np.clip(q, 0, 3), .08, .4), F.orm[..., 1]); F.c[t] *= (1 - .022 * np.clip(q[t], 0, 2))[:, None]
        an = np.clip((((x - G.X_JAMBE) * -.97 + (a - G.A_JAMBE) * .236) / np.maximum(np.hypot(x - G.X_JAMBE, a - G.A_JAMBE), .1) - .20) / .55, 0, 1); dy = y - yt - .030 * br(F, t, (.12, 9.0, .12), 2, 479) - .026 * br(F, t, (.75, 9.0, .75), 2, 483)      # an : cote fuselage, un peu vers l'avant, ou la photo montre les coulures
        F.teinte(t * np.exp(-(dy / (.020 + .020 * an)) ** 2) * np.clip(.36 + .50 * an + .60 * br(F, t, (.20, 9.0, .20), 3, 480), 0, 1) * .88, (.036, .026, .019), .48)
        F.teinte(t * (.25 + .75 * an) * np.exp(-((dy + .075) / .013) ** 2) * np.clip(1.6 * br(F, t, (.11, 9.0, .11), 2, 488) - .25, 0, 1) * .60, (.045, .033, .024), .46)      # quelques tirets juste sous le trait
        F.teinte(t * an * (dy > 0) * np.clip(1 - dy / (.10 + .30 * np.clip(br(F, t, (.22, 9.0, .22), 2, 481) + .35, 0, 1)), 0, 1) * np.clip(1.5 * br(F, t, (.075, 2.5, .075), 3, 482) + .25, 0, 1) * .62, (.060, .043, .031), .44)
    h = F.est("chrome", "chrome_dur"); F.orm[..., 1] = np.where(h, np.clip(F.orm[..., 1] + .020 * np.clip(br(F, h, (.10, 3.0, .10), 3, 475), 0, 3), .04, .4), F.orm[..., 1]); F.teinte(h * marche(y, G.Y_BAS_FUT - 1.2, G.Y_BAS_FUT) * (r < 1.6) * .09, (.160, .110, .060), .20)
    v = F.est("verin_gris", "verin_bronze", "or_verin"); voile(F, v, .014, .9, 476); creux(F, v, .12, (.070, .044, .022), .56, 477, .6); poussiere(F, v, .04)
    # pneu : axe parallele a x par l'essieu
    X = x - G.X_JAMBE; R, th = np.hypot(y - E[1], a - E[2]), np.arctan2(a - E[2], y - E[1]); Q = np.stack([X, R * np.cos(th), R * np.sin(th)], -1).astype(np.float32); u, s = F.est("pneu_use"), F.est("pneu"); g = u | s
    filets, long_, fin = _q(u, np.stack([X, R * 0, R * 0], -1).astype(np.float32), (.09, 1, 1), 3, 481), _q(g, Q, 2.8, 4, 482), _q(g, Q, .22, 3, 483)
    F.teinte(u * np.clip(.34 + .14 * filets + .03 * long_ + .05 * fin, 0, .6), (.034, .031, .028), .78); F.teinte(u * marche(np.abs(X), 1.6, 2.4) * np.clip(.16 + .04 * long_, 0, .4), (.052, .047, .041), .80)
    ra = s & (np.abs(X) < 2.0) & (R > 7.9); F.c[ra] *= .42; F.teinte(g * ~ra * marche(F.ao + .05 * fin, .56, .26) * np.clip(.20 + .08 * long_, 0, .5), (.085, .073, .057), .84); F.teinte(s * np.clip(.05 + .02 * long_ + .02 * fin, 0, .2), (.045, .041, .036), .72)
    F.teinte(s * marche(R, 7.0, 8.2) * np.clip(.12 + .04 * long_, 0, .3), (.052, .047, .041), .76); F.teinte(s * marche(R, 5.5, 4.9) * .35, (.014, .013, .012), .50); rayures(F, u, 140, (.12, .9), (.020, .019, .018), .82, 0, 484, None, .5)
    # jante, frein, disque : la poussiere noire de freinage reste au fond des creux, du cote du frein
    n = F.est("jante_grise", "jante_levre"); voile(F, n, .008, 1.2, 485); creux(F, n, .16, (.058, .050, .042), .54, 486, .4); eclats(F, n, .10, (.005, .014), None, 487, (((.120, .114, .104), .6), ((.040, .036, .032), .4)))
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
    d = getattr(F, "rivets", None); d = _rivets_logement(F) if d is None else d; F.teinte(np.exp(-((d - .102) / .030) ** 2) * .30, (.200, .180, .150), .48)
    for p in (G.ROTULE_AV, G.ROTULE_AR, G.VERIN_FIXE): foyer(F, b, p, 1.5, .10, (.120, .084, .048), .36, .5, 603, axe=(0, 0, 1))
    poussiere(F, b & (F.N[..., 1] > .4), .07, (.250, .212, .160), 604, .8)
    q = F.est("fuselage_ext"); creux(F, q, .06, (.060, .052, .042), .55, 605, .8); c = np.asarray(G.PUITS_ROUE["centre"], float); r = np.hypot(x - c[0], a - c[1]); m = q & (r < G.PUITS_ROUE["r"] + 1.5) & (F.N[..., 1] < -.5); F.teinte(m * np.exp(-((r - 7.4) / 1.9) ** 2) * np.clip(.55 + .25 * br(F, m, (.5, .5, .5), 3, 606), 0, 1) * .085, (.085, .076, .064), .40)
    _metaux_train(F, 611)


def ATLAS_X(F):
    """mecanisme des volets, timonerie, logements, longerons."""
    l = F.est("nid_blanc", "aile_int_blanc", "composite_blanc", "primaire_jaune", "primaire_vert", "peinture_blanche", "gris_boitier"); creux(F, l, .11, (.085, .066, .044), .48, 522, 1.0); poussiere(F, l, .03, POUSSIERE, 523, 2.2)      # logement propre : une ombre dans les angles, sans nuage
    c = F.est("rail_creme"); creux(F, c, .13, (.090, .060, .030), .48, 525, .6); n = F.est("rail_nu")
    for q, d in ((G.RAIL_I, 12.0), (G.RAIL_C, 9.0), (G.RAIL_E, 12.0)):                # graisse chassee de la glissiere par les galets ; piste polie le long de l'arc
        for m, sorte in ((c, 0), (n, 1)):
            if not m.any(): continue
            w = np.asarray(q.sht(F.P[m].reshape(-1, 3)), np.float32); ro, ph, t = np.hypot(w[:, 0], w[:, 1]), np.arctan2(w[:, 0], w[:, 1]), np.abs(w[:, 2]); pres = (t < 40) & (np.abs(ro - q.R) < 60)
            V = np.zeros(m.shape + (3,), np.float32); V[m] = np.stack([ro / 25.4, ph * q.R / 25.4, t / 25.4], 1); z = m.copy(); z[m] = pres
            if not z.any(): continue
            e = np.zeros(m.shape, np.float32); e[m] = np.abs(ro - q.R) - d
            if sorte == 0: k = np.where(z, np.exp(-(np.clip(e, 0, None) / 5.0) ** 2) * np.clip(.35 + .55 * _q(z, V, (.18, .9, .5), 4, 526), 0, 1.1), 0); F.teinte(k * .15, GRAISSE, .30)
            else: s = _q(z, V, (.035, 6.0, 1.0), 3, 527); F.orm[..., 1] = np.where(z, np.clip(F.orm[..., 1] + .050 * s, .14, .6), F.orm[..., 1]); F.teinte(z * np.clip(-.05 + .35 * _q(z, V, (.12, 1.4, .3), 4, 528), 0, .8) * .13, (.070, .042, .020), .26)
    for q in (G.RAIL_I, G.RAIL_E):                                                   # gouttelettes et empreintes de graisse autour des verins a vis
        foyer(F, l | c, G.pivot(q), 1.6, .11, GRAISSE, .34, 1.0, 531); foyer(F, l | c, G.ecrou(q, 0.0), 1.4, .12, GRAISSE, .34, .9, 532)
    v = F.est("vis_noire"); creux(F, v, .45, (.120, .064, .022), .50, 533, .25); g = F.est("graisse"); F.orm[..., 1] = np.where(g, np.clip(.24 + .06 * br(F, g, .25, 3, 534), .12, .5), F.orm[..., 1])
    b = F.est("verin_volet_noir"); voile(F, b, .012, .8, 535); poussiere(F, b, .05, POUSSIERE, 536, .9); creux(F, b, .14, (.080, .046, .020), .52, 537, .4); poussiere(F, F.est("bielle_alu"), .04); _metaux(F, 541)
