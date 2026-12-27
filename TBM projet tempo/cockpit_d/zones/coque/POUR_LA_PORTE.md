# Pour la porte pilote : le raccord avec le montant de la coque (`coque`, 25/12, 13 h 56)

**Ce fichier remplace ma note de 13 h 34** (« garde ta garniture où elle est ») : la porte avance maintenant son chant jusqu'à l'arête du montant.
Principe (photo `930_montant_bande_en_retrait.webp`, sans en copier la forme) : joint noir du cadre, bande claire en retrait avec l'échancrure de la gâche, arête moulée nette, surface du montant.

## Qui fait quoi
- **Coque** (`COQ_PAROI_G`) : l'arête, la surface du montant après elle, et une paroi claire de 16.5 mm qui descend de l'arête vers la peau. Le joint noir à lèvre est retiré.
- **Porte** (`PP_HABILLAGE_CLAIR`, fonction `habillage()`) : la bande en retrait, de la joue du cadre jusqu'à ma paroi. Je n'y touche pas. La limite entre les deux est l'arête du tableau ; ce qui est au-delà est caché sous ma garniture.
- **Porte** (`PP_GARNITURE_HAUT`) : la lèvre qui se pose devant la bande et cache les gâches.

## L'arête, du bas du montant au coin haut
Repère H, pouces, un point tous les 0,5 po de hauteur. n = normale du montant, vers la cabine. p = direction vers la porte, dans la surface. Profondeurs mesurées sous la peau.
Courbe fine (tous les ~2 mm) : `sortie/bord_porte.json`.

| x | y | a | nx | ny | nz | px | py | pz | prof. arête | bande aujourd'hui | bande voulue |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 22.73 | 16.00 | -115.58 | -0.714 | -0.692 | -0.108 | 0.617 | -0.548 | -0.564 | 1.93 | 1.69 | 1.73 |
| 22.34 | 16.50 | -116.52 | -0.637 | -0.759 | -0.134 | 0.689 | -0.482 | -0.542 | 2.13 | 1.86 | 1.93 |
| 21.86 | 17.00 | -117.53 | -0.518 | -0.844 | -0.137 | 0.750 | -0.371 | -0.548 | 2.41 | 2.12 | 2.21 |
| 21.39 | 17.50 | -118.56 | -0.449 | -0.860 | -0.241 | 0.820 | -0.290 | -0.494 | 2.69 | 2.36 | 2.50 |
| 21.11 | 18.00 | -119.44 | -0.448 | -0.810 | -0.378 | 0.869 | -0.294 | -0.399 | 2.81 | 2.46 | 2.61 |
| 20.93 | 18.50 | -120.24 | -0.440 | -0.797 | -0.415 | 0.881 | -0.292 | -0.372 | 2.82 | 2.47 | 2.62 |
| 20.76 | 19.00 | -121.03 | -0.427 | -0.800 | -0.422 | 0.887 | -0.281 | -0.366 | 2.82 | 2.47 | 2.62 |
| 20.60 | 19.50 | -121.81 | -0.415 | -0.802 | -0.429 | 0.893 | -0.270 | -0.359 | 2.82 | 2.47 | 2.62 |
| 20.44 | 20.00 | -122.58 | -0.403 | -0.805 | -0.435 | 0.899 | -0.259 | -0.353 | 2.82 | 2.47 | 2.62 |
| 20.28 | 20.50 | -123.35 | -0.391 | -0.808 | -0.441 | 0.904 | -0.248 | -0.347 | 2.82 | 2.47 | 2.62 |
| 20.12 | 21.00 | -124.12 | -0.378 | -0.813 | -0.443 | 0.910 | -0.239 | -0.339 | 2.82 | 2.47 | 2.62 |
| 19.96 | 21.50 | -124.90 | -0.366 | -0.818 | -0.444 | 0.914 | -0.226 | -0.337 | 2.82 | 2.47 | 2.62 |
| 19.79 | 22.00 | -125.69 | -0.352 | -0.823 | -0.445 | 0.918 | -0.212 | -0.334 | 2.82 | 2.47 | 2.62 |
| 19.61 | 22.50 | -126.49 | -0.339 | -0.828 | -0.447 | 0.922 | -0.198 | -0.332 | 2.82 | 2.47 | 2.62 |
| 19.43 | 23.00 | -127.28 | -0.326 | -0.832 | -0.448 | 0.926 | -0.185 | -0.331 | 2.82 | 2.47 | 2.62 |
| 19.24 | 23.50 | -128.08 | -0.315 | -0.836 | -0.449 | 0.928 | -0.171 | -0.332 | 2.82 | 2.47 | 2.62 |
| 19.05 | 24.00 | -128.87 | -0.307 | -0.839 | -0.449 | 0.929 | -0.161 | -0.334 | 2.82 | 2.47 | 2.62 |
| 18.84 | 24.50 | -129.67 | -0.295 | -0.847 | -0.443 | 0.931 | -0.151 | -0.332 | 2.82 | 2.47 | 2.62 |
| 18.63 | 25.00 | -130.51 | -0.275 | -0.856 | -0.437 | 0.936 | -0.136 | -0.324 | 2.82 | 2.47 | 2.62 |
| 18.40 | 25.50 | -131.36 | -0.253 | -0.863 | -0.438 | 0.941 | -0.113 | -0.320 | 2.82 | 2.47 | 2.62 |
| 18.17 | 26.00 | -132.22 | -0.227 | -0.875 | -0.427 | 0.949 | -0.101 | -0.299 | 2.82 | 2.47 | 2.62 |
| 17.99 | 26.50 | -133.12 | -0.180 | -0.866 | -0.466 | 0.976 | -0.099 | -0.193 | 2.78 | 2.41 | 2.58 |

