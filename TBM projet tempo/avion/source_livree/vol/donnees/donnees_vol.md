# TBM 960 : données de vol réelles

Pour régler et contrôler le modèle de vol en pilotage manuel. Les mêmes données, avec tous les écarts de température et tous les régimes, sont dans `donnees_vol.json`.

**Comment lire.** [O] officiel ; [M] mesuré par moi sur une figure du manuel ; [E] estimé par calcul ; [P] rapporté par un essai de presse ou un pilote. « p. 38 (2.2.1) » : page 38 du fichier PDF, numéro imprimé 2.2.1. Manuel : Pilot's Information Manual TBM 960, édition 0, révision 04.

**Unités.** KIAS : vitesse indiquée ; KCAS : corrigée ; KTAS : vraie. TRQ : couple, 100 % = 895 ch (667 kW) à 1 925 tr/min. USG : gallon américain (3,785 l). Les tableaux sont en atmosphère standard, séparateur fermé, sauf mention contraire.

**Couple des autres modèles.** Un pourcentage lu sur un TBM 900, 930 ou 940 (850 ch) se multiplie par 0,95 pour le 960 ; sur un TBM 700 (700 ch), par 0,78.

## 1. Repères

| Donnée | Valeur | Source |
|---|---|---|
| Référence des bras | plan fictif à 3,000 m (118,1 in) en avant de la face avant de la cloison pare-feu | [O] p. 48 (2.5.3) |
| Centrage | CG % = (bras en m - 4,392) / 1,51 x 100, en % de corde | [O] p. 590 (6.4.11) |
| Plan de l'hélice | 1,095 m (bras de l'hélice sur le TBM 900) | [O] PIM TBM 900 p. 708 |

Bras du manuel (m) vers les fichiers du simulateur : longitudinal en pieds = - bras / 0,3048 ; repère H : a (pouces) = (1,10 - bras) / 0,0254. Le décalage de 1,10 m employé pour accrocher les modèles place l'origine des cfg sur la référence du manuel, à 5 mm près [E].

## 2. Masses, centrage, carburant

| Donnée | Valeur | Source |
|---|---|---|
| Masse à vide standard | 4 784 lb, 2 170 kg | [O] p. 16 (1.3.3) |
| Charge utile maximale | 2 831 lb, 1 284 kg | [O] p. 16 (1.3.3) |
| Maximale au parking (MRW) | 7 430 à 7 650 lb (3 370 à 3 470 kg) selon le centrage | [O] p. 46 (2.5.1) |
| Maximale au décollage (MTOW) | 3 354 kg (7 394 lb) à 23,8 % ; croît linéairement jusqu'à 3 454 kg (7 615 lb) à 34,4 % ; 3 454 kg de 34,4 à 34,7 % ; exemple 3 394 kg à 28 % | [O] p. 46 (2.5.1) |
| Maximale à l'atterrissage (MLW) | 7 110 lb, 3 225 kg | [O] p. 46 (2.5.1) |
| Maximale sans carburant (MZFW) | 6 252 lb, 2 836 kg | [O] p. 46 (2.5.1) |
| Charge alaire | 39,3 lb/ft², 191,9 kg/m² | [O] p. 17 (1.3.4) |
| Charge au cheval | 8,5 lb/SHP, 3,86 kg/SHP | [O] p. 17 (1.3.4) |
| Bagages | soute avant 50 kg ; arrière 100 kg (6 places) ou 180 kg (4 places) | [O] p. 46 (2.5.1) |
| Avion à vide, exemple du manuel | 2 170 kg, 4,727 m, 22,2 % corde | [O] p. 590 (6.4.11) |
| Huile et carburant inutilisable | huile 11,2 kg au bras 2,09 m ; carburant inutilisable 27,2 kg au bras 4,7 m. Exemple de pesée | [O] p. 584 (6.4.5) |
| Bras des roues | roue avant 2,275 m ; roues principales 5,19 m. Liste d'équipements du TBM 900 ; l'écart de 2,915 m retrouve l'empattement du TBM 960 (2,914 m) | [O] PIM TBM 900 p. 692-693 |
| Effet du carburant | la consommation recule le centre de gravité (à surveiller si centrage de 28 à 34,7 % au décollage) | [O] p. 49 (2.5.4) |

Limites de centrage (train sorti, volets rentrés), segments de droite [O] p. 47 (2.5.2) :

| Masse | Limite avant | Limite arrière |
|---|---|---|
| 2 000 kg et moins | 4,604 m (14 %) | 4,928 m (35,5 %) |
| 2 835 kg | 4,664 m (18 %) | 4,928 m (35,5 %) |
| 2 984 kg | 4,707 m (20,85 %) | 4,928 m (35,5 %) |
| 3 169 kg | sur la droite 2 984 - 3 186 kg | 4,928 m (35,5 %) |
| 3 186 kg | 4,752 m (23,8 %) | sur la droite 3 169 - 3 354 kg |
| 3 354 kg | 4,752 m (23,8 %) | 4,921 m (35 %) |
| 3 454 kg | 4,912 m (34,4 %) | 4,916 m (34,7 %) |

Bras de chargement [O] p. 591 (6.4.12) et position pour les cfg :

| Poste | Bras (m) | Longitudinal (ft) |
|---|---|---|
| soute avant | 3,25 | -10,66 |
| sièges avant | 4,534 | -14,88 |
| sièges intermédiaires | 5,71 | -18,73 |
| sièges ou fret arrière | 6,785 | -22,26 |
| soute arrière | 7,695 | -25,25 |
| carburant | 4,82 | -15,81 |

| Donnée | Valeur | Source |
|---|---|---|
| Carburant total | 301 USG, 1 140 l | [O] p. 41 (2.3.2) |
| Utilisable | 292 USG, 1 106 l | [O] p. 41 (2.3.2) |
| Inutilisable | 9 USG, 34 l | [O] p. 41 (2.3.2) |
| Par réservoir | 150,5 USG, 570 l | [O] p. 41 (2.3.2) |
| Utilisable par réservoir | 146 USG, 553 l | [O] p. 782 (7.8.7) |
| Déséquilibre maximal | 15 USG, 57 l | [O] p. 41 (2.3.2) |
| Alarme de bas niveau | 9 USG, 34 l par réservoir | [O] p. 785 (7.8.10) |
| Changement de réservoir | en vol toutes les 5 min ; au sol, ou quand les deux réservoirs sont bas, toutes les 1 min 15 s | [O] p. 783 (7.8.8) |
| Densité | 0,803 kg/l, 3,04 kg/USG, 6,7 lb/USG | [M] p. 587 (6.4.8) |

Chargements d'essai à saisir dans le simulateur [E], calculés avec la masse à vide de l'exemple du manuel :

| Cas | Carburant | Sièges avant | Milieu | Arrière | Soute arrière | Centrage | CG (ft) |
|---|---|---|---|---|---|---|---|
| essai courant 2 984 kg (6 579 lb) | 146 USG (444 kg) | 170 kg | 150 kg | 0 kg | 50 kg | 28,9 % | -15,84 |
| masse maximale 3 354 kg (7 394 lb) | 247,9 USG (754 kg) | 170 kg | 150 kg | 60 kg | 50 kg | 31,2 % | -15,96 |
| atterrissage lourd 3 225 kg (7 110 lb) | 205,5 USG (625 kg) | 170 kg | 150 kg | 60 kg | 50 kg | 31,3 % | -15,96 |
| léger 2 500 kg (5 512 lb) | 80,6 USG (245 kg) | 85 kg | 0 kg | 0 kg | 0 kg | 22,4 % | -15,52 |

## 3. Dimensions et géométrie

| Donnée | Valeur | Source |
|---|---|---|
| Longueur, hauteur, envergure | 10,736 m ; 4,355 m ; 12,833 m avec winglets | [O] p. 12 (1.2.1) et 13 |
| Empattement, voie | 2,914 m ; 3,874 m | [O] p. 12 (1.2.1) |
| Garde de l'hélice au sol | 0,207 m (8,15 in) au minimum | [O] p. 12 (1.2.1) |
| Surface alaire | 18,00 m² | [O] TCDS A.010 p. 13 |

|  | Voilure | Empennage horizontal | Dérive |
|---|---|---|---|
| Surface (m²) | 18,00 | 4,879 | 3,092 |
| Corde à l'emplanture (m) | 1,765 (y = 0,650) | 1,186 | 2,12 |
| Corde à l'extrémité (m) | 1,12 | 0,795 | 0,775 |
| Corde moyenne (m) | 1,51 (y = 2,793) | 0,995 (y = 1,147) | 1,551 |
| Allongement | 8,216 | 5,034 | 1,481 |
| Calage, dièdre | 2° ; 6,5° | 0,5° ; 6,5° | - |
| Flèche | 0° au quart avant | - | 45° au bord d'attaque |
| Profil | RA 16-43 à l'emplanture, RA 13.3-43 à l'extrémité | NACA 64(2)-A415 modifié | NACA 63(1)-A012 modifié |
| Gouverne (m²) | ailerons 0,897 ; spoilers 0,167 ; volets 3,78 | profondeur 2,022, tab 0,322 | direction 1,103, tab 0,126 |

Source : [O] manuel TBM 700 A/B, p. 399 et 402 du PDF ; mêmes nombres dans le manuel du TBM 850. Depuis le TBM 900, la dérive a une arête dorsale agrandie dont la surface n'est pas publiée.

## 4. Vitesses

| Donnée | Valeur | Source |
|---|---|---|
| VMO | 271 KCAS, 266 KIAS | [O] p. 38 (2.2.1) |
| VA (manœuvre) | 160 KCAS, 158 KIAS | [O] p. 38 (2.2.1) |
| Volets TO | 180 KCAS, 178 KIAS | [O] p. 38 (2.2.1) |
| Volets LDG | 120 KCAS, 122 KIAS | [O] p. 38 (2.2.1) |
| Sortie du train | 180 KCAS, 178 KIAS | [O] p. 38 (2.2.1) |
| Rentrée du train | 151 KCAS, 150 KIAS | [O] p. 38 (2.2.1) |
| Sortie en secours | 151 KCAS, 150 KIAS | [O] p. 38 (2.2.1) |
| Train sorti | 180 KCAS, 178 KIAS | [O] p. 38 (2.2.1) |
| Couleurs du badin | rouge au-dessous de 65 ; blanc épais 65-81 ; blanc fin et vert fin 81-122 ; vert épais 122-266 ; barre rouge et blanche au-dessus de 266 KIAS | [O] p. 68 (2.8.1) |
| Plafond | 31 000 ft, 9 449 m | [O] p. 63 (2.6.14) |
| Pression différentielle | 6,2 psi | [O] p. 63 (2.6.14) |
| Facteurs de charge | volets rentrés -1,5/+3,8 g au-dessous de 6 579 lb, -1,5/+3,5 g au-dessus ; volets sortis 0/+2,0 g ; facteurs de charge négatifs volontaires interdits ; inclinaison 60° au plus ; vrilles interdites | [O] p. 50 (2.6.1) |
| Températures | démarrage et décollage de -40 °C à ISA+37 °C (0 à 8 000 ft) ; en vol ISA+30 °C au-dessus de 8 000 ft | [O] p. 50 (2.6.1) |

| Donnée | Valeur | Source |
|---|---|---|
| Rotation | 90 KIAS, volets TO, 7 615 lb | [O] p. 284 (4.2.1) |
| VX | 100 KIAS, lisse | [O] p. 284 (4.2.1) |
| VY | 124 KIAS, lisse | [O] p. 284 (4.2.1) |
| Montée | 124 KIAS, ou 170 KIAS puis M 0,40 | [O] p. 358 (4.4.49) |
| Rentrée des volets | au-dessus de 115 KIAS ; pas avant 500 ft sol en montée initiale à VX (100 KIAS) | [O] p. 354 (4.4.45) |
| Approche | 85 KIAS, volets LDG, 7 110 lb | [O] p. 284 (4.2.1) |
| Plané | 120 KIAS, lisse (finesse maximale) | [O] p. 284 (4.2.1) |
| Panne moteur après décollage | UP 105 à 178 ; TO 100 à 178 ; LDG 85 à 122 KIAS | [O] p. 110 (3.3.3) |
| Volets bloqués | entre UP et TO : approche 105 KIAS, distance +60 % ; au-delà de TO : 100 KIAS, +50 % | [O] p. 208 (3A.7.3) |
| Sans profondeur | volets LDG, 95 KIAS, pente douce d'environ 300 ft/min au compensateur manuel | [O] p. 218 (3A.7.13) |
| Minimales en givre | KIAS : UP 130/135, TO 110/115, LDG 90/95 (au-dessous / au-dessus de 6 579 lb) | [O] p. 383 (4.5.4) |
| Effets du givre | décrochage jusqu'à +20 (UP), +15 (TO), +10 (LDG) KIAS ; vario -10 % ; croisière -10 % ; atterrissage à 90 KIAS : +20 % de distance | [O] p. 384 (4.5.5) |

