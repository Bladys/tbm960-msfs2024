# -*- coding: utf-8 -*-
"""Patine du fuselage : avion en service, tres bien entretenu. Outils et repere : patine.py. Tout est place dans l'espace de l'avion.
Observations : N330KT et F-HAHF (salons), N961PG et OE-EMH (en exploitation) : peinture lustree ; voile de poussiere sur les dessus ; trainees fines sous le ventre et derriere les fentes ;
marchepieds et seuils un peu rayes par les chaussures ; gomme des degivreurs ternie, brillante la ou l'air l'essuie. Cuirs, garnitures et moquette sont unis et propres sur toutes les photos de cabine : presque aucune salissure."""
import numpy as np
from patine import *

PORTES = (((22.0, -15.0, -218.0), 15.0), ((21.0, -11.0, -130.0), 10.0))          # la ou l'on entre : seuils de la porte de cabine et de la porte pilote


def _peinture(F, ventre=1.0):
    p = F.est("fuselage_ext", "ventre_ext", "vis_peinte")
    if not p.any(): return
    # peinture lustree d'un avion bien entretenu : aucun nuage ; un grain de brillance a l'echelle de la peau d'orange, et des traces douces derriere les seules vraies sources (trois a quatre fois plus faibles qu'en 0.7.0)
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; g = br(F, p, .35, 3, 81); F.orm[..., 1] = np.where(p, np.clip(F.orm[..., 1] + .006 * np.clip(g, -1.5, 1.5), .05, .95), F.orm[..., 1])
    def trace(x, a, y0, y1, l0, l1, long, force, couleur, rug, k=1.0):          # x, a : la source ; y0..y1 : hauteurs ou la trace peut tomber ; l0 -> l1 : demi-largeur au depart et au bout ; long : longueur vers l'arriere
        s = a - Z; t = np.clip(s / long, 0, 1); q = p & (s > -.3) & (s < long) & (Y > y0) & (Y < y1)
        if not q.any(): return
        w = l0 + (l1 - l0) * t; F.teinte(q * np.exp(-((X - x) / w) ** 2) * marche(s, -.3, .5) * (1 - t) ** 1.6 * force * k, couleur, rug)
    trace(11.0, -90.4, -40, -12, .30, 1.1, 20.0, .085 * ventre, (.105, .090, .060), .30); trace(0.0, -93.4, -40, -12, 3.2, 5.0, 34.0, .055 * ventre, (.085, .078, .066), .36)          # purge de carburant ; poussiere jetee par la roue avant hors du puits
    q = p & (Z < -73) & (Z > -128)
    for c, f in ((1, .030), (-1, .036)): h = (Y - 1.8 - .022 * (-73.0 - Z)) / (4.2 + .055 * (-73.0 - Z)); F.teinte(q * (X * c > 14) * np.exp(-h * h) * marche(Z, -128.0, -76.0) * f, (.055, .050, .044), .34)          # suie des deux echappements, un souffle : on ne la voit que sur une peinture claire
    creux(F, p, .07, (.050, .043, .034), .45, 84, .8); eclats(F, p & (Z > -100) & (Y < 0), .003, (.010, .026), None, 85); eclats(F, p & (Y < -20), .004, (.010, .028), None, 86)
    v = F.est("vis_peinte"); eclats(F, v, .3, (.008, .020), None, 87, (((.42, .42, .43), .6), ((.10, .095, .085), .4)))


def _metaux(F, k=1.0):
    for f in ("acier_nu", "acier_phosphate", "cadmium_jaune", "visserie", "bronze"): creux(F, F.est(f), .50 * k, (.080, .045, .022), .68, 91, .35)
    m = F.est("alu_brut", "alu_brosse", "inox"); voile(F, m, .06, 1.4, 92); creux(F, m, .42 * k, (.070, .062, .052), .60, 93, .5); po = F.est("alu_poli_ext"); voile(F, po, .02, 3.0, 92); creux(F, po, .20 * k, (.070, .068, .066), .40, 93, .5); rayures(F, m | po, 90, (.10, .9), (.70, .70, .70), .28, 1.0, 94, None, .45 * k)
    poussiere(F, F.est("joint_caoutchouc", "caoutchouc_noir", "joint_noir"), .16, (.20, .18, .15), 95, 2.0); poussiere(F, F.est("degivreur"), .05, (.20, .18, .15), 95, 6.0)


