# -*- coding: utf-8 -*-
"""Patine des ailes et du train principal : un avion de 2024 bien entretenu, lave souvent, qui vole. Outils et repere : patine.py ; F.P est en pouces dans H, etat de repos (volets rentres, train sorti et detendu), aile gauche.
Ce que montrent les photos (F-HAHF, N961PG, N4MD, N883CA, N101NX) : peaux nettes, film gris a peine visible sous l'aile, boudins mats un peu blanchis au bord d'attaque, graisse brune sur les vis et au bord des glissieres,
poussiere noire de frein sur la demi-jante exterieure et l'etrier, projections de la roue sur la fourche, les portes et le plafond du puits. Rien de rouille, rien de casse."""
import numpy as np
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
    for f in ("acier_nu", "acier_phosphate", "acier_usine", "cadmium_jaune", "visserie", "vis_noire", "bronze", "acier_poli"): creux(F, F.est(f), .42 * k, (.080, .050, .026), .68, g, .35)
    m = F.est("alu_brosse", "alu_brut", "inox", "inox_poli", "plaque_alu", "or_verin", "verin_bronze", "bielle_alu"); voile(F, m, .045, 1.4, g + 1); creux(F, m, .30 * k, (.085, .070, .050), .62, g + 2, .5)
    n = F.est("caoutchouc_noir", "flexible_noir", "tuyau_annele", "gaine_noire", "joint_caoutchouc", "joint_noir", "silicone_bleu", "nylon_bleu", "plastique_blanc", "manchon_rouge"); voile(F, n, .03, 1.4, g + 3); poussiere(F, n, .16, POUSSIERE, g + 4, 1.4)


def _peinture(F, g):
    """peinture exterieure : brillance un peu inegale, poussiere tres legere dessus, film gris etire par le vent dessous."""
    p = F.est("fuselage_ext", "vis_peinte"); voile(F, p, .012, 9.0, g); poussiere(F, p, .030, POUSSIERE, g + 1, 7.0); creux(F, p, .20, (.060, .052, .042), .55, g + 2, .8)
    b = p & (F.N[..., 1] < -.3); k = b * np.clip(-.10 + .45 * br(F, b, (2.6, 2.6, 18.0), 4, g + 3), 0, 1); F.teinte(k * .075, (.190, .180, .160), .30)
    x, a = F.P[..., 0], F.P[..., 2]; r = b & (np.abs(x - G.X_JAMBE) < 22) & (a < -166); eclats(F, r, .030, (.008, .026), np.exp(-((x - G.X_JAMBE) / 9.0) ** 2), g + 4, (((.140, .140, .138), .7), ((.330, .330, .320), .3)))      # gravillons lances par la roue sous l'aile et le volet
    return p


def ATLAS_W(F):
    """peaux, boudins, winglet, cloison, marche."""
    p = _peinture(F, 401); x, a = F.P[..., 0], F.P[..., 2]
    B = G.BOUCHON; d, e = B["a"] - a, np.abs(x - B["x"]); m = p & (F.N[..., 1] > .3) & (d > 0) & (d < 26) & (e < 5)      # trace de carburant sechee derriere le bouchon
    if m.any(): k = np.where(m, np.exp(-(e / (1.3 + .05 * d)) ** 2) * np.exp(-d / 10.0) * np.clip(.4 + .5 * br(F, m, (.5, .5, 6.0), 4, 411), 0, 1), 0); F.teinte(k * .14, (.300, .240, .130), .24)
    v = F.est("degivreur"); voile(F, v, .040, 3.0, 412); nez = v * np.exp(-((a_ba(x) - a) / 1.1) ** 2); F.teinte(nez * np.clip(.30 + .20 * br(F, v, (2.0, .8, .8), 4, 413), 0, .8), (.052, .051, .049), .60)
    F.teinte(v * np.clip(-.05 + .30 * br(F, v, (5.0, 1.2, 1.2), 4, 414), 0, .6) * .35, (.045, .044, .042), .58); eclats(F, v & (np.abs(a_ba(x) - a) < 1.4), .010, (.020, .055), None, 415, (((.260, .235, .150), .5), ((.160, .150, .120), .5)))      # insectes
    s = F.est("antiderapant"); voile(F, s, .05, 2.0, 416); k = s * np.clip(.25 + .40 * br(F, s, (2.6, 1.0, 3.4), 4, 417), 0, 1); F.teinte(k * .30, (.150, .130, .105), .86); _metaux(F, 421)