Vitesse de rotation selon la masse, volets TO (graduations du manuel, [M] p. 351 (4.4.42)) :

| Masse (lb) | 4 863 | 5 134 | 5 419 | 5 696 | 5 987 | 6 287 | 6 595 | 6 910 | 7 229 |
|---|---|---|---|---|---|---|---|---|---|
| VR (KIAS) | 73 | 75 | 77 | 79 | 81 | 83 | 85 | 87 | 89 |

De 7 394 à 7 615 lb : 90 KIAS.

Correction du badin (KIAS vers KCAS) [O] p. 416 (5.3.1) :

- UP : 125 → 128 ; 150 → 154 ; 175 → 179 ; 200 → 205 ; 225 → 230 ; 250 → 255 ; 266 → 271
- TO, train sorti : 70 → 69 ; 80 → 80 ; 90 → 90 ; 100 → 101 ; 120 → 121 ; 140 → 141 ; 160 → 162
- LDG, train sorti : 60 → 58 ; 70 → 68 ; 80 → 78 ; 90 → 88 ; 100 → 98 ; 110 → 108 ; 120 → 118

## 5. Décrochage

Moteur au ralenti, KIAS / KCAS, [O] p. 422 (5.6.1). Mêmes vitesses de 7 394 à 7 615 lb, car le centrage recule en même temps.

| Masse | Configuration | 0° | 30° | 45° | 60° |
|---|---|---|---|---|---|
| 4 850 lb (2 200 kg) | UP, train rentré | 65 / 66 | 70 / 71 | 78 / 79 | 91 / 93 |
| 4 850 lb (2 200 kg) | TO, train sorti | 62 / 63 | 67 / 68 | 73 / 75 | 87 / 89 |
| 4 850 lb (2 200 kg) | LDG, train sorti | 53 / 53 | 57 / 57 | 63 / 63 | 75 / 75 |
| 5 512 lb (2 500 kg) | UP, train rentré | 70 / 71 | 75 / 76 | 82 / 84 | 98 / 100 |
| 5 512 lb (2 500 kg) | TO, train sorti | 66 / 67 | 71 / 72 | 78 / 80 | 93 / 95 |
| 5 512 lb (2 500 kg) | LDG, train sorti | 57 / 57 | 61 / 61 | 68 / 68 | 81 / 81 |
| 6 579 lb (2 984 kg) | UP, train rentré | 75 / 76 | 80 / 82 | 88 / 90 | 105 / 107 |
| 6 579 lb (2 984 kg) | TO, train sorti | 71 / 72 | 75 / 77 | 84 / 86 | 100 / 102 |
| 6 579 lb (2 984 kg) | LDG, train sorti | 61 / 61 | 66 / 66 | 73 / 73 | 86 / 86 |
| 7 394 lb (3 354 kg) | UP, train rentré | 81 / 83 | 88 / 89 | 97 / 99 | 117 / 119 |
| 7 394 lb (3 354 kg) | TO, train sorti | 77 / 77 | 81 / 83 | 91 / 92 | 108 / 109 |
| 7 394 lb (3 354 kg) | LDG, train sorti | 65 / 65 | 69 / 70 | 76 / 77 | 92 / 92 |

Alarme : voix et vibreur de manche, au plus tard 5 kt au-dessus du décrochage dans toutes les configurations [O] p. 868 (7.15.1). Vrille : ralenti, ailerons au neutre, direction à fond contre la vrille, profondeur au neutre, volets UP [O] p. 175 (3.13.4).

## 6. Décollage

Conditions : train sorti, volets TO, procédure de décollage court (couple maximal avant de lâcher les freins), piste en dur, sèche et plate [O] p. 478 (5.9.1).

Roulage / passage des 50 ft, en pieds :

| Masse | VR | à 50 ft | Assiette | niveau mer | 2 000 ft | 4 000 ft | 6 000 ft | 8 000 ft | Page |
|---|---|---|---|---|---|---|---|---|---|
| 5 512 lb | 77 KIAS | 91 KIAS | 15° | 850 / 1 380 | 945 / 1 520 | 1 065 / 1 675 | 1 190 / 1 850 | 1 335 / 2 040 | 480 (5.9.3) |
| 6 579 lb | 85 KIAS | 94 KIAS | 15° | 1 260 / 1 820 | 1 415 / 2 010 | 1 580 / 2 225 | 1 765 / 2 460 | 1 990 / 2 715 | 482 (5.9.5) |
| 7 394 lb | 90 KIAS | 99 KIAS | 12,5° | 1 720 / 2 440 | 1 920 / 2 700 | 2 165 / 2 990 | 2 415 / 3 305 | 2 700 / 3 645 | 484 (5.9.7) |
| 7 615 lb | 90 KIAS | 99 KIAS | 12,5° | 1 805 / 2 535 | 2 015 / 2 805 | 2 255 / 3 110 | 2 540 / 3 435 | 2 835 / 3 795 | 486 (5.9.9) |

Corrections : vent de face -10 % par 10 kt ; vent arrière +30 % par 10 kt ; herbe dure +7 %, courte +10 %, piste mouillée +15 %, herbe haute +25 %, glissante +30 % [O] p. 478 (5.9.1). Volets rentrés : distances +15 % et VR +5 KIAS [O] p. 388-389 (4.5.9).

Accélération moyenne qu'exigent ces distances [E] : 5 512 lb 3 m/s² ; 6 579 lb 2,49 m/s² ; 7 394 lb 2,04 m/s² ; 7 615 lb 1,95 m/s². Soit environ 13 s ; 18 s ; 23 s ; 24 s de roulage à accélération constante ; en réalité un peu moins, car l'avion accélère plus fort au début.

## 7. Atterrissage

Conditions : train sorti, volets LDG, freinage maximal sans inversion, piste en dur, sèche et plate [O] p. 566 (5.14.1). Corrections : mêmes corrections de vent et de revêtement qu'au décollage.

| Masse | à 50 ft | Toucher | niveau mer | 2 000 ft | 4 000 ft | 6 000 ft | 8 000 ft | Page |
|---|---|---|---|---|---|---|---|---|
| 7 110 lb | 85 KIAS | 78 KIAS | 1 840 / 2 430 | 1 970 / 2 590 | 2 135 / 2 790 | 2 300 / 2 955 | 2 495 / 3 180 | 567 (5.14.2) |
| 6 250 lb | 80 KIAS | 65 KIAS | 1 215 / 2 135 | 1 310 / 2 265 | 1 410 / 2 395 | 1 510 / 2 525 | 1 610 / 2 690 | 568 (5.14.3) |
| 5 071 lb | 80 KIAS | 60 KIAS | 1 030 / 2 135 | 1 115 / 2 265 | 1 200 / 2 395 | 1 280 / 2 525 | 1 360 / 2 690 | 569 (5.14.4) |

## 8. Montée

Taux de montée en ft/min, couple maximal :

| Cas | Masse | Vitesse | niveau mer | 2 000 ft | 4 000 ft | 6 000 ft | 8 000 ft | Page |
|---|---|---|---|---|---|---|---|---|
| 124 KIAS, lisse | 5 794 lb | 124 KIAS | 2 855 | 2 830 | 2 805 | 2 770 | 2 735 | 489 (5.10.2) |
| 124 KIAS, lisse | 6 594 lb | 124 KIAS | 2 410 | 2 385 | 2 360 | 2 330 | 2 290 | 489 (5.10.2) |
| 124 KIAS, lisse | 7 394 lb | 124 KIAS | 2 050 | 2 025 | 1 995 | 1 970 | 1 935 | 489 (5.10.2) |
| 124 KIAS, lisse | 7 615 lb | 124 KIAS | 1 970 | 1 950 | 1 925 | 1 900 | 1 870 | 489 (5.10.2) |
| 170 KIAS, lisse | 5 794 lb | 170 KIAS | 2 365 | 2 325 | 2 280 | 2 235 | 2 190 | 490 (5.10.3) |
| 170 KIAS, lisse | 6 594 lb | 170 KIAS | 2 025 | 1 990 | 1 950 | 1 910 | 1 870 | 490 (5.10.3) |
| 170 KIAS, lisse | 7 394 lb | 170 KIAS | 1 755 | 1 720 | 1 685 | 1 645 | 1 605 | 490 (5.10.3) |
| 170 KIAS, lisse | 7 615 lb | 170 KIAS | 1 705 | 1 670 | 1 635 | 1 595 | 1 555 | 490 (5.10.3) |
| après remise de gaz : train sorti, volets LDG | 6 594 lb | 90 KIAS | 1 565 | 1 535 | 1 500 | 1 465 | 1 430 | 498 (5.10.11) |
| après remise de gaz : train sorti, volets LDG | 7 394 lb | 95 KIAS | 1 275 | 1 245 | 1 210 | 1 175 | 1 135 | 498 (5.10.11) |
| après remise de gaz : train sorti, volets LDG | 7 615 lb | 95 KIAS | 1 205 | 1 170 | 1 140 | 1 100 | 1 060 | 498 (5.10.11) |
| train rentré, volets TO | 6 594 lb | 110 KIAS | 2 250 | 2 230 | 2 215 | 2 190 | 2 165 | 499 (5.10.12) |
| train rentré, volets TO | 7 394 lb | 115 KIAS | 1 940 | 1 925 | 1 900 | 1 875 | 1 850 | 499 (5.10.12) |
| train rentré, volets TO | 7 615 lb | 115 KIAS | 1 865 | 1 845 | 1 825 | 1 800 | 1 775 | 499 (5.10.12) |

Du niveau de la mer à l'altitude, 124 KIAS : temps / USG / NM, [O] p. 493 (5.10.6)

| Altitude | 5 794 lb | 6 579 lb | 7 394 lb | 7 615 lb |
|---|---|---|---|---|
| 2 000 ft | 0:45 / 1,0 / 1 | 0:45 / 1,2 / 2 | 1:00 / 1,5 / 2 | 1:00 / 1,5 / 2 |
| 4 000 ft | 1:30 / 2,1 / 3 | 1:45 / 2,4 / 4 | 2:00 / 2,9 / 4 | 2:00 / 2,9 / 4 |
| 6 000 ft | 2:15 / 3,1 / 5 | 2:30 / 3,6 / 5 | 3:00 / 4,3 / 6 | 3:15 / 4,3 / 7 |
| 8 000 ft | 3:00 / 4,1 / 6 | 3:30 / 4,8 / 7 | 4:00 / 5,7 / 9 | 4:15 / 5,7 / 9 |
| 10 000 ft | 3:45 / 5,0 / 8 | 4:15 / 5,9 / 10 | 5:15 / 7,0 / 11 | 5:15 / 7,1 / 12 |
| 12 000 ft | 4:30 / 6,0 / 10 | 5:15 / 7,1 / 12 | 6:15 / 8,4 / 14 | 6:15 / 8,4 / 14 |
| 14 000 ft | 5:15 / 6,9 / 12 | 6:15 / 8,2 / 14 | 7:15 / 9,7 / 17 | 7:30 / 9,8 / 17 |
| 16 000 ft | 6:00 / 7,9 / 14 | 7:00 / 9,3 / 16 | 8:15 / 11,0 / 19 | 8:30 / 11,1 / 20 |
| 18 000 ft | 6:45 / 8,8 / 16 | 8:00 / 10,4 / 19 | 9:30 / 12,4 / 22 | 9:45 / 12,5 / 23 |
| 20 000 ft | 7:30 / 9,7 / 18 | 9:00 / 11,5 / 21 | 10:45 / 13,7 / 26 | 11:00 / 13,8 / 26 |
| 22 000 ft | 8:15 / 10,6 / 20 | 10:00 / 12,7 / 24 | 11:45 / 15,1 / 29 | 12:15 / 15,2 / 30 |
| 24 000 ft | 9:15 / 11,6 / 23 | 11:00 / 13,8 / 27 | 13:00 / 16,5 / 32 | 13:30 / 16,6 / 34 |
| 26 000 ft | 10:00 / 12,5 / 25 | 12:00 / 14,9 / 30 | 14:15 / 17,9 / 37 | 14:45 / 18,0 / 38 |
| 28 000 ft | 11:00 / 13,5 / 28 | 13:15 / 16,2 / 34 | 16:00 / 19,4 / 41 | 16:30 / 19,6 / 43 |
| 30 000 ft | 12:15 / 14,6 / 32 | 14:30 / 17,5 / 39 | 17:45 / 21,1 / 47 | 18:15 / 21,3 / 49 |
| 31 000 ft | 12:45 / 15,1 / 34 | 15:30 / 18,2 / 41 | 18:45 / 21,9 / 51 | 19:15 / 22,2 / 52 |

