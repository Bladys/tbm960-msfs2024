## 3. Plan de la cabine

### 3.1 Places et bras

Six places au plus. Vue de dessus, nez en haut :

```
          gauche                 droite
  a -135  pilote                 passager avant
  a -160  meuble bas             meuble bas
  a -182  intermédiaire (dos à   intermédiaire (dos à
          la route)              la route)
  a -205  porte de cabine        table, écran, issue juste devant
  a -224  arrière gauche         arrière droit      (face à la route)
  a -246  filet de séparation, puis soute
```

| élément | bras, in | a | marque et source |
|---|---|---|---|
| Sièges avant | 178,5 | −135,25 | [D] PIM p. 66, 582 |
| Occupants intermédiaires | 224,8 | −181,55 | [D] PIM p. 66, 582 |
| Occupants arrière | 267,1 | −223,88 | [D] PIM p. 66, 582 |
| Siège arrière, centre de gravité | 278,62 | −235,37 | [D] PIM p. 598 |
| Meubles bas derrière les sièges avant | 203,74 | −160,49 | [D] PIM p. 597 |
| Moquettes, garnitures | 211,42 | −168,17 | [D] PIM p. 597-598 |
| Filet de séparation | 289,53 | −246,28 | [D] PIM p. 598 |
| Soute arrière | 303 | −259,7 | [D] PIM p. 66, 582 |

Le bras dit où pèse l'objet, pas où est son bord. Pour la forme, prendre les places mesurées du chapitre 1. Ce manuel ne donne le bras d'aucun autre équipement de cabine : la liste complète est sur le portail client MyTBM.aero (PIM p. 600). Pour les autres pièces, le bras est donc calculé, bras = 43,25 − a, au milieu de la pièce : voir 3.5 et le champ `bras_centre_in` du JSON. Contrôle : le filet de séparation du modèle donne 289,6 in, pour 289,53 au manuel.

### 3.2 Configurations

- **Six places** : intermédiaires dos à la route, deux sièges arrière face à la route [D] PIM p. 675, 681. C'est celle de F-HAHF, de N960MR et de l'avion de référence [P].
- **Quatre places** : les deux intermédiaires se posent face à la route, à la place des sièges arrière. On les échange de côté pour garder l'accoudoir au couloir [D] PIM p. 676, 925. La soute gagne le grand ou le petit filet.
- **Avec grand meuble** : il prend la place du siège intermédiaire gauche [D] Guide p. 36.

### 3.3 Sièges

| point | intermédiaires | arrière | marque et source |
|---|---|---|---|
| Sens | dos à la route (six places) | face à la route | [D] PIM p. 675, 681 |
| Pieds | caisson à deux jambes noires, fixé par quatre plots dans les rails ; sacoche de cuir noir sous l'assise | deux jambes par siège, platines métalliques, mêmes rails ; sous le bord avant, un caisson garni du cuir du siège, entre deux glissières, environ 360 × 117 mm vers a −220 (une seule vue : de a −214 à −224). Le modèle a déjà une façade de 401 × 121 mm à a −220,6 : la garder, ajouter les glissières | [P] F-HAHF 652, 654, Guide p. 11 et 17 ; [D] PIM p. 930-932 ; [M] caisson |
| Dossier | cuir en trois panneaux, empiècement central perforé en sablier, appuie-tête à bas arrondi | même dessin ; coque arrière en carbone | [P] F-HAHF ; [D] Guide p. 29 |
| Ruban | Ultrasuede sur le chant du dossier et de l'assise, entre deux surpiqûres | pareil | [P] F-HAHF 654, Daher Magnan-130 |
| Accoudoir | un seul, côté couloir, qui se relève contre le dossier ; l'autre est l'accoudoir de paroi | accoudoir central commun qui se relève entre les dossiers, capuchon chromé | [P] F-HAHF, N960MR ; [D] figures PIM p. 678, 932 |
| Ceinture | trois points : sangle de hanche et bretelle ; œillet de la bretelle sur le pion de la languette ; renvoi à l'épaule côté paroi, boucle triangulaire chromée | pareil | [D] PIM p. 684-685 ; [P] F-HAHF |
| Chauffage | interrupteur au bas du bord avant, côté couloir ; deux points en relief sous HI (symbole II), un sous LOW (symbole I) | pareil, près de l'axe | [D] PIM p. 668-674 ; [M] |
| Prises casque | dans la paroi, à droite du siège droit | accoudoir du siège droit ; siège gauche branché derrière le dossier du droit | [D] PIM p. 620, 923 |

### 3.4 Parois et mobilier

