# -*- coding: utf-8 -*-
"""finitions.py : finitions propres aux sieges, ajoutees a celles du socle."""
import matieres as MA
BEIGE = (222, 211, 200)


def finitions():
    for g in ("centre", "bourrelet", "flanc", "tete", "joue", "entaille", "bras", "bras_joue"): MA.ajoute("cuir:" + g, BEIGE, .50, vc=.03, grain_=("cuir", 1.5, .06))
    MA.ajoute("cuir:coque", BEIGE, .55, vc=.03, grain_=("cuir", 1.5, .05)); MA.ajoute("cuir:ruban", (34, 74, 142), .80, vc=.05, grain_=("grain", .4, .02)); MA.ajoute("cuir:cache", (60, 58, 56), .8); MA.ajoute("cuir:sangle", (30, 30, 32), .72, grain_=("toile", 1.6, .10)); MA.ajoute("sangle", (32, 32, 34), .72, vc=.05, usure=((58, 58, 60), .10), grain_=("toile", 1.6, .16), libelle="tirette de ceinture, sangle noire")
    MA.ajoute("coque_siege", (196, 185, 172), .52, vc=.03, grain_=("grain", .5, .02), libelle="coque arriere moulee, beige"); MA.ajoute("cuir_jupe", (29, 29, 31), .56, vc=.05, vr=.05, usure=((62, 62, 64), .25), sale=.12, grain_=("grain", .9, .030), libelle="coque noire sous l'assise (photo 10b)"); MA.ajoute("alu_rail", (176, 176, 178), .38, 1, vc=.05, vr=.07, sale=.35, grain_=("brosse", .06, .0012), libelle="rail en aluminium"); MA.ajoute("acier_ceinture", (222, 222, 224), .13, 1, vc=.02, vr=.03, sale=.08, libelle="ferrure de ceinture chromee (photo 10a)")
    for n, c, r, l in (("masque_gris", (196, 196, 192), .45, "coquille du masque, silicone gris clair"), ("tresse_verte", (84, 98, 72), .85, "harnais gonflable tresse, vert olive"), ("collier_brun", (120, 108, 88), .7, "collier du harnais"), ("tuyau_noir", (26, 26, 27), .6, "tuyau d'oxygene annele"), ("gris_fonce", (72, 74, 78), .5, "curseur des lunettes"), ("bleu_gris", (122, 134, 148), .45, "piece du nez"), ("verre_temoin", (150, 154, 156), .16, "fenetre du temoin de debit")): MA.ajoute(n, c, r, libelle=l)