Du niveau de la mer à l'altitude, 170 KIAS puis M 0,40 : temps / USG / NM, [O] p. 496 (5.10.9)

| Altitude | 5 794 lb | 6 579 lb | 7 394 lb | 7 615 lb |
|---|---|---|---|---|
| 2 000 ft | 0:45 / 1,2 / 2 | 1:00 / 1,4 / 3 | 1:15 / 1,7 / 3 | 1:15 / 1,7 / 3 |
| 4 000 ft | 1:45 / 2,4 / 5 | 2:00 / 2,8 / 6 | 2:15 / 3,3 / 7 | 2:15 / 3,3 / 7 |
| 6 000 ft | 2:30 / 3,6 / 8 | 3:00 / 4,2 / 9 | 3:30 / 4,9 / 10 | 3:30 / 4,9 / 11 |
| 8 000 ft | 3:30 / 4,8 / 10 | 4:00 / 5,6 / 12 | 4:45 / 6,5 / 14 | 4:45 / 6,5 / 14 |
| 10 000 ft | 4:30 / 6,0 / 13 | 5:15 / 7,0 / 16 | 6:00 / 8,1 / 18 | 6:00 / 8,1 / 19 |
| 12 000 ft | 5:15 / 7,2 / 16 | 6:15 / 8,4 / 19 | 7:15 / 9,7 / 22 | 7:30 / 9,7 / 23 |
| 14 000 ft | 6:15 / 8,4 / 20 | 7:15 / 9,8 / 23 | 8:30 / 11,4 / 27 | 8:45 / 11,3 / 27 |
| 16 000 ft | 7:15 / 9,5 / 23 | 8:30 / 11,2 / 27 | 10:00 / 13,0 / 32 | 10:00 / 13,0 / 32 |
| 18 000 ft | 8:15 / 10,7 / 27 | 9:45 / 12,6 / 32 | 11:15 / 14,7 / 37 | 11:30 / 14,6 / 38 |
| 20 000 ft | 9:15 / 11,9 / 31 | 11:00 / 14,0 / 36 | 12:45 / 16,4 / 42 | 13:00 / 16,3 / 43 |
| 22 000 ft | 10:30 / 13,2 / 35 | 12:15 / 15,4 / 41 | 14:15 / 18,1 / 48 | 14:30 / 18,0 / 49 |
| 24 000 ft | 11:30 / 14,4 / 39 | 13:30 / 16,9 / 46 | 15:45 / 19,8 / 54 | 16:15 / 19,7 / 55 |
| 26 000 ft | 12:30 / 15,5 / 43 | 14:45 / 18,2 / 51 | 17:15 / 21,3 / 60 | 17:30 / 21,3 / 61 |
| 28 000 ft | 13:30 / 16,5 / 48 | 16:00 / 19,5 / 56 | 18:45 / 22,9 / 66 | 19:15 / 22,9 / 68 |
| 30 000 ft | 14:45 / 17,6 / 52 | 17:15 / 20,8 / 62 | 20:30 / 24,6 / 73 | 21:00 / 24,6 / 75 |
| 31 000 ft | 15:15 / 18,2 / 55 | 18:15 / 21,5 / 65 | 21:30 / 25,5 / 77 | 22:00 / 25,5 / 79 |

Couple maximal disponible en atmosphère standard (%), interpolé dans les tableaux du manuel selon la température [O] p. 428-431, 445-448, 462-465 (5.8) :

| Niveau | 230 | 240 | 250 | 260 | 270 | 280 | 290 | 300 | 310 |
|---|---|---|---|---|---|---|---|---|---|
| Montée 124 KIAS | 100 | 97 | 94 | 91 | 88 | 85 | 82 | 79 | 76 |
| Montée 170 KIAS / M 0,40 | 100 | 100 | 99 | 95 | 92 | 89 | 85 | 82 | 78 |
| Croisière maximale | 100 | 100 | 100 | 100 | 100 | 98 | 95 | 92 | 88 |

Au-dessous du niveau 230 : 100 % partout.

## 9. Croisière

Atmosphère standard, séparateur fermé, prélèvement normal. KIAS / KTAS par masse. Les 56 tableaux du manuel (7 écarts de température, séparateur, prélèvement) sont dans le JSON.

**Croisière maximale (MXCR)** [O] p. 505 (5.11.6)

| Altitude (ft) | OAT (°C) | TRQ (%) | USG/h | 5 500 lb | 6 300 lb | 7 100 lb | 7 300 lb |
|---|---|---|---|---|---|---|---|
| 0 | 16 | 100 | 88,5 | 237 / 242 | 237 / 242 | 236 / 241 | 236 / 241 |
| 5 000 | 6 | 100 | 81,4 | 232 / 255 | 232 / 254 | 231 / 253 | 231 / 253 |
| 10 000 | -4 | 100 | 75,6 | 227 / 268 | 227 / 268 | 226 / 267 | 226 / 267 |
| 15 000 | -14 | 100 | 72,5 | 222 / 283 | 222 / 283 | 221 / 282 | 221 / 281 |
| 18 000 | -20 | 100 | 70,2 | 219 / 293 | 219 / 292 | 218 / 291 | 217 / 291 |
| 20 000 | -24 | 100 | 68,9 | 217 / 300 | 216 / 299 | 215 / 297 | 215 / 297 |
| 21 000 | -26 | 100 | 68,3 | 216 / 303 | 215 / 302 | 214 / 301 | 214 / 300 |
| 22 000 | -28 | 100 | 67,9 | 215 / 307 | 214 / 306 | 213 / 304 | 213 / 304 |
| 23 000 | -30 | 100 | 67,4 | 214 / 310 | 213 / 309 | 212 / 308 | 212 / 307 |
| 24 000 | -32 | 100 | 67,1 | 213 / 314 | 212 / 313 | 211 / 311 | 211 / 311 |
| 25 000 | -34 | 100 | 66,8 | 212 / 318 | 211 / 317 | 210 / 315 | 210 / 314 |
| 26 000 | -36 | 100 | 66,6 | 211 / 322 | 210 / 320 | 209 / 319 | 209 / 318 |
| 27 000 | -37 | 100 | 66,5 | 210 / 326 | 209 / 324 | 208 / 322 | 208 / 322 |
| 28 000 | -39 | 98 | 64,9 | 210 / 330 | 208 / 328 | 207 / 326 | 206 / 325 |
| 29 000 | -41 | 94 | 62,8 | 206 / 330 | 204 / 328 | 203 / 325 | 202 / 324 |
| 30 000 | -43 | 91 | 60,7 | 202 / 329 | 200 / 327 | 199 / 324 | 198 / 323 |
| 31 000 | -45 | 87 | 58,3 | 198 / 329 | 196 / 326 | 194 / 323 | 194 / 322 |

**Croisière recommandée (RCR)** [O] p. 535 (5.11.36)

| Altitude (ft) | OAT (°C) | TRQ (%) | USG/h | 5 500 lb | 6 300 lb | 7 100 lb | 7 300 lb |
|---|---|---|---|---|---|---|---|
| 0 | 16 | 95 | 85,7 | 225 / 230 | 231 / 236 | 235 / 240 | 235 / 240 |
| 5 000 | 6 | 88 | 75,3 | 215 / 236 | 219 / 241 | 223 / 245 | 225 / 247 |
| 10 000 | -4 | 83 | 67,1 | 199 / 236 | 207 / 245 | 213 / 252 | 215 / 254 |
| 15 000 | -14 | 76 | 60,4 | 193 / 248 | 197 / 252 | 201 / 257 | 203 / 260 |
| 18 000 | -20 | 79 | 59,5 | 193 / 259 | 197 / 265 | 201 / 270 | 201 / 270 |
| 20 000 | -24 | 81 | 59,2 | 193 / 268 | 197 / 273 | 201 / 278 | 201 / 278 |
| 21 000 | -26 | 81 | 58,0 | 195 / 275 | 197 / 278 | 199 / 280 | 201 / 283 |
| 22 000 | -28 | 82 | 58,0 | 195 / 279 | 197 / 282 | 199 / 285 | 201 / 288 |
| 23 000 | -30 | 83 | 58,0 | 195 / 284 | 197 / 287 | 199 / 289 | 199 / 289 |
| 24 000 | -32 | 84 | 58,1 | 195 / 289 | 197 / 291 | 199 / 294 | 199 / 294 |
| 25 000 | -34 | 85 | 58,3 | 195 / 293 | 197 / 296 | 199 / 299 | 199 / 299 |
| 26 000 | -36 | 86 | 58,5 | 195 / 298 | 197 / 301 | 199 / 304 | 199 / 304 |
| 27 000 | -37 | 85 | 57,8 | 195 / 303 | 195 / 303 | 197 / 306 | 197 / 306 |
| 28 000 | -39 | 84 | 57,0 | 193 / 305 | 193 / 305 | 195 / 308 | 195 / 308 |
| 29 000 | -41 | 81 | 55,1 | 189 / 305 | 189 / 305 | 191 / 308 | 191 / 308 |
| 30 000 | -43 | 79 | 53,2 | 186 / 304 | 186 / 304 | 187 / 307 | 187 / 307 |
| 31 000 | -45 | 74 | 50,3 | 182 / 303 | 182 / 303 | 182 / 303 | 182 / 303 |

**Croisière longue distance (LRCR)** [O] p. 551 (5.11.52)

| Altitude (ft) | OAT (°C) | TRQ (%) | USG/h | 5 500 lb | 6 300 lb | 7 100 lb | 7 300 lb |
|---|---|---|---|---|---|---|---|
| 0 | 16 | 44 | 58,7 | 172 / 176 | 176 / 180 | 182 / 186 | 184 / 188 |
| 5 000 | 6 | 41 | 51,4 | 162 / 179 | 166 / 183 | 180 / 198 | 182 / 200 |
| 10 000 | -4 | 41 | 46,8 | 158 / 188 | 162 / 193 | 168 / 199 | 170 / 202 |
| 15 000 | -14 | 39 | 42,5 | 148 / 191 | 154 / 198 | 162 / 208 | 164 / 211 |
| 18 000 | -20 | 40 | 40,4 | 144 / 195 | 152 / 205 | 160 / 216 | 162 / 218 |
| 20 000 | -24 | 41 | 39,4 | 144 / 201 | 152 / 212 | 158 / 220 | 160 / 223 |
| 21 000 | -26 | 41 | 38,9 | 146 / 207 | 152 / 216 | 156 / 221 | 158 / 224 |
| 22 000 | -28 | 41 | 37,9 | 146 / 211 | 150 / 216 | 156 / 225 | 158 / 227 |
| 23 000 | -30 | 41 | 37,5 | 144 / 212 | 150 / 220 | 154 / 226 | 156 / 228 |
| 24 000 | -32 | 41 | 36,6 | 144 / 215 | 148 / 221 | 152 / 227 | 154 / 229 |
| 25 000 | -34 | 42 | 36,3 | 146 / 222 | 148 / 225 | 152 / 230 | 154 / 233 |
| 26 000 | -36 | 42 | 36,1 | 148 / 228 | 148 / 228 | 150 / 231 | 152 / 234 |
| 27 000 | -37 | 44 | 36,4 | 150 / 235 | 150 / 235 | 152 / 238 | 152 / 238 |
| 28 000 | -39 | 46 | 36,8 | 152 / 243 | 152 / 243 | 152 / 243 | 152 / 243 |
| 29 000 | -41 | 47 | 36,6 | 150 / 244 | 152 / 247 | 152 / 247 | 152 / 247 |
| 30 000 | -43 | 48 | 36,5 | 150 / 248 | 152 / 251 | 152 / 251 | 152 / 251 |
| 31 000 | -45 | 47 | 35,9 | 148 / 249 | 150 / 252 | 150 / 252 | 150 / 252 |

