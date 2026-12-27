## 7. Contrôles, contradictions, sources

### 7.1 Contradictions et choix

| sujet | source 1 | source 2 | je crois |
|---|---|---|---|
| Volume de soute | 35 ft³ (tbm.aero, Aviation Week) | 30 ft³ (jetadvisors.com) ; 33 ft³ (aircraftcostcalculator.com) | 35 ft³ : c'est le grand filet avec quatre sièges ; 30,25 ft³ est la valeur du 940 |
| Largeur de cabine | 1,21 m (Daher) ; 3 ft 11 in (Muncie Aviation) | « 4 ft » (AOPA, GlobalAir), « 3 ft 12 in » (FlyCraft) | 1,21 m : les autres valeurs sont arrondies ; notre profil mesuré donne 1,19 m |
| Prises USB | cinq (Guide 2022) | sept (annonces de vente) | cinq sans le grand meuble, sept avec |
| Sens de HI et LOW | texte : HI à droite, LOW à gauche (PIM p. 674) | figure : II à gauche, I à droite (PIM p. 668, 672) | les deux : la figure regarde le siège de face, le texte parle à la personne assise ; II = HI |
| Moquette d'OSLO | CHARCOAL BLACK (Guide p. 20) | LIGHT BROWN (Guide p. 21, Essential p. 23) | LIGHT BROWN |
| Pictogramme « défense de fumer » | paroi basse (Guide p. 11, 17) | paroi haute (N960MR, avion de référence) | paroi haute pour notre avion |
| Moteur de la porte | fermeture seulement (PIM p. 655-656) | ouverture et fermeture (AOPA, avril 2023) | fermeture seulement : le manuel décrit une ouverture à la main |
| Liseuses des passagers | six [D] PIM p. 813 | quatre situées, une par bouche d'air, sur N960MR et sur l'avion du Guide [P] | les deux : il en reste deux à situer |
| Teinte des hublots | opacité de 0 à 50 % (PIM p. 664) | bleu profond, presque uni, sur F-HAHF et sur l'avion de référence | les deux : 50 % est le réglage le plus foncé du manuel ; la couleur se prend sur les photos [M] ; la transparence reste à régler en jeu [E] |

### 7.2 Comment les cotes ont été contrôlées

- Cotes de Daher : lues dans le manuel, puis sur tbm.aero et dans le guide de mars 2025. Ces trois sources viennent de Daher ; le recoupement indépendant est notre profil de cabine mesuré (faits_cotes 1.2).
- Mesures : huit photos de trois avions, calées sur les hublots et sur des points communs. Écart d'environ 1 pixel sur N960MR, 3 à 5 pixels sur F-HAHF (images quatre fois plus grandes), 1 à 9 pixels sur la photo du Guide.
- Contrôle sur des points qui n'ont pas servi au calage : poignée de porte à 13 mm et bouton CLOSE DOOR à 24 mm de leur place dans le modèle ; l'écart entre les deux disques porte-casques de N960MR se retrouve à 1 % près sur la photo du Guide.
- Table : hauteur du plateau mesurée à y 9,2 ; bord haut du panneau calculé à y 8,5, plus 15 mm de plateau : les deux se rejoignent.
- Pattes de teinte : à la place mesurée sur N960MR, R3 et R4 tombent à 9 et 4 pixels de la photo du Guide ; à leur place actuelle dans le modèle, à 32 et 14 pixels.
- Ce qui reste fragile : tout ce qui bouge (sièges, accoudoirs), et les pièces noires sur fond noir (pieds, sacoches, dessous de table).

### 7.3 Outils

`outils/faisceau.py` et `faisceau_mr2.py` calent les photos ; `guide11.py` cale la photo du Guide ; `mesures.py`, `parois.py`, `details.py`, `table.py`, `panneau_table.py`, `pattes.py` et `caisson.py` donnent les cotes ; `couleurs.py` lit les teintes ; `pieces.py` écrit le JSON ; `assemble.py` écrit ce fichier. Pour mesurer un point de plus : le lire dans `travail/loupes/`, l'ajouter à `parois.py`.