def _passage(F, noms, force=1.0):
    """usure au passage : rayures claires et semelles noires pres des portes."""
    m = F.est(*noms)
    if not m.any(): return
    pr = np.zeros(m.shape, np.float32)
    for p, r in PORTES: pr = np.maximum(pr, np.exp(-(np.linalg.norm(F.P - np.asarray(p, np.float32), axis=-1) / r) ** 2))
    ho = m & (F.N[..., 1] > .6); b = br(F, m, (3.0, 2.0, 3.0), 4, 101); F.teinte(m * pr * np.clip(.15 + .4 * b, 0, 1) * .34 * force, (.120, .104, .082), .66); rayures(F, ho & (pr > .3), 130, (.2, 1.6), (.030, .029, .028), .6, 0, 102, None, .40 * force)


def _bois(F):
    """placage de noyer verni : fibres etirees dans la longueur, veines plus sombres et irregulieres."""
    m = F.est("bois_vernis")
    if not m.any(): return
    f = br(F, m, (.10, .10, 7.0), 3, 151); v = br(F, m, (.55, .55, 16.0), 3, 152); k = np.clip(1 + .16 * f, .5, 1.6) * (1 - .55 * marche(np.abs(np.sin(2.3 * v + .5 * f)), .80, .99)); F.c[m] *= k[m][:, None]


def _feutre(F):
    """feutre du coffre avant : gris chine, fibres claires et sombres melees [P] coffre d'un TBM 960."""
    m = F.est("garniture_grise") & (F.P[..., 2] > -97) & (F.P[..., 2] < -72)
    if not m.any(): return
    b = br(F, m, (.09, .09, .16), 2, 153); g = br(F, m, (.9, .9, 2.6), 3, 154); F.c[m] = np.clip(F.c[m] * .74 * (1 + .13 * b[m] + .05 * g[m])[:, None], .02, .6); F.orm[..., 1][m] = .92


def peau(F):
    _peinture(F); _metaux(F); m = F.est("primaire_vert"); voile(F, m, .05, 3.0, 111); poussiere(F, m, .25, (.24, .21, .16), 112, 3.0); a = F.est("antenne_blanche", "composite_blanc", "autocollant_blanc"); voile(F, a, .03, 2.0, 113); creux(F, a, .35, (.10, .085, .065), .60, 114, .6)


def empennage(F):
    """queue et petits equipements d'un avion bien entretenu et lustre : aucun nuage sur la peinture, la salete reste pres d'une vraie source et trois a quatre fois plus faible qu'en 0.7.0.
    Sources gardees : air tiede et gras sorti des ouies du ventre, fond des joints. Boudins : noir uni, polis comme un miroir (N14NX, N961PG, N4MD)."""
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; p = F.est("fuselage_ext", "ventre_ext", "vis_peinte", "peinture_blanche"); g = br(F, p, .35, 3, 121); F.orm[..., 1] = np.where(p, np.clip(F.orm[..., 1] + .006 * np.clip(g, -1.5, 1.5), .05, .95), F.orm[..., 1])          # grain de brillance seulement, a l'echelle de la peau d'orange
    b = br(F, p, (.35, 6.0, 14.0), 3, 122); k = p * np.clip(-F.N[..., 1], 0, 1) * marche(Z, -298.0, -304.0) * marche(Z, -346.0, -322.0) * marche(np.abs(X), 7.5, 5.0) * marche(Y, 14.0, 10.0) * np.clip(-.35 + .55 * b, 0, 1); F.teinte(k * .10, (.075, .066, .052), .34)      # filets derriere les ouies
    creux(F, p, .07, (.050, .043, .034), .45, 123, .8)
    m = F.est("alu_brosse", "alu_poli_ext", "alu_brut", "inox", "plaque_alu", "visserie", "cadmium_jaune", "cuivre", "bronze", "acier_nu", "acier_phosphate", "tresse_metal"); creux(F, m, .14, (.080, .066, .048), .58, 124, .4)
    n = F.est("antenne_blanche", "antenne_noire", "composite_blanc", "composite_noir", "autocollant_blanc", "gris_boitier"); creux(F, n, .09, (.100, .088, .070), .52, 125, .6)
    d = F.est("degivreur")
    if d.any(): F.c[d] = (.0098, .0098, .0104); F.orm[..., 1][d] = .19; F.orm[..., 2][d] = 0.0      # uni : ni bruit de couleur, ni eclats, ni voile