def ATLAS_Y(F):
    """volets, ailerons, spoilers, carenages, faces exterieures des portes du train."""
    p = _peinture(F, 431); y = F.P[..., 1]; r = p & (y < G.ESSIEU[1] + 17); k = r * marche(y, G.ESSIEU[1] + 16, G.ESSIEU[1] - 4) * np.clip(.05 + .45 * br(F, r, (1.6, 1.2, 1.6), 4, 441), 0, 1); F.teinte(k * .20, TERRE, .46)      # porte basse, pres du sol
    eclats(F, r, .10, (.006, .024), marche(y, G.ESSIEU[1] + 16, G.ESSIEU[1] - 6), 442, (((.150, .148, .144), .6), ((.050, .044, .036), .4)))
    for q in (G.RAIL_I, G.RAIL_C, G.RAIL_E):                                        # joint des demi-carenages : la graisse des galets finit la, etiree vers l'arriere
        w = np.asarray(q.sht(F.P[p].reshape(-1, 3)), np.float32); s = np.full(p.shape, 999.0, np.float32); t = s.copy(); s[p], t[p] = w[:, 0], np.abs(w[:, 2]); m = p & (t < 95) & (s > -6) & (s < 190) & (F.N[..., 1] < .2)
        if m.any(): k = np.where(m, np.exp(-np.maximum(s, 0) / 55.0) * np.clip(-.15 + .55 * br(F, m, (.35, .35, 3.2), 4, 443), 0, 1), 0); F.teinte(k * .26, (.130, .100, .066), .34)
    _metaux(F, 451)


