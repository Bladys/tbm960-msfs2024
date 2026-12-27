# Peaux, karmans, pare-brise, glaces et hublots : compte rendu

T = `H:/TBM 980/TBM 960/TBM projet tempo`, SF = `T/refonte/avion/src/fuselage`. Détail et heures : `JOURNAL.md`. Originaux : `avant/`. Essai complet : `T/refonte/essais/peaux_vitrages3/` (2048). Images : `images/` (`avant_*`, `t3_*`, `t4_*`, `t5_*`), planche `images/avant_apres.jpg`.
Rien n'est essayé dans le jeu : tout est jugé dans Blender (Cycles).

## 1. Ce qui est fait
| Constat | Correction | Preuve |
|---|---|---|
| 5 salissures | `patine_fus._peinture` : ni nuage ni veine ; traces douces derrière la purge, le puits avant et les échappements seulement | `ventre`, `av_gauche` |
| 1 joints, rivets | gravure retirée de la peinture (`LIGNES = []`) ; bandes `PEAU_JOINTS_AV/_MI/_AR` (H), mêmes places et mêmes pas | `controle_bandes.py` : hauteur médiane 0,15 mm |
| 3 karmans | pli et cran disparus. Vraie cause : une marche de 2,8 mm dans la surface de référence à θ 125°, pas l'éventail `_NEZ`. Nappes en rangs réguliers | rayures `zb_karman` |
| 8, 9 peaux | surface de référence lissée (`surface_lisse.py`), rangs réguliers, normales de la surface | rayures `zb_*`, continues du capot au cône |
| 10, 7 pare-brise | vis en relief seul, cordon de 3 mm, joint noir net jusqu'au verre ; dégivrage, encadrement et montant gardés | N330KT et N961PG côte à côte (`travail/c5.jpg`) |
| 11 hublots | deux filets de métal clair, gradins gris, ligne sombre au bord, verre en maille plus fine | `pres_hublot` |
| 18 toit | **non confirmé** (−3,3 à +0,5 mm sur N330KT) : rien changé | `travail/toit_photo.py` |

Pas des vis du pare-brise : 50 mm le long de la couture, 40 mm le long du verre (mesuré sur N330KT) et non 38 mm. Pas de rampe NACA : le karman du 960 n'en a pas (la seule est sur le capot inférieur).

## 2. Contrôles
- Forme, neuve contre ancienne : moyenne 0,44 mm au plus, 95 % sous 1,5 mm ; plus grand écart 14 mm, au bord du dessous de karman (correction voulue de deux points de relevé) et au ventre près du puits. Sous les 2 cm demandés.
- Contre-jour, dix vues portes fermées et ouvertes (`t3_j_*`) : aucun jour en dehors des vraies ouvertures.
- `collisions_fus` porte à oxygène : aucun contact.
- `controle_fus` : peau et immatriculation conformes. Vitrage : cinq « bords ouverts » (quatre verres à bord noyé dans le joint, et `ISSUE_CADRE`, autre auteur). Karman : quatre « bords ouverts » (dos retiré, cachés contre la peau) et budget de module dépassé.
- Trois tours devant les photos : tracés sur N330KT ; `c1` à `c4` ; `c5` sur l'essai final.

## 3. Fichiers
**Nouveaux dans SF, à emporter** : `surface_lisse.py`, `peau_lisse.npz`, `ajuster_peau_lisse.py`, `maille_peau.py`, `bandes_lisses.py`.
**Changés** : `pieces_fus_peau.py` (en entier) ; `pieces_fus_vitrage.py` (tout sauf `issue_*`) ; `pieces_fus_karman.py` (sauf `coin_interieur`, `vis_coin`, `cloison_g`, `vis_joint_mur`, `rivets_coin`) ; `patine_fus.py` (`_peinture`). `pieces_fus_immat.py`, mouvements, noms, os, clics : inchangés.

