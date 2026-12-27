# Peaux, karmans, pare-brise, glaces et hublots : compte rendu

T = `H:/TBM 980/TBM 960/TBM projet tempo`, SF = `T/refonte/avion/src/fuselage`. Détail et heures : `JOURNAL.md`. Originaux : `avant/`. Essai complet : `T/refonte/essais/peaux_vitrages3/` (2048). Images du second tour : `travail2/r1` à `r4`, planche `images/avant_apres.jpg` ; premier tour : `images/avant_apres_tour1.jpg`, compte rendu d'alors `travail2/COMPTE_RENDU_tour1.md`.
Rien n'est essayé dans le jeu : tout est jugé dans Blender (Cycles).
## 0. Second tour : les douze défauts du juge
| N° | Défaut | État |
|---|---|---|
| 1 | Hublots bleus, un seul filet | **Corrigé** : (40, 46, 56, 90) dans `etiquettes_fus.vitres()`, `msfs.py` accordé ; second filet en beige clair (`passepoil_clair`), gradins derrière lui gris foncé puis noir |
| 2 | « Griffe » du karman | **Faux** : reflet de l'aile. Même vue, même matière miroir, sans l'aile : rayures régulières, à gauche et à droite (`r1/griffe_miroir*`, `griffe_sans_aile*`) |
| 3 | Virole sur la peau avant | **Faux dans l'avion** : `VIROLE_AR` n'est dans aucun `TBM960_CAPOT_LOD*.gltf`, `assembler.py` la retire ; le juge avait chargé le moteur seul. Avion assemblé : un seul joint, rayures continues (`r1/capot_jeu`, `capot_zebre`) |
| 4 | Bas des joints transversaux | **Corrigé** : ils passent .30 po sous le bord du karman, les bouts libres se referment, la gorge adoucie ne brille plus |
| 5 | Rivets trop visibles | **Corrigé** : cuvette fondue sans cerne, pente trois fois plus faible ; lisses, secondes rangées, rangs du toit et du cône retirés |
| 6 | Borniers | **Corrigé** : 56 x 32 mm au lieu de 82 x 53, 2,5 mm d'épaisseur, gris clair, coins ronds, fil fin et deux têtes |
| 7 | Joints noirs des glaces | **Corrigé** : noir uni, coins plus ronds, lèvre élargie (.048 pare-brise, .055 pilote) : plus de filet blanc |
| 8 | Marches de reflet | **Laissé** : la peau est continue ; au coin du pare-brise la couture est une vraie arête, qui s'éteint à sa pointe. Les marches restantes sont dans la porte du coffre (autre auteur : `bandes_lisses.poser_normales`) |
| 9 | Vis de karman | **Corrigé** : rondelle sombre et mate, tête d'acier terni, croix fine |
| 10 | Rivets sous la plaque et le numéro | **Corrigé** : rang retiré, et zone vide de 15 cm autour (`PLAQUES`) |
| 11 | Filets de livrée dentelés | **Laissé** : l'image du juge est à 2048 ; à 4096, comme en jeu, l'escalier est deux fois plus fin (`r3/h_cone_plaque`) |
| 12 | Karman au-dessus du plafond | **Laissé** : 49 707 triangles, dont 6 976 (`NERVURE`, `RAIDISSEURS`) que `exporter_fus.py` retire avec les ailes : 42 731 dans le jeu, sous 45 500 |
## 1. Premier tour
Salissures, joints et rivets en bandes, karmans, surface lissée, pare-brise, hublots : détail et preuves dans `travail2/COMPTE_RENDU_tour1.md`. Toit : défaut non confirmé, rien changé.
## 2. Contrôles
- **Second tour, essai complet refait à 2048 puis A, F, B à 4096** : peau et immatriculation conformes ; vitrage : seul `ISSUE_CADRE` (autre auteur) ; karman : seul le plafond (n° 12) ; porte à oxygène sans contact ; bandes à 0,15 mm (médiane) ; films à 0,9 mm ; cinq vues à contre-jour portes fermées : blanc dans les vitres seulement. Contre-jour portes ouvertes : non refait. Les deux lignes suivantes datent du premier tour.
- Forme, neuve contre ancienne : moyenne 0,44 mm au plus, 95 % sous 1,5 mm ; plus grand écart 14 mm, au bord du dessous de karman (correction voulue de deux points de relevé) et au ventre près du puits. Sous les 2 cm demandés.
- Contre-jour, dix vues portes fermées et ouvertes (`t3_j_*`) : aucun jour en dehors des vraies ouvertures.
## 3. Fichiers
**Nouveaux dans SF, à emporter** : `surface_lisse.py`, `peau_lisse.npz`, `ajuster_peau_lisse.py`, `maille_peau.py`, `bandes_lisses.py`.
**Changés** : `pieces_fus_peau.py` (en entier) ; `pieces_fus_vitrage.py` (tout sauf `issue_*`) ; `pieces_fus_karman.py` (sauf `coin_interieur`, `vis_coin`, `cloison_g`, `vis_joint_mur`, `rivets_coin`) ; `patine_fus.py` (`_peinture`) ; au second tour aussi `etiquettes_fus.py` (`vitres`), `msfs.py` (ligne `vitre_cabine`), `commun/tole.py` (joint et rivets, places inchangées) et ses trois images `commun/tole/TBM960_TOLE_*.png`. `pieces_fus_immat.py`, mouvements, noms, os, clics : inchangés.
## 4. Triangles (avant → après)
| Groupe | Avant | Après | Visé |
|---|---|---|---|
| Peau avant (planche A : `PEAU_AV_*`, feuillures, bord de puits, panneau droit, couvre-joint) | 35 208 | 29 280 | 32 000 |
| Peaux de cabine et arrière (`PEAU_MI_*`, `PEAU_AR_*`) | 37 476 | 21 925 | 28 000 |
| Karmans, mes pièces (carénages, vis, purges ; sans la fermeture calculée) | 19 338 | 22 862 | 20 000 : **14 % de trop** (croix et têtes de vis en volume : +1 410) |
| Verres (planche V) | 2 266 | 3 606 | 6 000 |
| Bandes, pastilles et joints de glaces (H, R, U) | 20 956 | 17 446 | 25 000 |
Module entier : peau 76 448 → 58 311 ; karman 46 288 → 49 707 ; vitrage 25 536 → 33 113 (compte de `controle_fus`, issue de secours comprise) ; immatriculation 3 680 inchangé. Détail par pièce : `travail2/compte.json`.
## 5. Planches (à 4096)
| Planche | Îlots | Pixels par pouce | Pixels par mm | Surface occupée (calculée) |
|---|---|---|---|---|
| A `TBM960_FUSELAGE_AV` | 45 | 24,0 | 0,94 | 69 % |
| F `_MI` | 12 | 23,8 | 0,94 | 76 % |
| B `_AR` (et karmans) | 364 | 23,4 | 0,92 | 92 % |
## 6. Étapes de l'assembleur
1. Emporter les cinq fichiers nouveaux et les changés (chapitre 3).
2. `construire_fus.py <essai> modules=…` avec, au moins, peau, vitrage, karman, immat **et équipements** (son auteur recale ses pièces sur la nouvelle peau ; avec l'ancienne version, `EQ_PLAQUE_ECHELLE` est à moitié noyée). Toujours dans un Blender neuf.
3. Cuire et peindre `AFBTPCD` à 4096 : si une lettre manque, `finaliser_fus.py` s'arrête (KeyError).
4. `etiquettes_fus.py` (écrit la nouvelle teinte des hublots), copier `commun/tole/TBM960_TOLE_{ALBD,COMP,NORM}.png` dans `projet/texture`, puis `finaliser_fus.py`. Le relief des rivets change aussi sur l'empennage et le chant de la porte de cabine.
5. Refaire les livrées (chapitre 7).
## 7. Livrées à repeindre
Le découpage des planches **A, F et B** a changé : Raystudio N530VX (`T/livree_rs`) et Noir intégral sont à refaire sur ces trois planches, **sans y peindre joints, rivets ni vis** : les bandes les posent sur n'importe quelle couleur. Second tour : découpage inchangé sur A, F et B. N530VX et Noir intégral ont leur propre image de hublots, claire (226, 233, 231, 20) : je n'y ai pas touché, la nouvelle teinte ne s'y voit pas. Joints des glaces, filets des hublots et vis de karman ne se peignent pas.
## 8. Ce qui reste faux, estimé ou non contrôlé
- Rien n'est essayé dans le jeu. À y regarder d'abord : teinte des hublots.
- Taille des borniers : estimée sur F-HAHF (±20 %). Coin du bas du pare-brise : ±8 mm.
- Numéro « 0000 » du cône : le premier zéro est rogné, déjà avant ce tour (étiquette d'un autre auteur, en partie sous la peau).
- Mastic du montant central : 54 points encore noyés (1,3 mm au plus) aux deux bouts.
- Niveaux de détail 1 et suivants pour bandes et films : **non contrôlés**.
- Rivets : une ombre pâle reste visible à 20 cm.
## 9. Pour les autres auteurs
- `outils/faces_vues.py` : ajouter **H et N** à `ENTIERS`.
- Porte du coffre et porte pilote : posées sur l'ancienne surface ; marches visibles dans les rayures de la porte du coffre. `bandes_lisses.poser_normales` les corrige.