def ATLAS_J(F):
    """jambe, roue, frein, puits, faces interieures des portes."""
    x, y, a = F.P[..., 0], F.P[..., 1], F.P[..., 2]; E = np.asarray(G.ESSIEU, float); sous = y < G.Y_PEAU_JAMBE + 1.0
    # peintures blanches du train (dehors) et du puits (dedans)
    b = F.est("train_blanc", "aile_int_blanc", "composite_blanc", "nid_blanc", "primaire_vert", "primaire_jaune", "soute_kaki", "noir_mat"); voile(F, b, .040, 2.2, 461); creux(F, b, .55, (.095, .066, .038), .60, 462)
    j = b & sous & (np.abs(x - G.X_JAMBE) < 12); bas = marche(y, E[1] + 24, E[1] + 4); av = np.clip(F.N[..., 2], 0, 1); r = np.hypot(x - G.X_JAMBE, a - G.A_JAMBE)
    g = j & (np.abs(y - G.Y_BAS_FUT) < 1.1); k = g * marche(np.abs(y - G.Y_BAS_FUT), 1.05, .05) * marche(r, 1.1, 1.6) * np.clip(.25 + .75 * br(F, g, (.5, .16, .5), 4, 463), 0, 1.25); F.teinte(k * .62, (.260, .115, .030), .36)      # graisse au bord du fut, la ou le tube coulisse
    for p, ra in ((G.COMPAS_H0, .95), (G.COMPAS_B0, .95), (G.COMPAS_S0, .85), (G.VERIN_TIGE0, 1.3), (G.BIELLE_FUT0, .8)): foyer(F, j, p, ra, .42, (.095, .062, .032), .38, .6, 464, axe=(1, 0, 0))
    for p in (G.ROTULE_AV, G.ROTULE_AR, G.VERIN_FIXE): foyer(F, b, p, 1.9, .40, (.100, .064, .032), .38, .8, 465, axe=(0, 0, 1))
    poussiere(F, j, .18); k = j * marche(y, E[1] + 11.5, E[1] + 1) * np.clip(-.12 + .5 * br(F, j, .8, 4, 466), 0, 1); F.teinte(k * .34, (.150, .118, .082), .52)      # projections de la roue sur la demi-fourche
    eclats(F, j, .16, (.006, .030), .10 + 1.5 * bas * (.35 + av) + .4 * av, 467); eclats(F, j & (y < E[1] + 11), .14, (.004, .010), .2 + av, 468, (((.028, .024, .020), 1.0),))
    # puits : ce que la roue rentree y depose
    w = b & ~sous; coulures(F, w, .30, (.100, .068, .036), 471, .30, 6.0, 1.0); poussiere(F, w & (F.N[..., 1] > .4), .28, (.250, .205, .150), 472, 2.0); c = np.asarray(G.PUITS_ROUE["centre"], float); q = np.hypot(x - c[0], a - c[1])
    m = w & (q < G.PUITS_ROUE["r"] + 1.5); k = m * np.exp(-((q - 7.4) / 2.6) ** 2) * np.clip(.10 + .5 * br(F, m, (1.6, 1.6, 1.6), 4, 473), 0, 1); F.teinte(k * .34, (.085, .072, .058), .56); eclats(F, m, .10, (.010, .034), None, 474)
    # chrome et verins
    h = F.est("chrome"); F.orm[..., 1] = np.where(h, np.clip(F.orm[..., 1] + .030 * np.clip(br(F, h, (.10, 3.0, .10), 3, 475), 0, 3), .04, .4), F.orm[..., 1]); F.teinte(h * marche(y, G.Y_BAS_FUT - 1.6, G.Y_BAS_FUT) * (r < 1.6) * .25, (.160, .110, .060), .20)
    v = F.est("verin_gris", "verin_bronze", "or_verin"); voile(F, v, .07, .9, 476); creux(F, v, .45, (.070, .044, .022), .64, 477, .6); poussiere(F, v, .16)
    # pneu : axe parallele a x par l'essieu
    X = x - G.X_JAMBE; R, th = np.hypot(y - E[1], a - E[2]), np.arctan2(a - E[2], y - E[1]); Q = np.stack([X, R * np.cos(th), R * np.sin(th)], -1).astype(np.float32); u, s = F.est("pneu_use"), F.est("pneu"); g = u | s
    filets, long_, fin = _q(u, np.stack([X, R * 0, R * 0], -1).astype(np.float32), (.09, 1, 1), 3, 481), _q(g, Q, 2.8, 4, 482), _q(g, Q, .22, 3, 483)
    F.teinte(u * np.clip(.40 + .14 * filets + .07 * long_ + .06 * fin, 0, .7), (.034, .031, .028), .80); F.teinte(u * marche(np.abs(X), 1.6, 2.4) * np.clip(.22 + .10 * long_, 0, .5), (.060, .054, .046), .84)
    F.teinte(g * marche(F.ao + .05 * fin, .58, .26) * np.clip(.30 + .22 * long_, 0, .8), (.105, .088, .066), .90); F.teinte(s * np.clip(.08 + .06 * long_ + .03 * fin, 0, .3), (.050, .045, .039), .70)
    F.teinte(s * marche(R, 7.0, 8.2) * np.clip(.20 + .10 * long_, 0, .5), (.060, .054, .046), .80); F.teinte(s * marche(R, 5.5, 4.9) * .35, (.014, .013, .012), .45); rayures(F, u, 180, (.12, .9), (.020, .019, .018), .9, 0, 484, None, .6)
    # jante, frein, disque : poussiere noire de freinage du cote exterieur
    n = F.est("jante_argent"); voile(F, n, .035, 1.2, 485); creux(F, n, .60, (.052, .042, .032), .66, 486, .5); eclats(F, n, .35, (.007, .022), None, 487, (((.100, .095, .085), .6), ((.030, .026, .022), .4)))
    k = n * marche(x, G.ROUE_X["joint"] - .4, G.ROUE_X["rebord_ext"]) * np.clip(.30 + .28 * _q(n, Q, (.8, 1.4, 1.4), 4, 488), 0, 1); F.teinte(k * .42, SUIE, .58)
    c = F.est("frein_gris"); voile(F, c, .05, .9, 491); creux(F, c, .70, (.045, .036, .028), .72, 492, .5); k = c * np.clip(.18 + .30 * br(F, c, (.7, .7, .7), 4, 493), 0, 1); F.teinte(k * .40, SUIE, .60); poussiere(F, F.est("garniture_frein"), .35, (.120, .100, .080), 494, .5)
    d = F.est("disque_acier"); sillons = _q(d, np.stack([R, R * 0, R * 0], -1).astype(np.float32), (.07, 1, 1), 3, 495); F.orm[..., 1] = np.where(d, np.clip(F.orm[..., 1] + .055 * sillons, .14, .7), F.orm[..., 1]); F.c[d] *= (1 + .10 * np.clip(sillons[d], -2, 2))[:, None]; F.teinte(d * marche(R, 4.30, 4.56) * .55, (.120, .078, .050), .56); F.teinte(d * marche(R, 2.7, 2.4) * .45, (.090, .062, .042), .58)
    _metaux(F, 501); eclats(F, F.est("fuselage_ext"), .05, (.006, .022), None, 509)


