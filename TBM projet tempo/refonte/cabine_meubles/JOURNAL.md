# Journal de la zone cabine_meubles

Repère H en pouces : x > 0 à gauche de l'avion, y vers le haut, a vers le nez. Plancher à y = −15,6.
Les images citées sont dans `refonte/cabine_meubles/images/`.

## Départ

- Pièces de la 0.7.0 reprises une à une. Copies de l'état de départ dans `avant/` ; état de départ construit dans `refonte/essais/cabine_meubles_avant/`.
- Total de départ : 10 596 triangles, plus 308 d'étiquettes.
- Planche de départ : 39,0 px par pouce à 4096.

## Écarts relevés devant les photos, du plus grave au moins grave

| n° | Écart de la 0.7.0 | Preuve du vrai avion | Réponse |
|---|---|---|---|
| 1 | La « table » est une boîte à la place de la pochette, la vraie table manque | F-HAHF (photo 02), N960MR (06, 07), guide Daher « London » (21) | Pochette refaite à ses cotes ; table à deux battants rangée derrière son panneau de cuir, pastille PUSH |
| 2 | Parois basses plates, sans joints ni creux | mêmes photos | Panneaux de cuir rembourrés, joints en creux, creux moulés sous les accoudoirs, boudin au pied |
| 3 | Rails à trous visibles dans la cabine | aucun rail sur 04, 06, 22, 23 ; contre-examen 2 | Moquette d'un bord à l'autre en lés cousus ; `RAILS_VISIBLES = True` remet les rails |
| 4 | Filet dessiné au jugé, ancrages au plancher et aux parois absents | photos Daher 11 et 18, manuel | Sangle haute tendue entre deux anneaux, 5 verticales, 4 horizontales, 4 + 6 ancrages |
| 5 | Écran de confort sans image, prises sans dessin | photo Daher 15, N960MR 09, manuel 7.10.9 à 7.10.11 | Dalle de verre 138 × 94 mm, page CABIN COMFORT redessinée, prises casque, micro et USB |
| 6 | Meubles bas : deux boîtes | brochure des options, page 36 | Tiroir, porte, boutons-poussoirs, socle |
| 7 | Accoudoirs de paroi : barres droites | 02, 21 | Section galbée, surpiqûre double, bout avant qui rejoint la paroi |
| 8 | Soute nue | 11, 18, figure 7.3.7 du manuel | Parois garnies, cloison et trappe de visite, marche moquettée, cornière de nez |
| 9 | Joint du plancher avec le poste | pièce du poste détaillé | Même hauteur (y −15,6), même moquette, bord surjeté au joint |

## Mesures faites

- **Sol** (`src/sol_photos.py`, `images/sol/`) : le plancher de deux photos de N960MR, prises par deux caméras calées séparément, est redressé vu de dessus. Coutures en long à x = 16,4 ; 12,7 ; 9,0 ; 5,3 ; 1,65 ; −1,95 ; −5,6 ; −9,2 ; −12,9 ; −16,5. Pas : 93 mm. Retenu : ±1,83 ; ±5,49 ; ±9,15 ; ±12,81 ; ±16,47. Couture en travers vers a = −226,7 d'après le guide Daher (moins sûre).
- **Filet** : largeur de sangle et diamètre des anneaux mesurés sur la photo Daher 11, à l'échelle de 26,4 pouces entre anneaux.
- **Écran** : place des dessins relevée sur la photo Daher 15.

## Tours

### Formes en gris (a1 à a4)
Contours qui se croisent, moquette dans la gorge des rails, sorties d'air à cheval sur les rails, envers visibles, jour entre plinthe et moquette, filet en zigzag : corrigés.

### Tour 1, 1024 (`images/t1/`)
Chaîne complète réussie : 35 objets, 26 705 triangles et 1 360 d'étiquettes. Joints, pastille PUSH, pochette, filets chromés, loquet, carte, accoudoirs et creux tombent au même endroit que sur les photos calées 02, 06, 07 et 21, à quelques pixels près. Défauts notés :
1. rails visibles, à remplacer par la moquette cousue ;
2. joint d'encastrement de l'écran visible de côté, arrondi trop grand, page trop chargée ;
3. carte HomeSafe loin de la vraie ;
4. arrondis du volet gauche à facettes ;
5. filet à refaire d'après la photo ;
6. reflet vert entre l'arche et la paroi de soute ;
7. bout arrière du jonc de la pochette ;
8. bout arrière des accoudoirs trop vif ;
9. meubles et soute cachés par les sièges dans mes vues ;
10. patine qui reconnaissait la planche à la gorge des rails.

### Tour 2, 1024 (`images/t2/`)
Corrections 1 à 5 et 10 écrites, contours vérifiés par `croise.py`, formes regardées (`images/f/a5_*.png`).
Chaîne complète réussie (05 h 15 à 05 h 20) : 28 336 triangles avec les étiquettes, planche G à 39,2 px par pouce, 192 îlots, écart de repos 0.

Vu dans les images, une par une :
- lés de moquette, surpiqûres à 30 cm, écran, carte, pastille, filet : conformes aux photos ;
- pochette, prises, accoudoirs : lisibles depuis la porte, au soleil ;
- **bouts des accoudoirs** trop vifs, alors que N960MR (07) montre une aile : bout avant rond, long bout arrière effilé ;
- **logement du porte-gobelet gauche** trop en arrière de 2,3 pouces. La caméra calée de la photo London est biaisée d'autant (en sens inverse sur les deux parois) ; recalée sur la paroi droite, elle donne a −194,9 à −189,5 ;
- **bouts de la pochette** : quart de rond, jonc chromé incrusté dont les bouts plongent dans le carbone ;
- **croissant d'apprêt vert** en haut à gauche de la soute, contre l'arche : retour du bord avant ajouté ;
- **étiquette de la carte** trop haute : coupée au ras de la pochette ;
- texte AUTO de l'écran trop pâle ;
- **cuir trop lisse** à 50 cm : sur la cible, des rides de 5 à 30 mm accrochent la lumière.

### Consignes de 5 h 45 (coordinateur)
Lues dans `CONTRAT.md` chapitre 9 et `CONSIGNES_CABINE.md`. Déjà faites chez moi : moquette cousue sans rail, pochette en volume, écran d'après les photos. Ajoutées : la couleur de la paroi basse (`PAROI_BASSE`) et la matière des tablettes (`TABLETTES_EN`) tiennent chacune sur une ligne en tête du module ; juger aussi à 8, 10 et 13 m, au niveau 1.

Pictogramme « défense de fumer » et plaquette de la table : posés par `cabine_parois`, donc pas repris ici.

### Relief du cuir (`src/relief_meubles.py`, `src/coutures.py`)
Passe entre la cuisson et la peinture, sur le modèle de `relief_sieges.py` : mêmes pas de rides (5,2 ; 6,4 ; 8,5 mm), ondulations lentes, sillon et petits plis le long des surpiqûres et des bords roulés. Les lignes viennent du module lui-même (`coutures.json`).

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `cabine_meubles/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.