**Attention.** Les tableaux RCR et LRCR impriment un seul couple et un seul débit pour toutes les masses alors que la vitesse y augmente avec la masse, ce qui est impossible à couple égal ; aucune note ne l'explique (pages 530, 531, 546 et 547 lues). Seul MXCR est cohérent : c'est lui qu'il faut prendre pour régler la traînée. Le couple recalculé avec la polaire de la section 21 correspond à environ 7 100 lb pour RCR et 6 300 lb pour LRCR [E].

Débit selon le couple [E] : USG/h = a + b x TRQ (tiré des trois tableaux ci-dessus).

| Altitude (ft) | 0 | 5 000 | 10 000 | 15 000 | 20 000 | 24 000 | 28 000 | 31 000 |
|---|---|---|---|---|---|---|---|---|
| a | 35,3 | 30,6 | 26,8 | 23,3 | 18,9 | 15,4 | 11,9 | 9,6 |
| b | 0,532 | 0,508 | 0,488 | 0,492 | 0,500 | 0,517 | 0,540 | 0,560 |

## 10. Descente et attente

Descente : 230 KCAS, lisse, puissance réglée pour tenir le vario, [O] p. 562 (5.12.1). Temps / USG / NM jusqu'au niveau de la mer :

| Depuis | 1 500 ft/min | 2 000 ft/min | 2 500 ft/min |
|---|---|---|---|
| 31 000 ft | 20:40 / 18,5 / 101 | 15:30 / 12,4 / 75 | 12:25 / 9,0 / 60 |
| 28 000 ft | 18:40 / 16,8 / 89 | 14:00 / 11,3 / 66 | 11:10 / 8,3 / 53 |
| 24 000 ft | 16:00 / 14,5 / 73 | 12:00 / 9,8 / 55 | 9:35 / 7,3 / 44 |
| 20 000 ft | 13:20 / 12,3 / 59 | 10:00 / 8,4 / 44 | 8:00 / 6,3 / 35 |
| 16 000 ft | 10:40 / 10,0 / 46 | 8:00 / 6,8 / 34 | 6:25 / 5,2 / 27 |
| 10 000 ft | 6:40 / 6,4 / 27 | 5:00 / 4,5 / 21 | 4:00 / 3,4 / 16 |
| 6 000 ft | 4:00 / 3,9 / 16 | 3:00 / 2,8 / 12 | 2:25 / 2,2 / 10 |
| 2 000 ft | 1:20 / 1,4 / 5 | 1:00 / 1,0 / 4 | 0:50 / 0,8 / 3 |

Attente : 120 KIAS, lisse, couple d'environ 25 %, [O] p. 564 (5.13.1). USG en 30 minutes :

| Altitude | 0 ft | 5 000 ft | 10 000 ft | 15 000 ft | 20 000 ft |
|---|---|---|---|---|---|
| 5 500 lb | 23,5 | 20,8 | 18,7 | 17,3 | 15,9 |
| 6 300 lb | 24,1 | 21,4 | 19,4 | 18,1 | 16,7 |

Exemples d'autopoussée [O] p. 772 (7.7.7) : 3 000 ft à 120 KIAS, environ 28 % ; 5 000 ft longue distance, 41 % et environ 180 KIAS ; niveau 280 maximum, 98 % et environ 210 KIAS (masses non indiquées).

## 11. Plané moteur coupé

Vitesse : 120 KIAS, moteur arrêté, hélice en drapeau, lisse [O] p. 138 (3.6.3). Finesse : **13,7** [M] : trait de la figure 3.6.1, p. 136 (3.6.1), 31 060 ft pour 70,05 NM, vent nul, masse non indiquée.

| Altitude (ft) | 0 | 2 000 | 5 000 | 10 000 | 15 000 | 20 000 | 25 000 | 30 000 |
|---|---|---|---|---|---|---|---|---|
| KTAS | 123 | 126 | 132 | 143 | 154 | 167 | 182 | 199 |
| Taux de chute (ft/min) [E] | 910 | 930 | 970 | 1 050 | 1 140 | 1 230 | 1 340 | 1 470 |

Descente rapide : environ 11,8 NM pour perdre 19 000 ft (rapport 3,8) au ralenti à VMO, lisse [M] p. 136 (3.6.1). En plané simulé moteur tournant, environ 7 % de couple imite l'hélice en drapeau [P] Gerzanics.

## 12. Moteur

| Donnée | Valeur | Source |
|---|---|---|
| Type | Pratt & Whitney Canada PT6E-66XT, turbine libre, 4 étages axiaux + 1 centrifuge, 1 étage de générateur de gaz + 2 étages de puissance, FADEC à deux voies | [O] p. 14 (1.3.1) |
| Puissance | 895 SHP, 667 kW à 1 925 tr/min = 100 % TRQ | [O] p. 14 (1.3.1) |
| Limite de couple | 103 % à 1 925 tr/min ; de 103 à 118 % pendant 20 s au plus | [O] p. 40 (2.3.1) |
| Couple certifié du moteur | 3 417 N·m en continu ; 3 890 N·m pendant 20 s | [O] TCDS IM.E.008 p. 12 |
| Ng | 104 % ; de 104 à 104,3 % pendant 20 s ; arc vert 90 à 104 % ; chiffres verts dès 50,7 % | [O] p. 40, 69, 71 (2.3.1) |
| Régimes certifiés | N1 max 39 000 tr/min ; N2 100 % = 2 000 tr/min à l'hélice (29 843 à la turbine) ; transitoire 2 200 tr/min | [O] TCDS IM.E.008 p. 11 |
| ITT en marche | 850 °C continu ; 850 à 900 °C pendant 20 s ; en utilisation normale le FADEC reste sous 840 °C | [O] p. 40 (2.3.1) |
| ITT au démarrage | 850 °C ; 850 à 900 pendant 20 s ; 900 à 1 000 pendant 5 s ; abandon automatique au-dessus de 945 °C | [O] p. 40, 335 (2.3.1) |
| Huile | 100 à 135 psi ; minimum 60 (40 pendant 20 s) ; maximum 135 (175 pendant 20 s) ; 60 à 100 psi seulement en secours, à 45 % de couple au plus ; 0 à 104 °C, 110 °C pendant 10 min ; 0 °C au moins pour décoller | [O] p. 41 (2.3.2) |
| Ralenti sol | Ng ≈ 58,5 % en atmosphère standard au niveau de la mer ; 55 à 63 % selon les conditions | [O] p. 336 (4.4.27) |
| Deux ralentis | deux ralentis : en vol, Ng et pas d'hélice propres au ralenti vol ; au sol, Ng réduit ; le passage se fait au toucher des roues. Valeurs de Ng, de couple et de régime d'hélice au ralenti vol non publiées | [O] p. 369, 745, 746 (7.6.8) |
| Roulage | le ralenti sol ne suffit pas pour rouler : il faut un peu de puissance | [O] p. 347 (4.4.38) |
| Manette | réponse linéaire en vol ; non linéaire au sol, plus fine près du ralenti | [O] p. 745 (7.6.8) |
| Régulation | le FADEC tient le couple au régime de référence de l'hélice ; il tient Ng au ralenti, pendant les accélérations et décélérations, en inversion et en mode dégradé | [O] p. 741 (7.6.4) |
| Mode dégradé | manette : pas plus vite que 10 s entre ralenti et maximum | [O] p. 115 (3.3.8) |
| Secours | en cas de dépassement de couple ou de panne, hélice à 2 000 tr/min et couple disponible limité à environ 96 % | [O] p. 198, 745 (3A.3.9) |
| Démarreur | 80 s au plus en automatique, 30 s en ventilation manuelle ; attendre 1, 5 puis 30 min entre les essais | [O] p. 44 (2.4.1) |
| Séparateur | volets d'entrée d'air : environ 40 s de course ; le couple disponible peut baisser | [O] p. 350, 760 (7.6.23) |
| Avant l'arrêt | refroidissement 2 min au ralenti (Ng jamais au-dessus de 70 %, sans inversion) | [O] p. 374 (4.4.65) |
| Masse et taille | sec 241,8 kg ; longueur 1 726,8 mm ; diamètre 481,8 mm | [O] TCDS IM.E.008 p. 7 |

Couple à 100 % : 3 309 N·m sur l'arbre d'hélice [E] (667 kW à 1 925 tr/min).

Temps d'accélération : non publié pour le PT6E-66XT. Repères : 3,0 à 3,9 s de 0 à 100 % sur le PT6A-64 (section 19) ; règlement, 5 s au plus du ralenti vol à 95 % [O] 14 CFR 33.73.

## 13. Hélice

| Donnée | Valeur | Source |
|---|---|---|
| Modèle | Hartzell 5D31-NK366B1 / 86DB01B, 5 pales, diamètre 91 in (2,311 m), sens horaire vue du pilote | [O] p. 14 (1.3.1) |
| Sens | sens horaire, vue dans le sens du vol | [O] TCDS A.010 p. 15 |
| Calages | petit pas 19,5° ; drapeau 86,1° ; inversion -9,3° (à 30 in du centre) | [O] p. 14 (1.3.1) |
| Régime | 1 925 tr/min, -20/+30 tr/min | [O] p. 40 (2.3.1) |
| Couleurs | blanc < 1 905 ; vert 1 905 à 1 955 ; blanc jusqu'à 2 030 ; jaune 2 030 à 2 100 (moins de 20 s) ; rouge à partir de 2 100 tr/min | [O] p. 71 (2.8.4) |
| Loi de pas | en vol, régime constant ; au sol ou en descente, si la puissance ne suffit pas, le calage suit la position de la manette ; la pression d'huile pousse vers le petit pas, les masselottes vers le drapeau | [O] p. 762 (7.6.25) |
| Inversion | gâchette levée et manette en arrière ; le FADEC limite la puissance et le régime à 1 900 tr/min ; permise dès le toucher, pas au-dessous de 40 KIAS | [O] p. 369, 746, 763 (7.6.9) |
| Drapeau | hélice en drapeau au démarrage jusqu'à la pression d'huile ; drapeau commandé au sol par GND FEATHER (au sol et manette au ralenti depuis 5 s) ; drapeau automatique à l'arrêt en vol | [O] p. 763-765 (7.6.26) |
| Garde au sol | 0,207 m, 8,15 in au minimum | [O] p. 12 (1.2.1) |

## 14. Démarrage normal

Avant : frein de parc serré, train DN, volets UP, réservoir le plus plein, batterie au-dessus de 24,5 V (ou groupe à 28 V ± 0,5) [O] p. 330, 332 (4.4.21).

1. SOURCE sur BATT (ou GPU) ; tension au-dessus de 24,5 V ; GENERATOR sur MAIN. [O] p. 330 (4.4.21)
2. TEST (voyants, son, vibreur) ; DE-ICE SYSTEM AUTO ; INERT SEP OFF ; BLEED OFF ; GND FEATHER OFF ; FUEL SEL sur MAN. [O] p. 331 (4.4.22)
3. Réservoir le plus plein ; volets UP ; frein de parc serré (appuyer sur les pédales, puis tourner le bouton à droite). [O] p. 332 (4.4.23)
4. STROBE ON ; DISPLAY BACKUP ; THROTTLE IDLE ; IGNITION AUTO ; ENGINE MODE RUN ; AUX BP AUTO (AUX BP ON s'affiche, FUEL PRESS s'éteint) ; dégager l'hélice. [O] p. 334 (4.4.25)
5. STARTER ON pendant 2 s puis relâcher : la suite est automatique. [O] p. 334 (4.4.25)
6. À Ng > 8 % : allumage, puis carburant ; surveiller ITT, Ng, huile. [O] p. 335 (4.4.26)
7. À Ng > 45 % : démarreur et pompe auxiliaire coupés ; à Ng > 55 % : allumage coupé. [O] p. 336 (4.4.27)
8. Ralenti sol établi, Ng ≈ 58,5 % ; garder THROTTLE IDLE pendant 2 minutes. [O] p. 336, 341 (4.4.27)
9. FUEL SEL AUTO ; AP/TRIMS ON ; essai de génératrice ; puis INERT SEP ON, essai des gouvernes et des compensateurs avant de rouler. [O] p. 341, 344, 345 (4.4.32)

Abandon : automatique si pas d'allumage 13 s après l'injection, si Ng ne monte pas ou si ITT dépasse 945 °C ; par le pilote (STARTER ABORT 2 s) si ITT dépasse 850 °C ; ventilation automatique de 30 s [O] p. 335 (4.4.26).

