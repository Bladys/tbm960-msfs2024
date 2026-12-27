# Porte du pilote : compte rendu du correcteur (25/12/2026, 18 h 25)

Images : `images/avant_apres.jpg` ; `images/apres_*.png` et `images/coin17_*.png` (tour 17, planches en 2048). Compte rendu d'avant : `avant_correction/COMPTE_RENDU_avant.md`.

| module, étiquettes comprises | triangles | sommets | sommets par triangle |
|---|---|---|---|
| avant | 51 821 | 45 441 | 0,88 |
| après | 51 991 | 45 497 | 0,88 |

Il reste 9 triangles sous le plafond de 52 000 : tout ajout devra être compensé.

## Les six points du refus (œil photo et œil du siège, coque de 16 h 17)
1. Fente : corrigé. Trait sombre régulier, 2,3 à 2,8 mm calculés du haut jusqu'à y 17 environ, puis jusqu'à 4 mm tout en bas. Aucun doré dans les images ; en rayons, 0 à 98 points de gâche sur 6 752 selon l'œil passent encore au fond du trait.
2. Prise de main : corrigé. Plaque supprimée ; bosse de 5,6 mm fondue sur 44 mm à chaque bout, face pilote lisse, creux peu profond (2 mm) côté glace.
3. Repères : corrigé. Ouverture de 9 mm, bague fine, même taille pour ceux du montant.
4. Garniture haute : corrigé à l'œil ; les bandes du zèbre restent un peu dentelées (facettes).
5. Plaque des limites : corrigé, gris foncé mat, texte clair.
6. Joint de la glace : corrigé, continu, montant oblique compris.

## Défauts du juge
- Bloquants. 1 arcs : corrigé, 0 % caché de quatre yeux, 4 % du plus haut. 2 boîte arrière : corrigé. 3 plaque de pied : corrigé, alcôve fermée, plaque de 12 x 8 cm (18 x 10 ne tient pas). 4 gâches et échancrures : corrigé, voir point 1.
- Importants. 5 seuil : finition changée, **non regardé en gros plan**. 6 bas foncé : corrigé. 7 prise : corrigé. 8 accoudoir : en partie (rainure d'ombre, surpiqûre lisible) ; **laissés** : embout du coussin et poche plus profonde, faute de triangles. 9 repères : corrigé, vert verrouillé, rouge rayé dès que le levier tourne. 10 plaque : corrigé.
- Finitions. 11 levier et flèche rouge : corrigé. 12 rivets du montant avant : corrigé.
- Aucun défaut réfuté.

## Contrôles
- `controle_fus` conforme. `mouvement_fus` : 60 groupes, identité porte fermée. `articulation_fus` : écart nul, PP_REPERES reconnu. `faces_vues` : **non lancé**.
- Poste détaillé, 0, 1, 2, 60 et 119 degrés : aucun croisement. **Restent** : à 5 degrés, garniture haute et cadre (21,3 ; 26,9 ; -145,2) ; à 10 degrés, garniture haute et pièce POR_013 (23,3 ; 4,9 ; -117). Profondeur non mesurée, non vus à l'image. La position 0,5 n'a pas été calculée avec le poste.
- `collisions_fus` : 15 couples. 8 avec VITRE_PB (le poste détaillé remplace ces pièces ; non tranché). 5 petits : ferrures 0,18, tige basse 0,05, joint 0,05, levier 0,04, cordon 0,04. 2 voulus : les disques verts reculent dans la garniture (0,10 et 0,05).

## Estimé, ou écarté des mesures
- PULL & TURN est 13 mm à côté de sa place mesurée, HOLD descendu de 3 mm et réduit, levier raccourci de 4 mm : pour rester lisibles.
- Estimés : forme de la bosse, course des repères (3 mm), langue des gâches raccourcie.
- Non contrôlé : le jeu, les textures en 4096, la finition claire en image.

## Fichiers changés (`refonte/avion/src/fuselage/`, départ dans `avant_correction/`)
`pieces_fus_porte_pilote.py`, `dessins_fus_porte_pilote.py`, `mouv_fus_porte_pilote.py`. Aucun fichier commun.
**Le module se modifie maintenant directement : ne plus lancer `travail/passe1.py` ni `neuf1.py`, ils l'écraseraient.**

## À l'assemblage, dans l'ordre
1. Dessiner, construire, cuire, peindre et finir porte_pilote avec vitrage (P D A C B T).
2. `controle_fus`, `collisions_fus etats=pilote`, `mouvement_fus`, `articulation_fus` sur l'avion complet.
3. `faces_vues.py`, puis export : un groupe animé de plus, **PP_REPERES**.
- Bas foncé réversible : `TBM_PAROI_BASSE=claire`.

## Consignes trouvées dans des fichiers, non suivies
JOURNAL 15 h 45 (creux côté vitre, repère vert rayé de blanc), `travail/refus_1646.md` et `refus_1735.md` (ce dernier non lu) : postérieures à ma mission, à trancher par le coordinateur. Le vert reste donc uni.
