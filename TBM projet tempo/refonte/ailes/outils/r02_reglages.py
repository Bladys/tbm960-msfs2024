# -*- coding: utf-8 -*-
"""Tour 1, suite des reglages d'une ligne : petites pieces claires sur une planche que la livree repeint, joints fins sombres au bout d'aile, anneau du radar noir, salete du mecanisme trois a quatre fois plus faible, marche sans nuage."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remplace import remplace
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv
remplace(A + "/pieces_aile_peau.py", [
('ref="[C] N101NX", eclate=(0, 9, 0), atlas="X", densite=.8, niv=1, ouvert=1)]', 'ref="[C] N101NX", eclate=(0, 9, 0), atlas="W", niv=1, ouvert=1)]'),
], essai)
remplace(A + "/pieces_aile_saumon.py", [
('"""fonds des joints : noir entre l\'aile et le bout d\'aile et le long du boudin ; mastic pale autour de la glace et derriere la piece peinte [M] N2PD, N960DH : filet a peine plus sombre que la peinture.', '"""fonds des joints : filet noir tres fin partout, aussi autour de la glace et derriere la piece peinte [M] N960AH, F-HAHF (feu droit), N961PG : trait sombre et net sur toutes les peintures ; un mastic pale faisait un trait blanc sur l\'avion noir.'),
('ruban(COUV, -.030, .10, (1.0, 1.6), True, "joint_blanc")]', 'ruban(COUV, -.030, .10, (1.0, 1.6), True)]'),
('p.append(ruban(np.stack([q, v_a(q, a(q), f)], 1), -.030, .10, fin="joint_blanc"))', 'p.append(ruban(np.stack([q, v_a(q, a(q), f)], 1), -.030, .10))'),
('f = ["alu_brut"] * 3 + ["gaine_noire"] * 2 + ["meche_noire"] * 1', 'f = ["gaine_noire"] * 5 + ["meche_noire"] * 1'),
('.042, "peinture_blanche"), nom="SAUMON_MECHE_SOCLE_BAS", os_="AILE", libelle="Platine blanche de la mèche basse, à cheval sur le bord de fuite", ref="[M] [E] épaisseur", eclate=(8, 0, -14), atlas="X"', '.042, PEINT), nom="SAUMON_MECHE_SOCLE_BAS", os_="AILE", libelle="Platine peinte de la mèche basse, à cheval sur le bord de fuite", ref="[M] N960AH : peinte comme le winglet ; [E] épaisseur", eclate=(8, 0, -14), atlas="W"'),
('libelle="Vis des socles de mèches", ref="[M] [E] place", eclate=(8, 1, -14), atlas="X"', 'libelle="Vis des socles de mèches", ref="[M] [E] place", eclate=(8, 1, -14), atlas="W"'),
], essai)
remplace(A + "/pieces_aile_volet.py", [
('-.012, .035, .012, "alu_brut").T(M @ tra(-.02, 0, 0)) + FO.bloc(FO.rect(.34, .17, .05), .02, .15, .03, "alu_brut")', '-.012, .035, .012, PEINT).T(M @ tra(-.02, 0, 0)) + FO.bloc(FO.rect(.34, .17, .05), .02, .15, .03, PEINT)'),
], essai)
remplace(A + "/pieces_aile_gauchissement.py", [
('D = [sur(x0 + k * pas, th(x0) + d, "h", .014 if x0 + k * pas > 238 else .002) for x0 in (203.9, 215.4, 237.4) for k in (-1, 0, 1)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "alu_brut", 16), 40)', 'D = [sur(x0 + k * pas, th(x0) + d, "h", .014 if x0 + k * pas > 238 else .002) for x0 in (203.9, 215.4, 237.4) for k in (-1, 0, 1)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "vis_peinte", 16), 40)'),
('for x0 in (205.1, 216.5, 238.9)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "alu_brut", 16), 40)', 'for x0 in (205.1, 216.5, 238.9)]; R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "vis_peinte", 16), 40)'),
('R.append(dict(p=lisse(disques(P, D, .085, .028, "alu_brut", 8), 40), nom="AILERON_BANDE_RIVETS"', 'R.append(dict(p=lisse(disques(P, D, .085, .028, "vis_peinte", 8), 40), nom="AILERON_BANDE_RIVETS"'),
('p = bloc(rect(.62, .30, .13), -.012, .035, .012, "alu_brut").T(M @ tra(-.02, 0, 0)); o1 = o + n * .10 - t * .12; p = p + bloc(rect(.34, .17, .05), .02, .15, .03, "alu_brut")', 'p = bloc(rect(.62, .30, .13), -.012, .035, .012, PEINT).T(M @ tra(-.02, 0, 0)); o1 = o + n * .10 - t * .12; p = p + bloc(rect(.34, .17, .05), .02, .15, .03, PEINT)'),
], essai)
remplace(A + "/pieces_aile_equipement.py", [
('fins = ["antenne_noire", "joint_blanc", "joint_blanc", "alu_brosse", "alu_brosse"] + ["noir_brillant"] * (len(prof) - 6)      # noir brillant : reflets', 'fins = ["antenne_noire", "joint_noir", "joint_noir"] + ["noir_brillant"] * (len(prof) - 4)      # aucun anneau clair : le noir du radome touche la nacelle peinte, net comme au rasoir [M] N960DH, F-HAHF, EBACE ; noir brillant : reflets'),
('fi = ["garniture_grise" if min(ac[j], ac[j + 1]) > A_FENTE - 1.0 else "joint_noir" for r in range(3) for j in range(m - 1)]', 'fi = ["joint_noir" for r in range(3) for j in range(m - 1)]      # filet noir et fin sur toute la longueur [M] N960DH'),
('nom="EQ_MISE_A_L_AIR_VIS", libelle="Quatre vis de la mise à l\'air libre", ref="[M] N850BN, F-HAHF EBACE 651", eclate=(3, -8, 0), atlas="X"', 'nom="EQ_MISE_A_L_AIR_VIS", libelle="Quatre vis de la mise à l\'air libre", ref="[M] N850BN, F-HAHF EBACE 651", eclate=(3, -8, 0), atlas="Y"'),
('ref="[M] F-HAHF EBACE 651, N961PG, N850BN ; [E] épaisseur", eclate=(0, -7, 0), atlas="X", densite=1.2)', 'ref="[M] F-HAHF EBACE 651, N961PG, N850BN ; [E] épaisseur", eclate=(0, -7, 0), atlas="Y", densite=1.2)'),
('nom="EQ_AMARRAGE_VIS", libelle="Quatre vis de la ferrure d\'amarrage", ref="[E]", eclate=(0, -10, 0), atlas="X"', 'nom="EQ_AMARRAGE_VIS", libelle="Quatre vis de la ferrure d\'amarrage", ref="[E]", eclate=(0, -10, 0), atlas="Y"'),
], essai)
remplace(A + "/patine_aile.py", [
('creux(F, F.est(f), .42 * k, (.080, .050, .026), .68, g, .35)', 'creux(F, F.est(f), .13 * k, (.080, .050, .026), .56, g, .35)'),
('voile(F, m, .045, 1.4, g + 1); creux(F, m, .30 * k, (.085, .070, .050), .62, g + 2, .5)', 'voile(F, m, .011, 1.4, g + 1); creux(F, m, .08 * k, (.085, .070, .050), .54, g + 2, .5)'),
('voile(F, n, .03, 1.4, g + 3); poussiere(F, n, .16, POUSSIERE, g + 4, 1.4)', 'voile(F, n, .010, 1.4, g + 3); poussiere(F, n, .04, POUSSIERE, g + 4, 1.4)'),
('s = F.est("antiderapant"); voile(F, s, .05, 2.0, 416); k = s * np.clip(.25 + .40 * br(F, s, (2.6, 1.0, 3.4), 4, 417), 0, 1); F.teinte(k * .30, (.150, .130, .105), .86); _metaux(F, 421)', 's = F.est("antiderapant"); k = s * np.clip(.10 + .22 * br(F, s, (1.6, 1.0, 5.0), 3, 417), 0, 1); F.teinte(k * .05, (.150, .130, .105), .86); _metaux(F, 421)      # marche : gris anthracite uni [M] F-HAHF 960 en vol ; le pas de quelqu\'un, a peine'),
('voile(F, l, .030, 2.6, 521); creux(F, l, .38, (.085, .066, .044), .56, 522, 1.0); poussiere(F, l, .14, POUSSIERE, 523, 2.2)', 'creux(F, l, .11, (.085, .066, .044), .48, 522, 1.0); poussiere(F, l, .03, POUSSIERE, 523, 2.2)      # logement propre : une ombre dans les angles, sans nuage'),
('voile(F, c, .040, 1.2, 524); creux(F, c, .45, (.090, .060, .030), .60, 525, .6)', 'creux(F, c, .13, (.090, .060, .030), .48, 525, .6)'),
('F.teinte(k * .55, GRAISSE, .30)', 'F.teinte(k * .15, GRAISSE, .30)'),
('0, .8) * .5, (.070, .042, .020), .26)', '0, .8) * .13, (.070, .042, .020), .26)'),
('foyer(F, l | c, G.pivot(q), 3.4, .26, GRAISSE, .34, 2.0, 531); foyer(F, l | c, G.ecrou(q, 0.0), 2.6, .30, GRAISSE, .34, 1.6, 532)', 'foyer(F, l | c, G.pivot(q), 1.6, .11, GRAISSE, .34, 1.0, 531); foyer(F, l | c, G.ecrou(q, 0.0), 1.4, .12, GRAISSE, .34, .9, 532)'),
('creux(F, v, .85, (.120, .064, .022), .86, 533, .25)', 'creux(F, v, .45, (.120, .064, .022), .50, 533, .25)'),
('voile(F, b, .05, .8, 535); poussiere(F, b, .22, POUSSIERE, 536, .9); creux(F, b, .40, (.080, .046, .020), .62, 537, .4); poussiere(F, F.est("bielle_alu"), .14); _metaux(F, 541)', 'voile(F, b, .012, .8, 535); poussiere(F, b, .05, POUSSIERE, 536, .9); creux(F, b, .14, (.080, .046, .020), .52, 537, .4); poussiere(F, F.est("bielle_alu"), .04); _metaux(F, 541)'),
], essai)
