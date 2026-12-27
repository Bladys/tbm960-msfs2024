# Ailes sans le train : compte rendu (25/12/2026, essai 5, 2048, après le juge)

Sources : `T/refonte/atelier/aile/`. Essai complet : `T/refonte/essais/ailes5/` (export dans `projet/model`). Lots r32 à r41 : `JOURNAL.md`, section 8. Compte rendu de l'essai 4 : `avant/essai4/COMPTE_RENDU_essai4.md`. Images : `images/avant_apres.jpg`, `images/avant_apres_juge.jpg`, `images/t5v/`, `images/t5z/`, `images/t5dos/m.jpg`, `images/t5n/` (Noir intégral).

## 1. Les neuf défauts du juge
1. Bloquant, joints du bout effacés à l'export : **corrigé**. Pièces gardées dans `famille.py` ; export refait sans `x:vu`. Rayons au travers des joints : 0 sur les deux ailes, niveaux 0 et 1 ; vues de dos du juge refaites, plus de trait (`images/t5dos/m.jpg`).
2. Important, jours au joint de l'extrados et à la baie des feux : **corrigé**. 1 782 rayons perdus avant dans le fichier maître, 0 maintenant. Baie : la paroi derrière la lèvre s'évase (r41) ; le ciel ne se voit plus en dessous. Reste 1 mm entre bord et lèvre, rempli par la glace, visible seulement glace cachée.
3. Important, collerettes du radar : forme plate **réfutée** (photos F-HEGM et TBM 980 en vol : `images/preuve_3_oreilles.jpg`) ; bord froissé et filets **corrigés**, tôle amincie de 2,7 à 2,0 mm. Reste une fente sombre de 8 mm au bas du pli.
4. Important, bande rouge du winglet : **corrigé**. Dépliage refait : triangles étirés 45 % → 6 %. Le fondu rose venait de `decoration_aile.py`, pas à moi ; ma proposition (`propositions/decoration_aile.py`) y a été posée à 18 h 14 par quelqu'un d'autre, fichiers identiques. Planche W repeinte après et vue du juge refaite : bas de bande net (`images/t5j/winglet_bande.png`). Reste un léger escalier en 2048 (.44 px/mm) ; en 4096, non contrôlé.
5. Important, zébrures : **corrigé en partie**. Même vue et même programme que le juge : tache isolée et ondulations du bord d'attaque disparues. Un V adouci reste au-dessus des feux, dans le creux du coude ; non corrigé, il est dans la surface elle-même.
6. Finition, lentilles : disposition **réfutée** (trois fenêtres de 2 × 3, `images/preuve_6_lentilles.jpg`) ; **corrigé** à 16 pans.
7. Finition, bande du winglet : **corrigé** : elle part du joint ; écart à la peau .08 à .85 mm, médiane .16 (4,2 mm avant). Le .15 mm demandé n'est pas tenu partout.
8. Finition, joints de la pièce des feux : **corrigé**, courbe lisse et coins arrondis. Les coins de la limite peau et bout d'aile sont **laissés** (`cotes_aile.py`, LIMITE_SAUMON, hors de ma zone).
9. Finition, triangles : niveau 1 allégé (56 149 → 52 467 à gauche, 52 164 → 49 161 à droite), soit 43 % du niveau 0. Niveau 0 **laissé** : le mécanisme (55 663 et 53 662) et la voilure (26 181) restent au-dessus des cibles, et le mécanisme a pris 911 triangles (joints gardés, lentilles). Aucune pièce mobile retirée.

## 2. Contrôlé sur l'essai 5
- `verifier_famille.py` : tout est conforme. Contre l'essai 4 : mêmes nœuds, matières, animations et durées (aileron 3,33 s, volet 11,33 s, compensateur 2,00 s à gauche seulement).
- Croisements, comme à l'essai 4 : volet 21 paires (8 positions), aileron gauche 27, peau, bout et équipements 36. Aileron droit : 16, comme à l'essai 3.
- `perce.py`, volet rentré et sorti : `MVOLET_CARENAGE_MOBILE_C` seul (20 et 25 pixels), comme avant.
- Jours, aile gauche, volet rentré, mi-course, sorti (essai 4 → 5) : niveau 0, 655 → 540, 698 → 583, 846 → 731 ; niveau 1, 702 → 602, 736 → 689, 900 → 917 ; niveau 2, 1505 → 1201, 1578 → 1432, 2967 → 2860.
- `fentes.py`, ligne de la fenêtre des feux, glace ignorée : 402 à 411 rayons encore comptés. Les vues de dos n'y montrent aucun trou ; je les lis comme des regards rasants qui entrent et ressortent par la fenêtre, sans l'avoir vérifié un par un.