## La suite, dans le coin puis le long du haut du cadre
Un point tous les 1 po le long de l'arête. Ici la garniture de la porte recouvre déjà l'arête : ne pas la reculer, seulement garder le même bord régulier.

| x | y | a | nx | ny | nz | px | py | pz | prof. arête | bande aujourd'hui | bande voulue |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 17.93 | 26.75 | -133.55 | -0.121 | -0.869 | -0.480 | 0.989 | -0.062 | -0.137 | 2.73 | 2.36 | 2.53 |
| 17.89 | 27.19 | -134.45 | 0.015 | -0.925 | -0.381 | 1.000 | 0.010 | 0.013 | 2.61 | 2.21 | 2.41 |
| 17.94 | 27.48 | -135.40 | 0.083 | -0.983 | -0.163 | 0.992 | 0.065 | 0.112 | 2.52 | 2.12 | 2.32 |

## La lèvre de la porte, de y 16,5 à y 26,5
- Bout de la lèvre : à **2,5 mm** de l'arête (2 à 3), en suivant p. Bord arrondi de 1 à 1,5 mm, régulier, sans dents.
- Face cabine de la lèvre : à la profondeur « prof. arête », donc à fleur du montant. Aujourd'hui la garniture de porte est à 3,2 ou 3,3 po, soit environ 10 mm plus haut que le montant : la faire descendre en pente douce sur les 20 derniers mm avant le bord.
- Épaisseur de la lèvre : **3,5 mm** au plus près du bord.
- Bande : le fond doit être au moins à « bande voulue » (3,5 mm de lèvre + 1,5 mm d'air). « Bande aujourd'hui » est ta joue actuelle, 2,5 mm avant l'arête : elle est déjà un peu plus en retrait, sur toute la hauteur. **Rien à creuser** ; ne la remonte pas.
- Matière de la bande : la même garniture claire. Du noir seulement au ras du joint du cadre et au fond de l'échancrure.

## Les gâches dépassent : à reculer, ou à loger dans le dos de la lèvre
Mesuré sur la porte assemblée à 12 h 50.
- Gâche basse : bout le plus haut en (20.98 ; 17.75 ; -119.60), profondeur 3.05 po ; la bande voulue y est à 2.61 po. Recul pour passer dessous, porte fermée : 11.3 mm.
- Gâche haute : bout le plus haut en (18.99 ; 24.29 ; -129.71), profondeur 2.83 po ; la bande voulue y est à 2.62 po. Recul pour passer dessous, porte fermée : 5.3 mm.
- **Pour que la porte s'ouvre aussi sans toucher, il faut plus : 17 mm pour la basse, 9 mm pour la haute**, tout droit vers la peau (essayé de 0 à 3° avec la lèvre ci-dessous ; 15 mm ne suffit pas pour la basse).
- Les 7 à 8 mm prévus pour la basse ne suffisent donc pas : elle traverserait la lèvre porte fermée. Donner la même course au pêne.
- Autre solution, non essayée : garder un recul plus faible et creuser le dos de la lèvre devant chaque gâche.
- Je n'ai pas vérifié la place derrière les gâches reculées (platine, cadre).

## Ouverture : la lèvre passe
Essai d'une lèvre virtuelle (3,5 mm d'épaisseur, 16 mm de large, à 2,5 mm de l'arête, de y 16,5 à y 26,5), tournée autour de `AXES["PORTE_PILOTE"]`, triangles contre triangles, à 13 angles de 0 à 119° :
- Aucun croisement avec la bande, le cadre, son joint et le tube, à aucun angle.
- Les gâches, là où elles sont aujourd'hui, traversent la lèvre de 0 à 3° : voir le recul ci-dessus.
- L'écart à l'arête grandit au premier degré de 2 mm à y 17, 4 mm à y 20, 8 mm à y 26.
- De y 16 à y 16,5 : lèvre de 2 mm d'épaisseur, à 4 mm de l'arête. Elle passe aussi, et la casquette cache cet endroit.

Contrôle à refaire chez toi avec la vraie garniture : porte à 0, 1°, 2°, 5°, 0,5 et 1.