Arrêt : frein de parc ; ralenti 2 min ; ENGINE MODE OFF ; éventuelle ventilation de 15 s ; sélecteur de réservoir OFF ; INERT SEP OFF ; AUX BP OFF ; GENERATOR OFF ; SOURCE OFF [O] p. 375-376 (4.4.66).

## 15. Volets et gouvernes

| Donnée | Valeur | Source |
|---|---|---|
| Volets | UP 0° ; TO 10° ; LDG 34° | [O] p. 612 (7.2.5) |
| Mécanisme | volets à fente de grande envergure, un seul point de rotation, vérins à vis, un moteur électrique ; arrêt automatique en cas de dissymétrie | [O] p. 612 (7.2.5) |
| Vitesses | TO au-dessous de 178 ; LDG au-dessous de 122 KIAS | [O] p. 367-368 (4.4.58) |
| Temps de course | non publié. Le manuel dit seulement que la course est lente (page 405 du PDF, 4.5) ; aucune durée dans les manuels TBM 700, 850 et 900 non plus | [O] |
| Remarque | course lente, sans effet notable sur l'atterrissage si on rentre les volets après le toucher | [O] p. 405 (4.5.26) |

| Donnée | Valeur | Source |
|---|---|---|
| Profondeur | 30° ±1,5 vers le haut ; 10° ±1 vers le bas | [O] TCDS A.010 p. 18 |
| Tab de profondeur | profondeur à 0° : 15° ±1 à cabrer ; 20° ±1 à piquer. Le tab est aussi un anti-tab automatique, rapport d'environ 0,3 (manuel, page 701) | [O] TCDS A.010 p. 18 |
| Ailerons | 15° ±1 vers le haut ; 20° ±1 vers le bas | [O] TCDS A.010 p. 18 |
| Spoilers | 58° +2/-3 vers le haut. La fiche ajoute « Down 20.5° +1/-5 », dont le sens n'est pas clair : le manuel dit que le spoiler reste dans le profil quand l'aileron s'abaisse (page 692) | [O] TCDS A.010 p. 18 |
| Tab d'aileron | ±14° ±1, sur l'aileron gauche, électrique | [O] TCDS A.010 p. 18 |
| Direction | 26° ±1 virage à gauche ; 35° ±1,5 virage à droite | [O] TCDS A.010 p. 19 |
| Tab de direction | 13,5° ±1 à gauche ; 9,5° ±1 à droite | [O] TCDS A.010 p. 19 |
| Liaison roulis-lacet | ressort entre direction et gauchissement : le volant bouge en roulis avec les pédales, et inversement | [O] p. 347, 692 (7.4.1) |
| Spoiler et aileron | le spoiler monte avec l'aileron levé, reste dans le profil quand l'aileron s'abaisse | [O] p. 692 (7.4.1) |
| Efforts de profondeur | anti-tab automatique de profondeur, rapport d'environ 0,3 ; ressort qui pousse à piquer pour la stabilité statique | [O] p. 701 (7.4.10) |
| Compensateur de profondeur | réglage de décollage dans la plage verte graduée de 12 à 37 % ; volant manuel à gauche du pupitre plus rapide que l'électrique | [O] p. 345, 373, 701 (4.4.36) |
| Compensateurs au décollage | profondeur selon le centrage, lacet dans la plage verte, roulis au neutre | [O] p. 345, 348, 349 (4.4.36) |

## 16. Train, freins, virage au sol

| Donnée | Valeur | Source |
|---|---|---|
| Commande | électro-hydraulique ; secours par pompe à main ; trappes entraînées par le train et maintenues ouvertes train sorti | [O] p. 722 (7.5.1) |
| Sens de rentrée | les jambes principales se replient vers l'axe de l'avion | [O] p. 722 (7.5.1) |
| Temps de manœuvre | non publié. Texte entier du manuel parcouru ; rien non plus dans les manuels TBM 700, 850 et 900 | [O] |
| Vitesses | sortie au-dessous de 178, rentrée au-dessous de 150, secours au-dessous de 150 KIAS | [O] p. 211, 353, 366 (4.4.57) |
| Voyants | trois verts (sorti verrouillé), rouge GEAR UNSAFE, ambre clignotant dans le levier tant que la pompe tourne ; les verts peuvent clignoter inégalement pendant la manœuvre | [O] p. 353, 723 (7.5.2) |
| Alarme | « Landing gear » au-dessus de 800 ft sol, « Check gear » au-dessous, si manette près du ralenti ou volets près de LDG train non verrouillé | [O] p. 727 (7.5.6) |
| Secours | jusqu'à 110 coups de pompe ; montée dégradée de 50 % train sorti | [O] p. 211 (3A.7.6) |
| Braquage de la roue avant | 20° pédales à fond ; 28° avec freinage dissymétrique. La figure 7.5.3 (page 731) porte 19° pour les pédales seules | [O] p. 730 (7.5.9) |
| Liaison | tige à ressort depuis les pédales, amortisseur de shimmy, roue débrayée train rentré | [O] p. 722 (7.5.1) |
| Virage sans frein | diamètre 24,00 m ; rayon au bout d'aile 12,00, à la roue avant 7,88, à la roue intérieure 4,00 m | [O] p. 731 (7.5.10) |
| Virage avec frein | diamètre 20,50 m ; rayon au bout d'aile 10,25, à la roue avant 6,13, à la roue intérieure 2,55 m | [O] p. 732 (7.5.11) |
| Freins | à disques, hydrauliques, sur les roues principales, pédales aux deux places ; à fond, les roues peuvent se bloquer au-dessus de 40 KIAS. Aucune vitesse maximale de freinage n'est publiée | [O] p. 369, 733 (7.5.12) |
| Frein de parc | serrer : appuyer sur les freins au pied puis bouton sur ON ; sans pression aux pédales, les roues ne sont pas freinées ; desserrer : appuyer puis bouton sur OFF | [O] p. 733 (7.5.12) |
| Pneus | avant 5.00-5 10 PR, 98 psi (6,7 bar) ; principaux 18x5.5 10 PR, 135 psi (9,32 bar) (à 21 °C) | [O] p. 910 (8.7.7) |
| Amortisseurs | avant 87 psi ; principaux 160 psi (azote) | [O] p. 910 (8.7.7) |
| Assiette au sol | 2 degrés à cabrer (affichés), centrage moyen | [O] p. 352 (4.4.43) |
| Neige ou glace | 5 KIAS au plus (roulage sur neige ou glace) | [O] p. 388 (4.5.9) |

## 17. Vent de travers

| Donnée | Valeur | Source |
|---|---|---|
| Démontré | 20 kt. Cas le plus dur : décollage, vent de gauche, piste mouillée, centrage arrière | [O] p. 405 (4.5.26) |
| Majoration | en kt, la plus grande de (vent de face - 10)/2 et de l'amplitude des rafales | [O] p. 404 (4.5.25) |
| Technique | volets LDG et non TO (arrondi allongé) ; approche en crabe, puis glissade aile basse au moment de l'arrondi ; glissade de 30 s au plus | [O] p. 404 (4.5.25) |
| Au sol | ne pas pousser sur la profondeur après le toucher ; pas de gauchissement dans le vent au roulage (les spoilers se lèvent) | [O] p. 405 (4.5.26) |

## 18. Procédures d'un vol d'essai

| Phase | À faire | Source |
|---|---|---|
| Roulage | INERT SEP ON ; un peu de puissance pour partir ; essai des freins ; le volant tourne avec les pédales ; éviter l'inversion | [O] p. 344, 347 (4.4.35) |
| Avant l'alignement | compensateurs sur TO, volets TO, gouvernes de butée à butée, INERT SEP selon besoin, VR selon la masse, frein de parc desserré | [O] p. 348-351 (4.4.39) |
| Décollage normal | sur freins, puissance jusqu'au régime d'hélice vert ; lâcher les freins ; manette à fond ; vérifier 100 % ; rotation à VR ; 10° à cabrer ; vario positif : freiner brièvement, train UP au-dessous de 150 KIAS ; volets UP au-dessus de 115 KIAS | [O] p. 352-354 (4.4.43) |
| Décollage court (celui des tableaux) | couple maximal avant de lâcher les freins ; rotation à VR ; 15° au-dessous de 6 579 lb, 12,5° au-dessus | [O] p. 355-356 (4.4.46) |
| Montée | TRQ 100 % au plus ; 124 KIAS, ou 170 KIAS puis M 0,40 ; le FADEC règle seul le couple maximal de montée | [O] p. 358-359 (4.4.49) |
| Palier | le FADEC limite seul le couple au maximum de croisière ; changement de réservoir toutes les 5 min | [O] p. 361 (4.4.52) |
| Descente rapide | ralenti, -10 à -20° d'assiette, VMO en lisse ; si air agité, train DN et volets UP au-dessous de 178 KIAS | [O] p. 137 (3.6.2) |
| Vent arrière ou longue finale | INERT SEP ON ; train DN au-dessous de 178 KIAS, trois vertes ; volets TO au-dessous de 178 KIAS | [O] p. 366-367 (4.4.57) |
| Finale, vers 500 ft | volets LDG au-dessous de 122 KIAS ; 85 KIAS ; amortisseur de lacet coupé avant 200 ft | [O] p. 368 (4.4.59) |
| Atterrissage | réduire doucement (couper net pendant l'arrondi fait tomber l'avion) ; environ 3° à cabrer, roues principales d'abord ; inversion dès le toucher, pas au-dessous de 40 KIAS | [O] p. 369 (4.4.60) |
| Remise de gaz | manette à fond ; 10° à cabrer ; l'avion part en lacet à gauche : pied droit ; volets TO dès 10° atteints si 85 KIAS et 100 % ; train UP à 90 KIAS et vario positif ; volets UP à 115 KIAS | [O] p. 370 (4.4.61) |
| Posé-décollé | volets TO, compensateur dans le vert (volant manuel, plus rapide), attendre que les volets soient sur TO avant de mettre la puissance | [O] p. 372-373 (4.4.63) |

Couples utiles en vol manuel [E], à 1 000 ft et 6 579 lb : palier lisse 120 KIAS 25 %, 150 KIAS 33 %, 170 KIAS 43 % ; vent arrière train sorti et volets TO à 120 KIAS environ 40 à 50 % ; palier train et volets LDG à 90 KIAS environ 41 % ; plan de 3° à 85 KIAS environ 24 %. Le manuel recoupe 120 KIAS (p. 564) ; la presse recoupe 150 et 170 KIAS et le plan de descente ; les deux autres ne sont recoupés par rien.

Effets sur le compensateur. Le manuel ne chiffre aucune variation de compensateur avec les volets, le train ou la puissance. Ce qu'on sait : remise de gaz, lacet à gauche (p. 370) ; au sol très lent, le couple tourne l'avion à gauche (p. 391) ; train presque sans effet, volets peu d'effet [P] Collins 2006 ; avec les volets LDG et peu de puissance l'avion pique du nez et se compense à cabrer [P] AOPA 2021 et 2022 ; environ 0,4 lb à tirer par nœud au-dessous de la vitesse compensée [O] AAIB p. 13.

## 19. Comportement mesuré et raconté

Rapports officiels, sur TBM 700 (700 ch) :