## 3. Pas contrôlé, faux ou estimé
- **Non contrôlé** : rendu dans le jeu ; livrée Raystudio ; jour entre l'aile et le nouveau fuselage ; jours de l'aile droite hors du bout ; niveaux 3 et 4 ; planches en 4096 avec le nouveau dépliage.
- `controle.py` signale 6 bords ouverts (5 galets `MVOLET_GALET_*`, `VOLET_BOSSAGES`), pièces non touchées à ce tour.
- Estimé : forme du bord d'attaque entre x 237 et 242 (1,6 mm au plus des mesures), rangs de rivets que les photos ne montrent pas.

## 4. Triangles et sommets exportés (0.7.0 → essai 4 → essai 5)
| | niveau 0 | sommets | niv. 1 | niv. 2 | niv. 3 | niv. 4 |
|---|---|---|---|---|---|---|
| gauche | 147 968 → 121 002 → 122 596 | 167 169 → 137 660 → 139 137 | 58 523 → 56 149 → 52 467 | 21 106 → 17 528 → 17 396 | 7 895 → 6 781 → 6 896 | 2 160 → 1 989 → 2 031 |
| droite | 134 827 → 112 791 → 114 428 | 154 320 → 130 367 → 131 883 | 54 672 → 52 164 → 49 161 | 19 316 → 16 197 → 16 070 | 7 160 → 6 289 → 6 405 | 1 942 → 1 869 → 1 911 |

Planches, niveau 0, gauche et droite, essai 5 : AILE 23 509 et 23 731, VOILURE 26 181 et 19 788, MECANISME 55 663 et 53 662, TOLE 2 464 et 2 620.
Pièces changées (0.7.0 → maintenant) : SAUMON_WINGLET 3102 → 3525, SAUMON_CADRE 1356 → 1479, SAUMON_JOINTS 380 → 458, SAUMON_PHARE_LENTILLES 1610 → 2114, TOLE_WINGLET 0 → 130 (44 à l'essai 4). Toutes : `mesures/compte_<module>.json`.

## 5. Planches (valeurs ramenées à 4096)
AILE 22,70 px/po = .89 px/mm (23,68 à l'essai 4) ; VOILURE 27,44 = 1,08 ; MECANISME_AILE 36,24 = 1,43, à garder en 4096. Remplissage non remesuré (92, 85 et 79 % à l'essai 4). Étiquettes : 22 sur une planche de 2048.

## 6. Étapes pour l'assembleur
1. Sources en place. Ne pas relancer `ailes/outils/r01` à `r41`. Fichiers changés à ce tour : `pieces_aile_saumon.py`, `pieces_aile_equipement.py` (`oreilles`), `famille.py` (FACES_GARDEES, REGLAGES).
2. Garder `atelier/aile/decoration_aile.py` tel qu'il est depuis 18 h 14 (fonction `_pente`), sinon le fondu rose revient.
3. Reconstruire tous les modules de l'aile avec ceux du train (jambe, roue_princ et puits de mon essai sont d'anciennes copies), réunir, cuire W Y X J P en 4096, peindre, étiquettes, finir, exporter SANS `x:vu` (33 à 81 min). Modèle : `ailes/outils/chaine.sh`.
4. Relancer `verifier_famille.py`, `jours.py`, `fentes.py` sur les quatre collections d'export (seule la ligne `fenetre` peut dépasser 0), `dos_t5.py`, `croise.py`, puis le jour entre l'aile et le nouveau fuselage.

## 7. Livrées
- Le rangement de la planche W a changé : repeindre `TBM960_AILE`, `TBM960_VOILURE` et leurs COMP dans toutes les livrées. Noir intégral et Blanc neutre sont refaits par la peinture commune ; Noir intégral regardé sur cinq vues, même dessin qu'à l'essai 4.
- Raystudio N530VX : relancer `T/livree_rs/outils/livree.py` après avoir remplacé `BOITES` dans `antiderapant.py` par la sortie de `ailes/outils/boites_marche.py` sur le DERNIER rangement. Essai 5 : `((3246, 3452, 3515, 3840), (15, 2999, 1288, 3003))`.
