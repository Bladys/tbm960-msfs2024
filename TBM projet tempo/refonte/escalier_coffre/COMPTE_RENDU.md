# Compte rendu : escalier de cabine, marchepied du pilote, coffre avant, prise de parc, issue de secours

État au 25/12, 18 h, après la reprise demandée par le juge (tour 7). Planche à montrer : `images/avant_apres.jpg`. Vues du juge refaites : `images/t7/` (`c_*`, `d_*` pour l'escalier final). Détail des tours : `JOURNAL.md`. Rien n'a été essayé dans le jeu.

## 1. Défauts du juge
| Défaut | État | Preuve |
|---|---|---|
| **Bloquant** : dedans de la porte du coffre | corrigé : deux creux emboutis, nervure, galon, vis, fentes de loquet encadrées, même feutre que le coffre | `c_k1`, `c_k15`, `apres_coffre_porte` |
| Dessous des marches, escalier replié | corrigé : bord roulé, gorge, double couture, tirette chromée à palette. Couture gardée sombre : aucun fil clair sur `fuselage/recherche/portes/cab960_porte.jpg` | `d_e7`, `d_e8` |
| Feutre du coffre pris pour du béton | corrigé dans l'essai, **dépend d'un fichier commun** (§ 5) ; galons aux angles et aux arêtes | `c_k4`, `c_k5` |
| Housses | corrigé : jonc, fermeture, sangle et boucle, pièce marquée ; la seconde est un sac à coulisse | `c_k4` |
| Appareillage électrique | corrigé : tringle, trois fiches câblées, passe-cloison, colliers, fils du bandeau. Reste très sombre en place | `c_k18`, `c_k8`, `b_elec` |
| Ferrure du compas sur la porte | corrigé : patte épaisse, platine à quatre vis, écrou, rotule | `c_k18` |
| Levier de la trappe de parc | corrigé : il se rabat dès que la trappe bascule. Avant : 25 à 28 triangles croisés de 0,1 à 1 ; maintenant 20, à 0,15 et 0,20 seulement | `c_p5_*` |
| Marchepied | corrigé : barre du bas polie, jambes évidées des deux côtés, tête de pivot lisible | `c_m1`, `c_m12` |
| Galet, butées | corrigé : galet ivoire à axe six pans, butées noires | `d_g8` |
| Dessous de l'escalier déplié | corrigé pour les deux marches ; contremarche laissée sans nervure ajoutée | `d_g7`, `d_e4` |
| Lèvre du cadre, sangles du plancher | corrigé : joint sombre, vis, surpiqûres claires | `c_k1`, `c_k5` |
| Issue déposée | corrigé : tranche d'environ 5 mm, joint moins facetté, boudin de cuir fermé aux deux bouts | `c_i11` à `c_i13` |

## 2. Triangles et sommets (étiquettes comprises)
| Module | Départ du chantier | Avant ce tour | Maintenant | Plafond | Sommets | Par triangle |
|---|---|---|---|---|---|---|
| escalier, rampe, marchepied | 44 960 | 40 454 | **43 390** | 44 000 | 35 563 | 0,82 |
| coffre, prise et câble de parc | 54 149 | 44 969 | **44 961** | 45 000 | 40 014 | 0,89 |
| issue, sans ses étiquettes | 6 232 | 6 179 | **6 091** | 6 179 | 5 466 | 0,90 |
| trois étiquettes de l'issue | non mesuré | 330 | 330 | | 216 | |

Pièce par pièce : `TABLEAU_PIECES.md`. Aucune pièce disparue.

## 3. Contrôles faits sur l'état final
- Essai complet : escalier et coffre en 2048, issue en 1024. Écart de repos, tout fermé : moins de 0,001 mm. 60 groupes de mouvement à leur place fermés.
- Croisements : escalier aucun contact franc ; prise de parc, seulement la fiche du câble contre la trappe, comme au départ ; issue, un seul, la garniture contre CABINE_GARNI_HAUT_D (1,5 mm, états 0 à 0,2). Coffre, états de la porte : aucun contact franc, contrôle fait juste avant l'allégement final ; le contrôle simple refait après ne montre aucun couple de plus que la fin du tour 6 (un de plus que le départ : charnons de la baie de parc contre la peau de la trappe).
- Envers des faces (208 vues) : un vrai défaut de ce tour trouvé et corrigé (dessus du coussin de la marche du bas). Reste le plancher du coffre vu par une ouverture sous le nez : 11 130 pixels, images identiques aux tours précédents, où il disparaissait avec le moteur et le train entiers.
- `controle_fus.py` : 19 lignes « bord ouvert » (17 escalier, 1 coffre, 1 issue), coques sans dos voulues.
- **Non refait ce tour** : rayons au travers du coffre (`jours.py`), envers de l'issue, vues de loin, niveaux 1 et 2. **Non contrôlé** : noms de clic après export.

## 4. Estimé [E] ou encore faux
- [E] : creux, galon et vis de la porte du coffre ; tirette ; sac à coulisse, sangle et fermeture de la housse ; tracé des câbles, passe-cloison ; galons de la bosse ; dos du boudin de l'issue. S'y ajoutent les points des tours précédents : profondeur du coffre, coffrets, fond de la baie de parc, suite des câbles, poches basses du marchepied.
- Le bec du levier de parc traverse encore le bord de sa fente pendant un court instant du mouvement.
- Déjà là au départ : montants du marchepied contre PP_ACCOUDOIR à 0,20 ; palier et limon avant contre PC_POUTRE porte fermée ; caisson de la porte du coffre contre SOUTE_CADRE et PEAU_AV_G à 0,9 et 1 ; sièges contre ISSUE_REBORD à 1.
- Jupe de la prise beige au lieu d'olive : aucune finition commune ne convient.

## 5. Demandes pour les fichiers communs (je n'y ai pas touché)
1. **`patine_fus._feutre`** : reprendre la fonction de `outils/peint_prive.py` (lignes 9 à 14). Sans elle, le feutre du coffre redevient taché ; toutes mes images `apres_coffre_*` ont été faites avec.
2. **`atlas.pose_decor`** : pas de grille réglable. Les deux zones perforées de la tablette, plates, coûtent 2 688 triangles ; quelques-uns suffiraient.
3. `atlas.pose_decor` : départ des rayons réglable ; `cuire_fus.py` : écarter GPU_CABLE_PARC de la cuisson de la prise ; `finitions.py` : une finition olive ; `controle_fus.py` : budgets à 44 000 et 45 000.

## 6. À refaire par l'intégrateur, dans l'ordre
1. Prendre les fichiers du § 7 tels quels ; décider de la demande 1 avant de peindre.
2. Construire, cuire les planches T et D, peindre, étiquettes, finir : formes et rangement ont changé, aucune cuisson ancienne ne vaut.
3. Refaire l'animation de GPU_LOQUET (valeurs changées ; ni nom ni durée changés).
4. Recontrôler l'issue contre la garniture neuve de la cabine : mon essai est monté sur l'ancienne.
5. Après export : `compare_modeles.py`, puis ESCALIER_MESH, PORTE_SOUTE_MESH, ISSUE_MESH, ISSUE_BAIE_MESH, GPU_TRAPPE_MESH, PRISE_DE_PARC_MESH, GPU_CABLE.

## 7. Fichiers changés ce tour (`refonte/avion/src/fuselage/`)
`pieces_fus_escalier.py`, `pieces_fus_coffre.py`, `dessins_fus_coffre.py`, `mouv_fus_coffre.py`, `pieces_fus_vitrage.py` (fonctions `issue_*` seulement, installées par fusion). État d'avant : `avant/tour7_*`.