def ouvrants(F):
    _peinture(F); _metaux(F); g = F.est("cadre_porte_gris", "soute_gris", "soute_blanc", "primaire_vert"); voile(F, g, .03, 2.5, 131); creux(F, g, .24, (.100, .088, .070), .50, 132, 1.0); poussiere(F, g, .08, (.28, .24, .18), 133, 2.4); eclats(F, g, .10, (.010, .036), None, 134)
    _passage(F, ("cadre_porte_gris", "alu_brosse", "inox", "alu_brut")); t = F.est("antiderapant"); poussiere(F, t, .16, (.12, .108, .090), 135, 1.1); F.teinte(t * np.clip(F.N[..., 1], 0, 1) * np.clip(-.1 + .5 * br(F, t, (.9, .9, .9), 4, 136), 0, 1) * .14, (.080, .075, .068), .80)
    _cabine(F, 137)


def _cabine(F, g):
    """garnitures et plastiques : a peine un voile ; une trace d'ombre au fond des joints, dans le ton de la matiere (une crasse unique ferait des nuages clairs sur le noir)."""
    n = F.est("garniture_claire", "garniture_grise", "garniture_noire", "cadre_porte_gris", "plastique_blanc", "plastique_noir"); voile(F, n, .010, 3.0, g); creux(F, F.est("garniture_claire", "cadre_porte_gris", "plastique_blanc"), .10, (.26, .24, .20), .34, g + 1, 1.6); _bois(F); _feutre(F)


def _meubles(F):
    """parois basses, table, rails et soute (module cabine_meubles). Ses finitions en z_ viennent apres les 126 numerotees : on les reconnait a leur numero nul, puis a leur couleur, lue dans finitions.py (elle peut donc changer en une ligne), et a leur place."""
    m = (F.num < 0) & ~F.vide
    if not m.any(): return
    from finitions import F as FI
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; metal = m & (F.orm[..., 2] > .45); d = np.minimum(np.abs(np.abs(X) - 5.05), np.abs(np.abs(X) - 15.15))

    def ton(*noms):          # pixels de l'une de ces finitions : meme teinte (rapport des composantes) et meme clarte, a la modulation de la cuisson et a la crasse des creux pres
        q = np.zeros(m.shape, bool)
        for n in noms: c = np.asarray(FI[n][0], np.float32); k = F.c @ c / (c @ c); q |= m & ~metal & (k > .30) & (k < 1.40) & (np.abs(F.c - k[..., None] * c).max(-1) < .035 * c.max() + .004)
        return q
    cuir = ton("z_cuir_paroi", "z_moule_paroi"); sombre = cuir.sum() < 2000; cuir = ton("z_cuir_ebene", "z_moule_ebene") if sombre else cuir; sable = ton("z_sable") & ~cuir
    if cuir.sum() < 2000: return                                                                            # pas la planche des meubles
    # cuir et garniture : marbrure a peine visible, brillance qui varie comme sur une vraie peau, un peu plus lustree sur le dessus des accoudoirs, ombre brune et mince au fond des joints
    a, b = br(F, cuir, .55, 3, 161), br(F, cuir, 5.0, 3, 162); F.c[cuir] *= (1 + .012 * np.clip(a[cuir], -2, 2) + .014 * np.clip(b[cuir], -2, 2))[:, None]; F.orm[..., 1][cuir] = np.clip(F.orm[..., 1][cuir] + .012 * np.clip(a[cuir], -2, 2) + .018 * np.clip(b[cuir], -2, 2), .3, .8)
    bras = cuir & (F.N[..., 1] > .35) & (Y > 2.2) & (Y < 5.2); F.orm[..., 1][bras] -= .05 * marche(F.N[..., 1][bras], .35, .9); creux(F, cuir, .22, (.011, .012, .014) if sombre else (.120, .088, .060), .50, 163, .8); creux(F, sable, .14, (.260, .215, .160), .60, 164, 1.0)
    # bois des tablettes, s'il est choisi (TABLETTES_EN) : placage mat, fil dans le sens de l'avion, pores fins et allonges, veines lentes ; deux fois plus discret sur le bois clair
    bois = ton("z_bois_sombre", "z_bois_clair") & ~cuir & ~sable
    if bois.sum() > 20000:
        g = .5 if F.c[bois].mean() > .3 else 1.0; f1, f2, f3 = (br(F, bois, q, o, s)[bois] for q, o, s in (((.045, .045, 1.9), 3, 171), ((.24, .24, 9.0), 3, 172), ((1.7, 1.7, 15.0), 2, 173))); F.c[bois] *= np.clip(1 + g * (.13 * f1 + .11 * f2 + .07 * f3), .5, 1.6)[:, None]; F.orm[..., 1][bois] = np.clip(F.orm[..., 1][bois] + .03 * f1, .25, .7)
    # rails : trous de blocage de 20 mm au pas de 25,4 mm, bord chanfreine, gorge sombre ; ombre constante, car les troncons partagent la meme place
    r = metal & (Y < -15.3) & (Y > -16.2) & (d < .72)
    if r.any():
        t = np.hypot(d, (Z % 1.0) - .5); fond = r & (Y < -15.52) & (d < .24); trou = r & ~fond & (F.N[..., 1] > .6) & (d < .60); px = max(F.px, .012)
        F.ao[r] = np.where(fond[r], .45, .92); F.teinte(fond * 1.0, (.055, .054, .052), .55, .6); F.teinte(trou * marche(t, .455 + px / 2, .425) * .55, (.66, .66, .66), .24, 1.0); F.teinte(trou * marche(t, .400 + px / 2, .400 - px / 2), (.020, .019, .018), .62, .2)
        rayures(F, r & (F.N[..., 1] > .6), 60, (.3, 1.6), (.62, .62, .62), .26, 1.0, 165, None, .35)