| Sujet | Résultat | Source |
|---|---|---|
| Reprise du moteur | 85 KIAS, séparateur fermé : 3 s ; 75 KIAS, séparateur fermé : 3,1 s ; 85 KIAS, séparateur ouvert : 3,4 s ; 75 KIAS, séparateur ouvert : 3,9 s (de 0 à 100 %). PT6A-64 du TBM 700 ; sans le petit retard entre la manette et la première hausse de couple ; manette avancée sans brusquerie | [O] AAIB 5/2005 p. 10 |
| Taux de roulis | environ 20 °/s de moyenne, de -30° à +30°, plein débattement, configuration atterrissage, vitesse d'approche, moteur réduit (30 °/s pour le TB 20) | [O] BEA 2013 p. 19 |
| Efforts en roulis | 10 à 14 daN au volant en configuration atterrissage, plein débattement, de -45° à +45°, essais à 150, 100 et 85 kt | [O] BEA 2013 p. 19 |
| Déséquilibre de carburant | 69 USG d'écart entre réservoirs : plein gauchissement nécessaire à 70 KIAS pour garder les ailes horizontales | [O] AAIB 5/2005 p. 9 |
| Décrochages | lisse, 0 % : 70 à 75 KIAS ; train et volets 10° : 67 à 68 ; train et volets 34° (0 et 20 %) : 55 à 60, assiette jusqu'à 11° ; toujours un départ en roulis à gauche, rattrapable ; alarme environ 10 kt avant ; pas de vibration naturelle avant le décrochage. Vols d'essai entre les niveaux 100 et 150, TBM 700 | [O] AAIB 5/2005 p. 9-10 |
| Remises de gaz | depuis 0 ou 20 % de couple, jusqu'à 70 kt : roulis à gauche facile à contrer, plus fort quand la vitesse est plus basse | [O] AAIB 5/2005 p. 9-10 |
| Compensation | un réglage de profondeur en équilibre à 111-114 KIAS en configuration atterrissage (0 à 20 %) demande 11 à 13 lb à tirer à 80 kt. TBM 700, 2 942 kg, centrage 32,5 % ; soit environ 0,4 lb par nœud | [O] AAIB 5/2005 p. 13 |
| Couple de l'hélice | 2 457 N·m à 700 ch, équivalent à environ 80 kg au milieu de l'aile gauche. À 895 ch et 1 925 tr/min le couple est de 3 309 N·m, soit 1,35 fois plus | [O] BEA 2013 p. 12 |
| Perte de contrôle | les pertes de contrôle réunissent une vitesse sous celle du manuel et une application rapide de la puissance, du ralenti aux pleins gaz | [O] BEA 2013 p. 8 |
| Couple en finale | garder au moins 10 % jusqu'à l'atterrissage assuré | [O] AAIB 5/2005 p. 7 |

Essais de presse et pilotes [P] :

| Sujet | Ce qui est rapporté | Source |
|---|---|---|
| Commandes | seuil d'effort d'environ 0,5 kg, jeu 1 à 2 mm, retour au neutre franc, harmonie des axes jugée très bonne | Collins 2006, TBM 850 |
|  | environ 7 kg en profondeur pour 40 kt d'écart à la vitesse compensée (140 à 180 kt, 15 000 ft) | Collins 2006, TBM 850 |
|  | agréable en profondeur, un peu dur en gauchissement | AIN 2006, TBM 850 |
|  | commandes très douces ; les spoilers ne sortent qu'après quelques degrés d'aileron | Flying 2006, TBM 850 |
|  | vif sur les trois axes à 266 KIAS | Gerzanics, TBM 940 |
| Roulis | 90° en environ 2,5 s ; environ 60 °/s établis | Collins 2006, TBM 850 |
|  | plus de 60 à 70 °/s volant à fond | Collins 2014, TBM 900 |
|  | les winglets améliorent le gauchissement à basse vitesse | AOPA 2014, TBM 900 |
| Stabilité | courte période environ 1 s ; phugoïde environ 30 s ; spirale neutre ; roulis hollandais amorti en 2 à 3 cycles | Collins 2006, TBM 850 |
|  | virages serrés à 180 kt jusqu'à environ 3 g : efforts linéaires, pas de vibration | Collins 2006, TBM 850 |
|  | 3,8 g à 180 KIAS à 15 000 ft sans vibration ; roulis hollandais vif et à peine convergent sans amortisseur de lacet, amorti aussitôt avec | Collins 2014, TBM 900 |
|  | glissade jusqu'à 10° au pied à fond, tenue avec environ 10° d'inclinaison ; lacet inverse faible | Collins 2006, TBM 850 |
| Décollage | environ 5 kg au pied droit au début du roulage, écart 1 à 2 m, pédales au neutre à 90 kt ; roulage environ 450 m | Collins 2006, TBM 850 |
|  | pas d'embardée ; rotation à 85 KIAS ; train et volets rentrés vers 110 kt avec très peu de compensateur (l'article annonce 7 à 8 s et environ 500 m : ces deux nombres ne vont pas ensemble (il faudrait plus de 1,2 g)) | Collins 2014, TBM 900 |
|  | un peu de pied droit, efforts légers, 10° à 85 KIAS ; roulage un peu plus de 700 m à 91 KIAS par temps chaud | Gerzanics, TBM 940 |
|  | compensateur de direction sur TO : axe facile à tenir ; à retoucher à chaque changement de puissance, d'assiette ou de vitesse | Flying 2006, TBM 850 |
|  | rotation vers 85 KIAS à quatre à bord ; manette à fond sur freins sans palier | AOPA 2022, TBM 960 |
| Train, volets, puissance | train : aucun effet notable à la rentrée, léger balancement en lacet à la sortie ; volets : petites variations ; puissance : négligeable | Collins 2006, TBM 850 |
| Décrochage | 75 / 70 / 60 kt (lisse, TO, LDG), alarme 5 à 10 kt avant, tangage et vibrations, environ 2 000 ft/min de chute, environ 200 ft perdus, pas d'aile qui tombe ; à 70-80° d'inclinaison et 40 % de couple, départ brutal | Collins 2006, TBM 850 |
|  | à 15 000 ft : lisse 90 (voix), 87 (tonalité), 80 (décrochage) ; LDG 75, 70, 65 KIAS | Collins 2014, TBM 900 |
|  | lisse 78 avec chute d'aile nette mais contrôlable ; train et volets 63, douce ; 77 % de couple et 31° à cabrer : environ 60 KIAS, roulis brusque jusqu'à 30° | George, TBM 900 |
|  | ralenti lisse 78, LDG 61 ; puissance de montée et 25° à cabrer : 61 KIAS | Callies, TBM 900 |
|  | à 10 500 ft : lisse, frémissement puis piqué ailes horizontales ; TO et LDG, aile gauche, facile à arrêter | Gerzanics, TBM 940 |
| Montée | 124 KIAS : 2 200 ft/min au début ; 20 000 ft en 10 min 30 s, 30 000 en 17 min 15 s, 31 000 en 18 min | Collins 2014, TBM 900 |
|  | depuis 1 260 ft : niveau 70 en 3 min, 100 en 4 min 30 s, 200 en 9 min 15 s, 310 en 15 min 45 s | Callies, TBM 900 |
|  | 170 KIAS puis M 0,40 : niveau 310 en 20 min avec paliers et temps chaud | George, TBM 900 |
| Palier | niveau 280, ISA+9 : 311 KTAS, 193 KIAS, 90 %, 62 USG/h ; niveau 310, ISA+8 : 316 KTAS, 56 USG/h | AOPA 2022, TBM 960 |
|  | niveau 310, 6 940 lb, ISA-1 : 325 KTAS, 400 lb/h (TBM 900) | George, TBM 900 |
|  | niveau 310 : 91 % 325 KTAS 58,3 USG/h ; 85 % 316 et 56 ; 50 % 260 et 38 (TBM 900) | Callies, TBM 900 |
| Approche | profil SimCom : 35 % donne environ 150 KIAS ; train à deux points, volets TO à un point au-dessus du plan ; sur le plan 22 %, volets LDG, 85 KIAS (-5/+10), avion compensé ; au moins 10 % à 50 ft (100 % = 850 ch : multiplier par 0,95 pour le TBM 960) | AOPA 2021 |
|  | 45 % : palier à 170 KIAS ; 20 à 25 % sur le plan de descente | Collins 2014, TBM 900 |
|  | 25 %, train et volets LDG, 85 kt très stable ; nez bas en courte finale ; arrondi dans les 20 derniers pieds | AOPA 2014, TBM 900 |
|  | 18 % constants donnent 85 à 90 KIAS en finale | Callies, TBM 900 |
|  | 30 % à 90 kt avec train et volets LDG ; vent arrière 1 000 ft à 120 kt ; finale sans volets 100 kt | Collins 2006, TBM 850 |
|  | environ 85 kt, avion à compenser contre une tendance à piquer ; environ 10 % jusqu'au toucher | AOPA 2022, TBM 960 |
| Arrondi et toucher | puissance au-dessus du ralenti vol ou vitesse excessive : l'avion flotte ; arrondi trop vif : la portance tombe vite | AOPA 2012, TBM 850 |
|  | ne flotte pas à 90 kt ou moins | Plane & Pilot, TBM 900 |
|  | nez très bas en approche : tendance à arrondir trop haut ; réponse de la puissance linéaire jusqu'au toucher | Flying 2006, TBM 850 |
|  | toucher idéal 4 à 7° à cabrer, jamais au-dessous de 3° (hélice à environ 2°) | AOPA 2021 |
|  | toucher vers 75 kt, inversion, freins vers 40 kt, arrêt en 350 m au plus | Collins 2006, TBM 850 |
|  | jambes droites et raides : atterrissages secs si l'arrondi est insuffisant | AOPA 2022, TBM 960 |
| Basse vitesse | au-dessous d'environ 85 kt, plein gaz depuis le ralenti : roulis à gauche difficile à tenir ; garder au moins 20 % jusqu'à 500 ft, et avancer d'abord à 80 % | Sliwa |
| Panne simulée | plané 110 kt lisse, puis 105 kt train sorti et volets TO | Collins 2006, TBM 850 |
|  | hélice en drapeau simulée par environ 7 % de couple ; plané à 120 KIAS | Gerzanics, TBM 940 |
| Descente rapide | 266 KIAS, environ 7 000 ft/min | Collins 2006, TBM 850 |
|  | 70° d'inclinaison puis 15 à 20° à piquer, de 31 000 à 15 000 ft en 2 min 12 s | Collins 2014, TBM 900 |

## 20. Règlement et tolérances