| pièce | description | marque et source |
|---|---|---|
| Garniture haute | cuir clair d'une pièce par baie ; joints fins à l'avant et à l'arrière de l'issue et de la porte ; ébrasement lisse à chaque hublot | [P] N960MR |
| Ligne de ceinture | jonc plat carbone ou bois sur toute la longueur, élargi en tablette fixe devant la table et sur la porte | [P] F-HAHF, N960MR, avion de référence |
| Garniture basse | cuir plus foncé, panneaux cousus ; accoudoir de paroi en coin à chaque place ; creux à prise dessous | [P] F-HAHF 652 |
| Table | rangée derrière un panneau de cuir, sous l'écran ; pastille PUSH en haut du panneau, côté arrière ; deux battants à pli transversal ; le panneau basculé porte le battant avant | [P] F-HAHF 652, N960MR, Guide p. 11 |
| Pochette à documents | planche de carbone au bas du panneau, en trois morceaux séparés par deux filets chromés : les bouts, en quart de rond, restent au mur ; le milieu bascule avec le panneau. F-HAHF y range ses fiches HomeSafe | [P] F-HAHF 652, Guide p. 11, 17 |
| Meubles bas | un de chaque côté, derrière les sièges avant ; trois versions : seul, avec support de sacoche, avec meuble haut | [D] Guide p. 36, PIM p. 597 |
| Porte | large tablette, poignée horizontale dans un creux, petits trous de contrôle des verrous ; en bas, le dessous de l'escalier replié, garni de cuir, entre deux limons chromés, avec sa poignée escamotable | [P] N960MR, Guide p. 11, 17 |
| Paroi gauche, devant la porte | bouton CLOSE DOOR en haut ; en bas, porte-gobelet rabattable, puis accoudoir de paroi | [P] Guide p. 11, 17 |
| Plancher | moquette rase, joints en long au droit des rails ; bouches d'air au plancher entre meubles et sièges | [P] N960MR ; [D] PIM p. 833, 934 |
| Soute | plancher surélevé, garniture claire, filet noir à larges sangles | [P] Guide p. 17, tbm.aero |

### 3.5 Secours

| pièce | place | marque et source |
|---|---|---|
| Masques passagers | quatre, dans deux boîtiers de plafond : un à gauche devant la porte, bras 230,8 in (227,4 à 234,1) ; un à droite au-dessus de R3-R4, bras 255,6 in (251,4 à 259,8) | [D] PIM p. 841-844 ; [M] tableau 1.4 |
| Extincteur | garniture droite du poste, à l'avant du siège droit ; bras 169,3 in | [D] PIM p. 869 ; déjà dans le modèle (`CABINE_EXTINCTEUR`, a −126) |
| Lunettes anti-fumée | tiroir du meuble derrière le siège avant droit ; bras du meuble 203,74 in | [D] PIM p. 841 |
| Issue de secours | à droite, hublot R2 ; poignée au milieu du cadre du haut ; bras 225,7 in (214,4 à 236,9) | [D] PIM p. 661-663 |
| Trousse de secours | jamais nommée dans le manuel ; proposée dans le meuble bas gauche, bras 203,74 in [E] | voir `questions.md` |

Bras des masques, de l'extincteur et de l'issue : calculés sur la place de la pièce [M]. Celui du meuble est officiel [D] PIM p. 597.

### 3.6 Étiquettes de cabine

| texte | place | forme | marque et source |
|---|---|---|---|
| pictogramme « défense de fumer » | sous le hublot, au siège intermédiaire gauche ; sur la paroi haute (N960MR, avion de référence) ou sur la paroi basse (Guide p. 11, 17) | rond blanc, dessin noir | [D] PIM p. 85, n° 11 |
| TABLE MUST BE STOWED DURING TAKE-OFF AND LANDING | au-dessus de la table | bande fine, lettres noires | [D] PIM p. 85, n° 12 |
| CLOSE DOOR | devant la porte, autour du bouton | arc blanc sous le bouton, lettres noires | [D] PIM p. 88, n° 21 |
| HOLD TO UNLOCK ; PULL & TURN | porte de cabine, dedans | flèche droite et arc, rouge et blanc | [D] PIM p. 88, n° 22 |
| PULL COVER ; PULL TO OPEN ; flamme REMOVE BEFORE FLIGHT | cache et poignée de l'issue | rouge et blanc | [D] PIM p. 89, n° 24 |
| EXIT | au-dessus de l'issue | plaque en écu, lettres rouges | [D] PIM p. 89, n° 25 |
| OXYGEN MASKS | sur chaque trappe à masques | cadre noir fin | [D] PIM p. 90, n° 27 |
| MAX WEIGHT CAPACITY 1,6 kg - 3,5 lbs | patères et crochets | petite plaque | [D] PIM p. 91, n° 31 |
| limites du petit filet ; limites du grand filet | panneau bas droit ; garniture droite de soute | plaques noires sur clair | [D] PIM p. 82-92 |

Les avions livrés en France ont les mêmes plaques en deux langues (« SORTIE », « TIRER LE CACHE », « MASQUES A OXYGENE ») : vu sur F-HAHF [P].