def ATLAS_X(F):
    """mecanisme des volets, timonerie, logements, longerons."""
    l = F.est("nid_blanc", "aile_int_blanc", "composite_blanc", "primaire_jaune", "primaire_vert", "peinture_blanche", "gris_boitier"); voile(F, l, .030, 2.6, 521); creux(F, l, .38, (.085, .066, .044), .56, 522, 1.0); poussiere(F, l, .14, POUSSIERE, 523, 2.2)
    c = F.est("rail_creme"); voile(F, c, .040, 1.2, 524); creux(F, c, .45, (.090, .060, .030), .60, 525, .6); n = F.est("rail_nu")
    for q, d in ((G.RAIL_I, 12.0), (G.RAIL_C, 9.0), (G.RAIL_E, 12.0)):                # graisse chassee de la glissiere par les galets ; piste polie le long de l'arc
        for m, sorte in ((c, 0), (n, 1)):
            if not m.any(): continue
            w = np.asarray(q.sht(F.P[m].reshape(-1, 3)), np.float32); ro, ph, t = np.hypot(w[:, 0], w[:, 1]), np.arctan2(w[:, 0], w[:, 1]), np.abs(w[:, 2]); pres = (t < 40) & (np.abs(ro - q.R) < 60)
            V = np.zeros(m.shape + (3,), np.float32); V[m] = np.stack([ro / 25.4, ph * q.R / 25.4, t / 25.4], 1); z = m.copy(); z[m] = pres
            if not z.any(): continue
            e = np.zeros(m.shape, np.float32); e[m] = np.abs(ro - q.R) - d
            if sorte == 0: k = np.where(z, np.exp(-(np.clip(e, 0, None) / 5.0) ** 2) * np.clip(.35 + .55 * _q(z, V, (.18, .9, .5), 4, 526), 0, 1.1), 0); F.teinte(k * .55, GRAISSE, .30)
            else: s = _q(z, V, (.035, 6.0, 1.0), 3, 527); F.orm[..., 1] = np.where(z, np.clip(F.orm[..., 1] + .050 * s, .14, .6), F.orm[..., 1]); F.teinte(z * np.clip(-.05 + .35 * _q(z, V, (.12, 1.4, .3), 4, 528), 0, .8) * .5, (.070, .042, .020), .26)
    for q in (G.RAIL_I, G.RAIL_E):                                                   # gouttelettes et empreintes de graisse autour des verins a vis
        foyer(F, l | c, G.pivot(q), 3.4, .26, GRAISSE, .34, 2.0, 531); foyer(F, l | c, G.ecrou(q, 0.0), 2.6, .30, GRAISSE, .34, 1.6, 532)
    v = F.est("vis_noire"); creux(F, v, .85, (.120, .064, .022), .86, 533, .25); g = F.est("graisse"); F.orm[..., 1] = np.where(g, np.clip(.24 + .06 * br(F, g, .25, 3, 534), .12, .5), F.orm[..., 1])
    b = F.est("verin_volet_noir"); voile(F, b, .05, .8, 535); poussiere(F, b, .22, POUSSIERE, 536, .9); creux(F, b, .40, (.080, .046, .020), .62, 537, .4); poussiere(F, F.est("bielle_alu"), .14); _metaux(F, 541)
