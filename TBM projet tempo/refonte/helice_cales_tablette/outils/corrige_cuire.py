# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
S = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/"
remplace(S + "cuire.py", [
('''# finition : couleur, rugosite, metal, variation couleur, variation rugosite, usure d'arete (couleur, force), crasse
F = {
    "alu_moyeu": ((.61, .58, .51), .55, 0, .04, .06, ((.70, .675, .61), .25), .22),      # peint en gris clair chaud : moyeu de la meme serie, manuel Hartzell 486 figure 3-3
    "alu_interne": ((.66, .67, .68), .27, 1, .05, .10, ((.80, .80, .81), .4), .30),
    "alu_brut": ((.60, .61, .62), .34, 1, .06, .10, ((.80, .81, .82), .5), .16),
    "alu_poli": ((.83, .84, .85), .17, 1, .03, .08, ((.90, .90, .90), .3), .08),
    "peinture_noire": ((.0125, .0125, .0135), .34, 0, .25, .08, ((.10, .10, .105), .45), .10),
    "cadmium": ((.60, .455, .20), .36, 1, .12, .10, ((.78, .70, .52), .5), .40),
    "acier": ((.34, .335, .33), .38, 1, .12, .10, ((.62, .61, .60), .6), .35),
    "acier_usine": ((.50, .495, .485), .31, 1, .07, .10, ((.74, .73, .72), .5), .35),
    "acier_poli": ((.68, .68, .68), .15, 1, .03, .06, ((.80, .80, .80), .3), .15),
    "contrepoids": ((.42, .41, .39), .50, 1, .12, .10, ((.60, .59, .57), .45), .30),
    "bronze": ((.50, .315, .12), .33, 1, .10, .10, ((.72, .52, .28), .4), .30),
    "caoutchouc": ((.0135, .0135, .0135), .72, 0, .2, .06, ((.03, .03, .03), .3), .0),
    "ressort": ((.075, .075, .085), .42, 1, .2, .10, ((.32, .32, .33), .5), .20),
    "bague_blanche": ((.62, .59, .50), .48, 0, .06, .06, ((.70, .68, .60), .2), .25),
    "isolant": ((.055, .032, .017), .52, 0, .15, .08, ((.10, .07, .05), .3), .10),
    "cuivre": ((.58, .255, .13), .28, 1, .10, .10, ((.80, .45, .30), .4), .25),
    "vis_cone": ((.64, .64, .64), .25, 1, .05, .08, ((.82, .82, .82), .5), .55),
    "cone": ((.0135, .0135, .0145), .31, 0, .18, .05, ((.030, .030, .032), .5), .0),
    "cone_bord": ((.0135, .0135, .0145), .36, 0, .18, .05, ((.35, .35, .36), .6), .0),
    "cone_interieur": ((.50, .51, .50), .48, 1, .08, .08, ((.6, .6, .6), .2), .35),
    "etiquette"''', '''# finition : couleur, rugosite, metal, variation couleur, variation rugosite, usure d'arete (couleur, force), crasse
# avion entretenu : laque du cone unie (ni nuage ni moucheté de brillant), metaux a peine nuances, crasse au quart de ce qu'elle etait et seulement au fond des creux
F = {
    "alu_moyeu": ((.61, .58, .51), .52, 0, .015, .02, ((.70, .675, .61), .15), .055),      # peint en gris clair chaud : moyeu de la meme serie, manuel Hartzell 486 figure 3-3
    "alu_interne": ((.66, .67, .68), .30, 1, .02, .04, ((.80, .80, .81), .2), .075),
    "alu_brut": ((.60, .61, .62), .36, 1, .02, .04, ((.78, .79, .80), .3), .04),
    "alu_poli": ((.74, .75, .76), .30, 1, .015, .03, ((.84, .84, .84), .2), .02),      # jante de la cloison arriere : aluminium satine, seule bande claire derriere le bord du cone (photo 4ycod7)
    "peinture_noire": ((.0125, .0125, .0135), .36, 0, .04, .02, ((.06, .06, .063), .25), .025),
    "cadmium": ((.60, .455, .20), .36, 1, .05, .05, ((.76, .67, .48), .3), .10),
    "acier": ((.34, .335, .33), .38, 1, .05, .05, ((.56, .55, .54), .35), .09),
    "acier_usine": ((.50, .495, .485), .33, 1, .03, .05, ((.70, .69, .68), .3), .09),
    "acier_poli": ((.66, .66, .66), .22, 1, .02, .03, ((.78, .78, .78), .2), .04),
    "contrepoids": ((.42, .41, .39), .48, 1, .05, .05, ((.56, .55, .53), .3), .075),
    "bronze": ((.50, .315, .12), .33, 1, .04, .05, ((.68, .48, .24), .25), .075),
    "caoutchouc": ((.0135, .0135, .0135), .72, 0, .06, .02, ((.022, .022, .022), .2), .0),
    "gaine": ((.0165, .0165, .0175), .78, 0, .05, .02, ((.03, .03, .03), .2), .0),
    "fil_blanc": ((.60, .59, .55), .45, 0, .02, .02, ((.6, .6, .56), 0), .03),
    "fil_rouge": ((.42, .020, .014), .42, 0, .02, .02, ((.4, .02, .014), 0), .03),
    "fil_bleu": ((.018, .070, .30), .42, 0, .02, .02, ((.018, .07, .3), 0), .03),
    "cuivre_etame": ((.62, .61, .58), .30, 1, .03, .04, ((.7, .69, .66), .2), .05),
    "ressort": ((.075, .075, .085), .42, 1, .06, .05, ((.28, .28, .29), .3), .05),
    "bague_blanche": ((.62, .59, .50), .48, 0, .03, .03, ((.66, .63, .54), .1), .06),
    "isolant": ((.055, .032, .017), .52, 0, .05, .03, ((.08, .05, .03), .2), .025),
    "cuivre": ((.58, .255, .13), .28, 1, .05, .05, ((.76, .40, .24), .25), .06),
    "vis_cone": ((.64, .64, .64), .28, 1, .02, .03, ((.78, .78, .78), .3), .14),
    "cone": ((.0135, .0135, .0145), .33, 0, 0, 0, ((.0135, .0135, .0145), 0), .0),
    "cone_bord": ((.0125, .0125, .0132), .40, 0, 0, 0, ((.030, .030, .032), .4), .0),      # bord des decoupes : la meme laque, net et sombre
    "cone_interieur": ((.0110, .0110, .0115), .74, 0, .03, .01, ((.02, .02, .02), 0), .0),      # noir mat : sur toutes les photos, le dedans des decoupes est noir
    "etiquette"'''),
('''POLI = {"cone": ((.86, .865, .875), .070, 1, .015, .035, ((.90, .90, .90), .3), .0),
        "cone_bord": ((.80, .80, .81), .16, 1, .03, .06, ((.90, .90, .90), .3), .1)}''', '''POLI = {"cone": ((.86, .865, .875), .070, 1, .004, .008, ((.90, .90, .90), 0), .0),
        "cone_bord": ((.80, .80, .81), .16, 1, .02, .03, ((.90, .90, .90), .2), .02)}'''),
('''    usure = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", arete, saillant), plage(occ, .55, .85, 0, 1)), plage(math_("ADD", n2, math_("MULTIPLY", n3, .35)), .52, .78, 0, fu))
''', '''    usure = math_("MULTIPLY", math_("MULTIPLY", math_("MULTIPLY", arete, saillant), plage(occ, .55, .85, 0, 1)), plage(math_("ADD", n2, math_("MULTIPLY", n3, .35)), .52, .78, 0, fu)) if fu else 0.0
'''),
('''    c = mix(usure, c, cu)
''', '''    c = mix(usure, c, cu) if fu else c
'''),
('''for o in cone:
    o.hide_render = True

coul = image("meca_couleur"''', '''for o in cone:
    o.hide_render = True                              # le cone ne cache que la lumiere : il revient pour l'occlusion

coul = image("meca_couleur"'''),
('''interne = [o for o in uniques if o["groupe"] == "INTERNE"]; externe = [o for o in uniques if o["groupe"] != "INTERNE"]
for o in pieces:
    if o["groupe"] == "INTERNE":
        o.hide_render = True
ls.distance = 3.2 * IN; cuit(externe + [pale1], ao, "AO", 192 // q)
carters = [o for o in pieces if o["groupe"] in ("MECANISME", "PALES")]
for o in pieces:
    o.hide_render = o["groupe"] != "INTERNE"
ls.distance = 1.1 * IN; cuit(interne, ao, "AO", 128 // q)
''', '''for o in pieces:                                      # occlusion avec le cone en place : le jeu ne calcule pas l'ombre d'un puits aussi ferme, et en photo le dedans des decoupes est noir
    o.hide_render = False
ls.distance = 9.0 * IN; cuit(uniques, ao, "AO", 256 // q); ls.distance = 3.2 * IN; cuit([pale1], ao, "AO", 192 // q)
'''),
])