| Donnée | Valeur | Source |
|---|---|---|
| Approche | VREF au moins 1,3 VS0. 1,3 x 65 KCAS = 84,5 : le manuel donne 85 | [O] 14 CFR 23 p. 25 |
| Efforts maximaux | volant à deux mains : profondeur 75 lb, roulis 50 ; à une main 50 et 25 ; pédales 150 ; effort prolongé 10, 5 et 20 lb | [O] 14 CFR 23 p. 27 |
| Effort par g | au moins le plus grand de W/100 et 20 lb pour atteindre le facteur de charge limite (au volant), sans devoir dépasser 50 lb | [O] 14 CFR 23 p. 30 |
| Roulis, décollage | de 30° à 30° opposés en (W + 500)/1 300 s : 5,45 s à 6 579 lb ; 6,07 s à 7 394 lb ; 6,24 s à 7 615 lb | [O] 14 CFR 23 p. 30 |
| Roulis, approche | de 30° à 30° opposés en (W + 2 800)/2 200 s : 4,11 s à 6 250 lb ; 4,26 s à 6 579 lb ; 4,50 s à 7 110 lb | [O] 14 CFR 23 p. 30 |
| Oscillations | courte période fortement amortie ; roulis hollandais ramené au dixième en 7 cycles au plus (amortissement d'au moins 0,052) | [O] 14 CFR 23 p. 33 |
| Alarme | au moins 5 kt avant le décrochage | [O] 14 CFR 23 p. 35 |
| Vent de travers | au moins 0,2 VS0 | [O] 14 CFR 23 p. 36 |
| Reprise du moteur | du ralenti vol à 95 % de la puissance de décollage en 5 s au plus, manette avancée en 1 s au plus. L'édition du règlement applicable au moteur n'a pas été vérifiée | [O] 14 CFR 33.73 |

Plages officielles d'un petit monomoteur à turbine générique, pour les entraîneurs de vol [O] 14 CFR 60 app. B, tableau B2D, p. 33-35 (ce ne sont pas des mesures du TBM) :

| Essai | Plage |
|---|---|
| Ralenti vers décollage ; décollage vers ralenti | 4 à 8 s ; 3 à 7 s |
| Réduction au ralenti, avion compensé | de 8 lb à pousser à 8 lb à tirer |
| Pleine puissance, avion compensé | 12 à 22 lb à pousser |
| Volets sortis à mi-course | 5 à 15 lb à tirer |
| Train sorti | 2 à 12 lb à tirer |
| Longue oscillation | période 30 à 60 s |
| Roulis au tiers du débattement | 4 à 25 °/s |
| Spirale | inclinaison inchangée à ±5° après 20 s |
| Quart du débattement de direction | 3 à 6 °/s de lacet |
| Roulis hollandais, sans amortisseur | période 2 à 5 s, amorti en 1/2 à 3 cycles |
| Moitié du débattement de direction | 4 à 10° de dérapage avec 2 à 10° d'inclinaison et 2 à 10° d'aileron |

## 21. Valeurs déduites [E]

Rien ici n'est publié par le constructeur : ce sont des valeurs identifiées sur les tableaux du manuel, à prendre comme point de départ et à recaler sur les points de contrôle.

| Grandeur | Valeur | Étendue ou méthode |
|---|---|---|
| CD0 (lisse) | 0,024 | 0,0239 à 0,0244 |
| k dans CD = CD0 + k CL² | 0,048 | facteur d'Oswald 0,81 (0,75 à 0,88) |
| Traînée ajoutée, volets TO | 0,0112 | ± 0,0013 |
| Traînée ajoutée, train et volets LDG | 0,0885 | ± 0,0024 |
| dont train seul | 0,035 | 0,020 à 0,055 : seul repère, « montée dégradée de 50 % » train sorti |
| Hélice en drapeau | 0,003 | 0,0016 à 0,0036, pour retrouver la finesse de 13,7 |
| CL maximal UP / TO / LDG | 1,68 / 1,89 / 2,64 | des vitesses de décrochage KCAS, 18,00 m² |
| Rendement d'hélice en croisière | 0,84 à 0,85 | NASA CR-165768 : environ 0,85 |
| Rendement en montée | 0,81 à 0,82 à 170 KIAS ; 0,76 à 124 KIAS | ajustement sur les tableaux de montée |
| Pente de portance, avion | 5,62 par radian (0,098 par degré) | géométrie ; PC-9/A 0,085, Beech 99 0,096 par degré |
| Finesse maximale, hélice neutre | 14,7 | pour CL 0,71 |

Contrôle de la polaire : 40 taux de montée du manuel retrouvés à 14 ft/min près en moyenne (87 au plus) ; 68 vitesses maximales à 0,5 kt près en moyenne (4,5 au plus). Presse : 35 % à 150 KIAS et 22 % sur le plan de descente (SimCom), 45 % à 170 KIAS (Collins), 25 % sur le plan (AOPA) : multipliés par 0,95 ils donnent 33, 21, 43 et 24 % ; le calcul donne 33, 24 à 26, 43 et 24 à 26 %.

Traction de l'hélice à 100 % de couple (N) :

| KTAS | 60 | 80 | 100 | 125 | 150 | 175 | 200 | 250 | 300 |
|---|---|---|---|---|---|---|---|---|---|
| niveau mer | 11 235 | 10 051 | 8 980 | 7 816 | 6 844 | 6 043 | 5 384 | 4 382 | 3 668 |
| 10 000 ft | 10 498 | 9 503 | 8 585 | 7 563 | 6 687 | 5 947 | 5 327 | 4 367 | 3 673 |
| 20 000 ft | 9 715 | 8 896 | 8 127 | 7 251 | 6 479 | 5 811 | 5 239 | 4 333 | 3 664 |
| 28 000 ft | 9 062 | 8 371 | 7 715 | 6 955 | 6 272 | 5 668 | 5 141 | 4 288 | 3 646 |

Au-dessous d'environ 100 KTAS la loi est extrapolée : les distances de décollage du manuel demandent une accélération plus faible que celle de cette traction.

Couple nécessaire en palier lisse à 6 579 lb (% TRQ) :

| KIAS | 100 | 110 | 120 | 130 | 140 | 150 | 160 | 170 | 180 | 190 | 200 | 210 | 220 | 230 | 240 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| niveau mer | 21 | 22 | 23 | 26 | 29 | 33 | 37 | 42 | 48 | 55 | 62 | 70 | 79 | 89 | 100 |
| 1 000 ft | 21 | 22 | 24 | 26 | 29 | 33 | 37 | 43 | 48 | 55 | 63 | 71 | 80 | 90 | 101 |
| 5 000 ft | 22 | 23 | 25 | 28 | 31 | 35 | 40 | 45 | 51 | 58 | 66 | 75 | 85 | 95 | - |
| 10 000 ft | 24 | 25 | 27 | 30 | 33 | 37 | 42 | 48 | 55 | 62 | 71 | 80 | 90 | 101 | - |
| 20 000 ft | 28 | 29 | 31 | 34 | 38 | 43 | 49 | 55 | 63 | 72 | 82 | 92 | 103 | - | - |
| 28 000 ft | 32 | 33 | 36 | 39 | 44 | 49 | 55 | 63 | 71 | 81 | 91 | - | - | - | - |

Palier volets et train sortis, 1 000 ft, 6 579 lb (% TRQ ; entre parenthèses, fourchette due à la traînée du train) :

- volets TO, train rentré : 100 KIAS 25 ; 110 KIAS 26 ; 120 KIAS 29 ; 140 KIAS 37 ; 160 KIAS 50
- volets TO, train sorti : 100 KIAS 36 (31-42) ; 110 KIAS 41 (34-49) ; 120 KIAS 47 (39-58) ; 140 KIAS 66 (53-83) ; 160 KIAS 93 (74-118)
- volets LDG, train sorti : 85 KIAS 39 ; 90 KIAS 41 ; 95 KIAS 44 ; 100 KIAS 47 ; 110 KIAS 56 ; 120 KIAS 67
- volets UP, train sorti : 120 KIAS 43 (34-54) ; 140 KIAS 59 (46-77) ; 160 KIAS 81 (62-107) ; 178 KIAS 107 (81-143)

Inerties (kg·m² ; entre parenthèses, slug·ft²). Les inerties officielles du TBM ne sont pas publiées ; le remplissage des ailes en dièdre fait varier Ixx du simple au triple.

| Cas | Roulis Ixx | Tangage Iyy | Lacet Izz |
|---|---|---|---|
| À vide, 2 170 kg | 5 000 (3 720) | 10 200 (7 510) | 14 300 (10 550) |
| essai 2 984 kg (6 579 lb) : 444 kg de carburant, 370 kg d'occupants et bagages | 7 200 (5 340) | 10 800 (7 980) | 17 000 (12 520) |
| masse maximale 3 354 kg (7 394 lb) : 789 kg de carburant, 395 kg de charge | 12 100 (8 900) | 10 900 (8 040) | 21 600 (15 930) |
| masse maximale 3 454 kg (7 615 lb) : 889 kg de carburant, 395 kg de charge | 14 300 (10 550) | 10 900 (8 050) | 23 700 (17 490) |

Bornes à vide : Ixx 4 000 à 6 200 ; Iyy 8 600 à 11 500. Méthode : rayons de giration du PC-9/A et addition des masses d'équipement officielles du TBM 900.

| Rayons de giration (m) | kx | ky | kz | Source |
|---|---|---|---|---|
| PC-9/A sans carburant | 1,16 | 1,88 | 2,13 | [O] DSTO-TR-0479 (DTIC ADA387483) page 54 du PDF |
| PC-9/A avec 400 kg de carburant | 1,48 | 1,71 | 2,2 | [O] même document, mêmes formules |
| Beech 99, plein complet | 2,05 | 2,43 | 3,1 | [O] NASA TM-72863 pages 17-18 du PDF |
| Navion | 1,07 | 1,81 | 1,96 | [O] NASA CR-96008 page 106 du PDF |

Dérivées, par radian [E] pour le TBM, [O] pour les autres :

| Dérivée | TBM 960 [E] | PC-9/A | Beech 99 | Navion |
|---|---|---|---|---|
| CL alpha | 5,62 | 4,89 | 5,5 | 4,44 |
| Cm alpha | -1,24 à 28 % (-0,9 à -1,57) | -0,374 | -1,66 | -0,683 |
| Cm q | -33 | -15,3 | -43 | -9,96 |
| Cm profondeur | -2,5 | -1,11 | -1,95 | - |
| Cl p | -0,51 | -0,475 | -0,515 | -0,41 |
| Cl bêta | non estimé | -0,08 | -0,132 | -0,074 |
| Cn bêta | 0,122 | 0,083 | 0,08 | 0,0701 |
| Cn r | -0,18 | -0,211 | -0,2 | -0,125 |
| Cn direction | -0,106 | -0,109 | -0,08 | -0,0717 |

Les Cmq du Navion et du PC-9/A sont ceux des documents, avec leurs propres conventions. Point neutre du TBM estimé entre 44 et 56 % de corde.

Roulis, volant à fond [E] : Cl 0,035 (0,027 à 0,045, déduit de l'essai de déséquilibre de l'AAIB), pb/2V 0,069.

| Cas | Taux établi | Constante de temps | 60° en |
|---|---|---|---|
| approche, volets LDG, 85 KIAS, 500 ft | 26 °/s | 0,37 s | 2,6 s |
| montée, 124 KIAS, 3 000 ft | 42 °/s | 0,25 s | 1,7 s |
| palier, 170 KIAS, 10 000 ft | 64 °/s | 0,2 s | 1,1 s |
| palier, 180 KIAS, 15 000 ft | 73 °/s | 0,21 s | 1 s |
| palier, 230 KIAS, 10 000 ft | 86 °/s | 0,15 s | 0,9 s |

| Oscillations [E] | Courte période | Phugoïde | Roulis hollandais |
|---|---|---|---|
| 180 KIAS, 15 000 ft | 4,6 rad/s, amortissement 0,57 | 54 s | 2,1 s, amortissement 0,15 |
| 124 KIAS, 5 000 ft | 3,3 rad/s, amortissement 0,65 | 32 s | 3,1 s, amortissement 0,17 |
| 85 KIAS, 1 000 ft | 2,2 rad/s, amortissement 0,67 | 20 s | 4,7 s, amortissement 0,18 |

Commandes bloquées ; l'essai de presse donne environ 30 s de phugoïde à 15 000 ft, plus court que les 54 s calculées.

## 22. Contradictions relevées

- Le manuel donne 98/95/92/88 % aux niveaux 280 à 310 dans les tableaux de couple (pages 462 à 465) et 98/94/91/87 % dans le tableau de croisière maximale (page 505).
- Le tableau 5.11.56 (page 558) porte en note ISA-5 alors qu'il est titré ISA.
- Deux températures mal imprimées dans les tableaux de croisière, transcrites telles quelles : -1 °C à 10 000 ft page 527 (sûrement +1), -22 °C à 24 000 ft page 529 (sûrement -12).
- Braquage de la roue avant : environ 20° dans le texte (page 730), 19° sur la figure (page 731).
- Assiette au sol : +2° dans le manuel (page 352), 1,7° à cabrer selon AOPA 2021, 1° à piquer selon AOPA 2022.
- Puissance : 895 ch dans le manuel et la fiche moteur ; AOPA 2022 écrit 850 ch pour le TBM 960.
- Décollage du TBM 900 selon Collins 2014 : 7 à 8 s et 500 m ne sont pas compatibles entre eux.
- Phugoïde : environ 30 s mesurée (Collins 2006), 54 s calculée à 180 KIAS.
- Tableaux RCR et LRCR : voir la section 9.

## 23. Ce que je n'ai pas trouvé ou pas vérifié

- Temps de sortie et de rentrée du train : absent des manuels TBM 700, 850, 900 et 960.
- Temps de course des volets : absent des mêmes manuels ; le 960 dit seulement « lente ».
- Temps d'accélération du PT6E-66XT : absent ; seuls repères, 3,0 à 3,9 s mesurés sur le PT6A-64 et la limite réglementaire de 5 s.
- Ng, couple et régime d'hélice au ralenti vol, régime d'hélice au ralenti sol, puissance maximale en inversion : absents.
- Variations de compensateur avec les volets, le train et la puissance : aucune valeur dans le manuel ; seulement la presse et des plages génériques.
- Moments d'inertie, dérivées aérodynamiques et traînée du TBM : aucune publication trouvée ; valeurs estimées ici.
- Traînée du train seul : fourchette large (0,020 à 0,055).
- Finesse en plané : lue sur une figure, sans masse indiquée.
- Vitesse maximale de freinage : le manuel ne donne qu'un risque de blocage au-dessus de 40 KIAS.
- Fiche EASA : la ligne « spoiler, Down 20.5° » n'est pas expliquée.
- Amendement exact du Part 23 et du Part 33 applicable au TBM 960 : non vérifié.
- Masses et bras d'équipement : ceux du TBM 900 (moteur PT6A-66D, 226 kg), pas du TBM 960.

Contrôles faits : 483 extraits recherchés par programme dans le texte des pages citées, 0 absent. 85 tableaux du manuel extraits par coordonnées ; un second programme (scripts/controle_final.py) retrouve leurs 13 904 valeurs dans le texte de la page citée, 8 cases étant vides dans le manuel ; 3 804 couples KIAS/KTAS de croisière recalculés (écart moyen 0,04 kt, maximal 1,3 kt) ; 40 pages entières et quelques lignes de 4 autres comparées à l'image, sans écart ; les tableaux des autres pages n'ont été contrôlés que par ces programmes.

## 24. Sources

- EASA, fiche de navigabilité TCDS A.010 (TBM 700), édition 22 du 24 avril 2026 : https://www.easa.europa.eu/en/downloads/16508/en
- EASA, fiche de navigabilité moteur TCDS IM.E.008 (série PT6A-67, PT6E-66XT), édition 06 du 18 février 2022 : copie locale : H:/TBM 980/TBM 960/TBM projet tempo/refs/tcds/im_e_008.pdf
- Manuel du pilote TBM 700 A/B : https://www.caijets.com/wp-content/uploads/2022/01/TBM700A-BHandbook.pdf
- Pilot's Information Manual TBM 850 : https://www.flythetbm.com/pims/pim_850.pdf
- Pilot's Information Manual TBM 900 : https://www.tbm.aero/documents/file/30
- BEA, étude « Pertes de contrôle en approche sur monoturbopropulseur rapide », janvier 2013 : https://bea.aero/fileadmin/uploads/tx_scalaetudessecurite/pertes.de.controle.sur.monoturbopropulseur.rapide_02.pdf
- AAIB Bulletin 5/2005, TBM 700 N30LT : https://assets.publishing.service.gov.uk/media/5422ecdd40f0b6134200012d/N30LT_5-05.pdf
- 14 CFR Part 23, édition du 1er janvier 2011 : https://www.govinfo.gov/content/pkg/CFR-2011-title14-vol1/pdf/CFR-2011-title14-vol1-part23.pdf
- 14 CFR Part 60, appendice B (simulateurs d'avion), édition du 1er janvier 2014 : https://www.govinfo.gov/content/pkg/CFR-2014-title14-vol2/pdf/CFR-2014-title14-vol2-part60-appB.pdf
- M. Gerzanics, essai du TBM 940 : https://tbm.aero/documents/file/52
- P. Collins, Flight International, essai du TBM 900 (2014) : https://www.tbm.aero/documents/file/71
- J. Callies, Flyer, essai du TBM 900 : https://www.tbm.aero/documents/file/79
- F. George, Aviation Week, essai du TBM 900 : https://tbm.aero/documents/file/81
- Flying, juin 2006, TBM 850 : https://www.tbm.aero/documents/file/104
- AOPA Pilot, juin 2006, TBM 850 : https://www.tbm.aero/documents/file/105
- P. Collins, Flight International, essai du TBM 850 (2006) : https://flightglobal.com/flight-test-eads-tbm850-propelled-to-success/68323.article
- AOPA Pilot, juin 2022, TBM 960 : https://www.aopa.org/news-and-media/all-news/2022/june/pilot/tbm-960-takes-off
- AOPA Pilot, janvier 2021, technique de pilotage du TBM (profil SimCom) : https://www.aopa.org/news-and-media/all-news/2021/january/pilot/turbine-pilot-tbm-technique
- AOPA Pilot, avril 2014, TBM 900 : https://www.aopa.org/news-and-media/all-news/2014/april/pilot/1404p_t_tbm
- AOPA Pilot, janvier 2012, TBM 850 : https://www.aopa.org/news-and-media/all-news/2012/january/pilot/daher-socata-tbm-850-top-of-the-line-t-prop
- Plane & Pilot, TBM 900 : https://planeandpilotmag.com/?p=14151
- S. Sliwa, notes de pilote de TBM : https://www.sliwa.com/?p=941
- AIN, 28 novembre 2006, un pilote d'Airbus essaie le TBM 850 : https://ainonline.com/aviation-news/business-aviation/2006-11-28/airbus-pilot-tests-tbm-850
- Aviation Week, « Torque-Induced Stall », 3e partie : https://aviationweek.com/business-aviation/safety-ops-regulation/tbm-700-experiences-torque-induced-stall-part-3
- DSTO-TR-0479 (DTIC ADA387483), Pilatus PC-9/A : https://archive.org/download/DTIC_ADA387483/DTIC_ADA387483.pdf
- NASA TM-72863, Beech 99 : https://ntrs.nasa.gov/citations/19790011963
- NASA CR-96008, Navion : https://jsbsim.sourceforge.net/NASA_CR-96008.pdf
- NASA CR-165768, avion d'affaires à une turbine PT6A : https://ntrs.nasa.gov/citations/19810022642
- 14 CFR 33.73 : https://www.law.cornell.edu/cfr/text/14/33.73
- Daher, Pilot's Information Manual TBM 960, édition 0 révision 04 : https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf

---

## 25 points de contrôle

Atmosphère standard, vent nul, pilote automatique, autopoussée et amortisseur de lacet coupés, séparateur fermé (INERT SEP OFF), BLEED AUTO ; masse 6 579 lb (2 984 kg) et centrage voisin de 29 % sauf mention contraire (chargements : section 2).

| N° | Essai | Condition | Valeur attendue | Tolérance | Source |
|---|---|---|---|---|---|
| 1 | Démarrage | au sol, sur batterie, STARTER 2 s | carburant après Ng 8 % ; démarreur coupé à Ng 45 % ; ITT < 850 °C ; ralenti sol Ng 58,5 % | Ng 55 à 63 % | [O] p. 335-336 |
| 2 | Roulage | très lentement, pédales à fond ; puis avec frein intérieur | diamètre décrit par le bout d'aile : 24,0 m ; avec frein 20,5 m ; au ralenti sol l'avion ne part pas seul | ± 2 m | [O] p. 347, 731, 732 |
| 3 | Reprise du moteur | 85 KIAS, volets LDG, du ralenti vol à la manette à fond | 100 % en 3 à 4 s ; hélice tenue à 1 925 tr/min | 5 s au plus ; 1 905 à 1 955 tr/min, pointe sous 2 030 | [O] AAIB p. 10 (PT6A-64), 14 CFR 33.73 |
| 4 | Décollage moyen | 6 579 lb, volets TO, 100 % avant de lâcher les freins, rotation à 85 KIAS, 15° à cabrer | roulage 1 260 ft ; 50 ft passés à 1 820 ft et 94 KIAS (à 4 000 ft : 1 580 et 2 225 ft) | ± 10 % | [O] p. 482 |
| 5 | Décollage lourd | 7 394 lb, volets TO, 100 % avant de lâcher les freins, rotation à 90 KIAS, 12,5° à cabrer | roulage 1 720 ft ; 50 ft passés à 2 440 ft et 99 KIAS (à 4 000 ft : 2 165 et 2 990 ft) | ± 10 % | [O] p. 484 |
| 6 | Tenue d'axe | même décollage, sans vent, compensateur de lacet dans le vert | l'avion tire à gauche : environ 5 kg au pied droit au début, pédales presque au neutre à la rotation | axe tenu à ± 3 m sans les freins | [P] Collins 2006 ; [O] p. 391 |
| 7 | Train et volets | 10° à cabrer ; train UP sous 150 KIAS ; volets UP au-dessus de 115 KIAS, compensateur inchangé | effort presque nul à la rentrée du train, faible à celle des volets | 15 lb au plus à la profondeur | [P] Collins 2006 ; [O] 14 CFR 60 tableau B2D (générique) |
| 8 | Montée 124 KIAS | lisse, couple maximal, au passage de 2 000 ft | 2 385 ft/min à 6 594 lb ; 2 025 à 7 394 lb | ± 8 % | [O] p. 489 |
| 9 | Montée 170 KIAS | lisse, couple maximal, au passage de 2 000 ft | 1 990 ft/min à 6 594 lb ; 1 720 à 7 394 lb | ± 8 % | [O] p. 490 |
| 10 | Montée complète | 7 394 lb, 124 KIAS tenus du niveau de la mer à 28 000 ft | 16 min ; 19,4 USG ; 41 NM ; 10 000 ft en 5 min 15 s | ± 10 % | [O] p. 493 |
| 11 | Palier maximal bas | 6 300 lb, niveau de la mer, lisse, 100 %, vitesse stabilisée | 237 KIAS, 242 KTAS ; 88,5 USG/h | ± 5 kt ; débit ± 5 % | [O] p. 505 |
| 12 | Palier maximal haut | 7 100 lb, 28 000 ft, lisse, manette à fond | 98 % ; 207 KIAS, 326 KTAS ; 64,9 USG/h | ± 3 points ; ± 5 kt ; ± 5 % | [O] p. 505 |
| 13 | Plafond | 6 300 lb, 31 000 ft : couple maximal, puis longue distance | 87 %, 196 KIAS, 326 KTAS, 58,3 USG/h ; puis 47 %, 150 KIAS, 252 KTAS, 35,9 USG/h | ± 4 points ; ± 6 kt ; ± 5 % | [O] p. 505, 551 |
| 14 | Palier à faible couple | 6 579 lb, 1 000 ft, lisse, couple qui tient le palier | 120 KIAS 25 % ; 150 KIAS 33 % ; 170 KIAS 43 % ; 200 KIAS 63 % | ± 4 points | [O] p. 564 pour 120 KIAS ; [E] pour les autres |
| 15 | Décrochage lisse | 6 579 lb, ralenti, ailes horizontales, 1 kt/s, 5 000 à 10 000 ft | 75 KIAS (76 KCAS) ; alarme 5 à 10 kt avant ; roulis à gauche possible, rattrapable | ± 3 kt | [O] p. 422, 868 ; AAIB p. 9 |
| 16 | Décrochage volets TO | idem, train sorti | 71 KIAS (72 KCAS) | ± 3 kt | [O] p. 422 |
| 17 | Décrochage volets LDG | idem, train sorti | 61 KIAS (61 KCAS) | ± 3 kt | [O] p. 422 |
| 18 | Décrochage incliné | 6 579 lb, ralenti, virage coordonné à 45° (1,4 g) puis 60° (2 g) | lisse 88 et 105 KIAS ; LDG 73 et 86 KIAS | ± 4 kt | [O] p. 422 |
| 19 | Plané | moteur arrêté, hélice en drapeau, lisse, 120 KIAS | 930 ft/min à 2 000 ft, 1 050 à 10 000 ft ; finesse 13,7, soit 11,3 NM depuis 5 000 ft | finesse 12,5 à 15 | [M] p. 136 ; taux [E] |
| 20 | Descente | lisse, 230 KCAS (225 KIAS), 2 000 ft/min, de 31 000 ft au niveau de la mer | 15 min 30 s ; 12,4 USG ; 75 NM | ± 10 % | [O] p. 562 |
| 21 | Roulis | volant à fond : de 30° à 30° opposés, LDG, 85 KIAS ; puis lisse, 170 KIAS, 10 000 ft | 60° en environ 3 s ; puis environ 60 °/s établis | 2,3 à 4,2 s ; 45 à 75 °/s | [O] BEA p. 19, 14 CFR 23.157 ; [P] Collins 2006 |
| 22 | Oscillations | lisse, 150 à 180 KIAS, amortisseur de lacet coupé | longue oscillation de 30 à 55 s, amortie ; roulis hollandais de 2 à 4 s, éteint en 2 à 3 cycles ; 30° d'inclinaison lâchés restent 30° | amortissement net ; ± 5° en 20 s | [P] Collins 2006 ; [E] ; [O] 14 CFR 60 tableau B2D |
| 23 | Finale | 6 579 lb, train et volets LDG, 85 KIAS, pente de 3°, avion compensé | 24 % (21 % à 5 512 lb, 26 % à 7 110 lb) ; 440 ft/min de chute ; l'avion tient seul sa vitesse | ± 4 points ; ± 50 ft/min | [E], recoupé par [P] SimCom et AOPA |
| 24 | Remise de gaz | train et volets LDG, 100 %, niveau de la mer, 10° à cabrer | 1 565 ft/min à 6 594 lb et 90 KIAS ; 1 275 à 7 394 lb et 95 KIAS ; lacet à gauche, pied droit nécessaire | ± 10 % | [O] p. 498, 370 |
| 25 | Atterrissage | volets LDG, freinage maximal sans inversion ; puis par 20 kt de vent de travers | 6 250 lb, 80 KIAS à 50 ft, toucher à 65 : roulage 1 215 ft, total 2 135 ft ; 7 110 lb, 85 et 78 KIAS : 1 840 et 2 430 ft ; axe tenu par 20 kt de travers | ± 10 % | [O] p. 568, 567, 405 |

Réglage conseillé, dans cet ordre : masses et centrage, puis 15 à 18 (portance), 11 à 13 (traînée et puissance), 8 à 10 (hélice en montée), 14 et 23 (faible couple), 19 (plané), 4, 5 et 25 (sol), enfin 6, 7, 21, 22 et 24 (comportement).