# fin _meubles


def _parois(F):
    """garnitures hautes, plafond et arche (module cabine_parois). Leurs finitions zp_ n'ont pas de numero : on les reconnait a leur teinte sable, en avant de la soute. Marbrure a peine visible, brillance qui varie d'un panneau a l'autre, ombre brune et mince au fond des joints et des plis."""
    m = (F.num < 0) & ~F.vide & (F.orm[..., 2] < .10) & (np.abs(F.c[..., 0] - .610) < .04) & (np.abs(F.c[..., 2] - .418) < .04)
    if (m & (F.P[..., 2] > -170)).sum() < 100: return
    a, b = br(F, m, .8, 3, 171), br(F, m, 9.0, 3, 172); F.c[m] *= (1 + .010 * np.clip(a[m], -2, 2) + .012 * np.clip(b[m], -2, 2))[:, None]; F.orm[..., 1][m] = np.clip(F.orm[..., 1][m] + .012 * np.clip(a[m], -2, 2) + .020 * np.clip(b[m], -2, 2), .3, .8); creux(F, m, .20, (.300, .238, .170), .56, 173, 1.0)
    # haut-parleur du plafond d'entree : fentes de 1,5 mm de l'avant vers l'arriere, dans un hexagone allonge [M] F-HAHF
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; h = m & (Y > 30.5) & (np.abs(X) < 3.25) & (Z < -153.3) & (Z > -157.1)
    if h.any(): i = np.round(X / .197) * .197; l = 1.72 - np.clip(np.abs(i) - 2.1, 0, 9) * 1.02; w = max(F.px, .012); k = h * marche(np.abs(X - i), .036 + w / 2, .036 - w / 2) * marche(np.abs(Z + 155.2) - l, w, 0); F.teinte(k * .82, (.050, .043, .036), .72); F.ao = np.where(k > .3, F.ao * .5, F.ao)
# fin _parois


def cabine(F):
    _meubles(F); _parois(F); _cabine(F, 141); _metaux(F, .35)
    s = F.est("cuir_clair"); voile(F, s, .018, 1.6, 143); creux(F, s, .16, (.200, .150, .100), .36, 144, 1.0); voile(F, F.est("cuir_noir"), .005, 3.0, 147); m = F.est("moquette")
    if m.any(): b = br(F, m, (1.6, 1.0, 1.6), 4, 145); F.c[m] *= (1 + .05 * np.clip(b[m], -2, 2))[:, None]; poussiere(F, m, .05, (.10, .092, .080), 146, 2.2)
    _passage(F, ("moquette",), .22)