## 4. Triangles (avant → après, essai final de 12 h 09)
| Groupe | Avant | Après | Visé |
|---|---|---|---|
| Peau avant (planche A : `PEAU_AV_*`, feuillures, bord de puits, panneau droit, couvre-joint) | 35 208 | 29 280 | 32 000 |
| Peaux de cabine et arrière (`PEAU_MI_*`, `PEAU_AR_*`) | 37 476 | 21 925 | 28 000 |
| Karmans, mes pièces (carénages, vis, purges ; sans la fermeture calculée) | 19 338 | 21 452 | 20 000 : **7 % de trop** |
| Verres (planche V) | 2 266 | 3 606 | 6 000 |
| Bandes, pastilles et joints de glaces (H, R, U) | 20 956 | 17 424 | 25 000 |
Module entier : peau 76 448 → 60 581 ; karman 46 288 → 49 263 ; vitrage 25 536 → 24 732 ; immatriculation 3 680 inchangé. Détail par pièce : `travail/compte.json`.

## 5. Planches (à 4096)
| Planche | Îlots | Pixels par pouce | Pixels par mm | Surface occupée (calculée) |
|---|---|---|---|---|
| A `TBM960_FUSELAGE_AV` | 45 | 24,0 | 0,94 | 69 % |
| F `_MI` | 12 | 23,8 | 0,94 | 76 % |
| B `_AR` (et karmans) | 364 | 23,4 | 0,92 | 92 % |

## 6. Étapes de l'assembleur
1. Emporter les cinq fichiers nouveaux et les quatre changés (chapitre 3).
2. `construire_fus.py <essai> modules=…` avec, au moins, peau, vitrage, karman, immat **et équipements** (son auteur recale ses pièces sur la nouvelle peau ; avec l'ancienne version, `EQ_PLAQUE_ECHELLE` est à moitié noyée). Toujours dans un Blender neuf.
3. Cuire et peindre `AFBTPCD` à 4096 : si une lettre manque, `finaliser_fus.py` s'arrête (KeyError).
4. `etiquettes_fus.py`, puis `finaliser_fus.py`.
5. Refaire les livrées (chapitre 7).

## 7. Livrées à repeindre
Le découpage des planches **A, F et B** a changé : Raystudio N530VX (`T/livree_rs`) et Noir intégral sont à refaire sur ces trois planches, **sans y peindre joints, rivets ni vis** : les bandes les posent sur n'importe quelle couleur. Joints des glaces, filets des hublots et vis de karman ne se peignent pas.

## 8. Ce qui reste faux, estimé ou à décider
- **Teinte des hublots : non appliquée** (fichiers d'autres auteurs), les images « après » la montrent en essai. Proposition : (40, 46, 56, 90) dans `etiquettes_fus.py` `vitres()` à la place de (39, 66, 118, 115), et `vitre_cabine` accordé dans `msfs.py`. Pare-brise : (.92, .94, .93), alpha .05, jamais essayé. La ligne Noir intégral (226, 233, 231, 20) reste. Une image de 1024 avec voile de poussière n'apporte rien de visible : la petite image unie suffit.
- Joint transversal a −170,5 : vient du manuel ; invisible sur la photo de N330KT, léger chez nous.
- Mastic du montant central : 54 points encore noyés (1,3 mm au plus) aux deux bouts, où il franchit la marche du couvre-joint.
- Film d'immatriculation : à 0,9 mm de la peau ; un point noyé par une petite pièce à gauche (x 23,0 y 1,7 a −251,7) et un à droite (x −17,4 y −1,2 a −288,6), causes non trouvées.
- Niveaux de détail : l'exporteur ignore `niv` et `part1` à `part3` ; la tenue des bandes et des films aux niveaux 1 et suivants **n'est pas vérifiée**.
- Bosse sous le karman dans les rayures : vraie forme relevée. Coin du bas du pare-brise : estimé à ±8 mm dès l'origine.

## 9. Pour les autres auteurs
- `outils/faces_vues.py` : ajouter **H et N** à `ENTIERS`.
- Porte du coffre et porte pilote : posées sur l'ancienne surface ; marches visibles dans les rayures de la porte du coffre. `bandes_lisses.poser_normales` les corrige.
- `KARMAN_COIN_RIVETS` : rivets noyés jusqu'à 3,7 mm vers x 23,3 y −19,6 a −217,7. Comparaison faite avec le fuselage d'avant, à revoir à l'assemblage.
- Nuages sur les bords d'attaque de l'aile : zone des ailes.
- De 11 h 51 à 11 h 57, `pieces_fus_peau.py` ne se construisait pas (`scipy`) : relancer tout essai tombé à ce moment.
