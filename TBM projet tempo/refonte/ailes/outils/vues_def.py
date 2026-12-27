# -*- coding: utf-8 -*-
"""Vues de controle de la zone ailes, par lots (voir_z.py lots=repos,volet,pres,debout). Une vue : nom, type (vue nommee de famille.py) ou c (centre), d (direction vers la camera), large (pouces) ; etat, focale, ratio ; avion=1 : avec le fuselage."""
_t = lambda noms, **k: [dict(nom=n, type=n, avion=1, **k) for n in noms.split()]
_c = lambda nom, c, d, large, **k: dict(nom=nom, c=c, d=d, large=large, **k)
VO = "volet:1,aileron:10"
LOTS = dict(
    repos=_t("DESSUS DESSOUS AV AR PHOTO PHOTO_BAS BOUT FEUX AILERON"),
    volet=_t("VOLET VOLET_HAUT RAIL_I RAIL_C RAIL_E AILERON_BAS", etat=VO),
    pres=[_c("p_boudin_joint", (171.3, -3, -134), (.35, .25, 1), 16), _c("p_radar", (176, -6, -128), (.75, .12, 1), 26), _c("p_trappe", (94, -9, -154), (.25, -1, .2), 16), _c("p_rail", (113, -14, -176), (.75, -.45, -1), 16, etat="volet:1"),
          _c("p_art_aileron", (199.5, -4, -172), (-.35, -.75, -1), 14, etat=VO), _c("p_fente", (150, -9, -172), (.2, -.9, -.65), 34), _c("p_spoiler", (172, 0, -168), (.1, .9, -.55), 34), _c("p_meches", (228, 0, -180), (.4, .75, -1), 26)],
    debout=[_c("d_bout", (244, 3, -140), (6, 10.5, 85), 128, focale=24, ratio=.62, avion=1), _c("d_volet", (113, -8, -185), (12, 21.5, -88), 137, focale=24, ratio=.62, avion=1, etat="volet:1"), _c("d_sous", (118, -12, -160), (42, -20, 55), 108, focale=24, ratio=.62, avion=1)],
    # gros plans ajoutes au troisieme tour : joints, vis, articulations, ailerette
    plus=[_c("q_boudin_110", (110.2, -6, -131), (.3, .55, 1), 14), _c("q_ailerette", (247, 12, -160), (.9, .2, .9), 30), _c("q_saumon_vis", (240, 2, -150), (.5, 1, .5), 16), _c("q_carenage", (113, -14, -170), (1, -.5, .1), 26), _c("q_tab", (222, 0, -176), (.2, .7, -1), 22), _c("q_marche", (38, -8, -139), (.3, .9, .5), 26, avion=1),
          _c("q_purge", (83, -14, -160), (.3, -1, .4), 12), _c("q_bouchon", (202, -1, -150), (.2, 1, -.3), 14), _c("q_pitot", (149, -9, -160), (.8, -.6, .8), 20), _c("q_fente_int", (199, 0, -170), (.2, 1, -.5), 14), _c("q_nez_volet", (60, -14, -180), (.3, -.75, -1), 20, etat="volet:1", avion=1), _c("q_logement", (150, -8, -176), (.2, -.55, -1), 20, etat="volet:1")])
