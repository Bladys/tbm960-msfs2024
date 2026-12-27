# Moteur et compartiment : cahier de reprise (25/12/2026)

**Méthode.** Nos modèles 0.7.0 tels que le jeu les affiche (niveau 0), placés sous la caméra de la vidéo du vrai 960 et comparés image par image ; mesures dans les fichiers et les scripts. Rien n'a été revérifié dans le jeu lui-même : ce sont des rendus.
**Repères.** Pouces ; x vers la gauche, y vers le haut, s vers l'arrière (z en mètres = (−3,85 − s) × 0,0254). [865] = seconde de la vidéo ; [E] = estimé, sans photo ; n12 = numéro du tube dans `inventaire_tubes.txt` et sur les cartes 09 et 10. Scripts cités : `T/avion/src`. Le 930 ne sert qu'à juger la finesse : toutes les formes demandées ici viennent du 960.
**Images.** 01 vue d'ensemble ; 02 tube effacé ; 03 à 08 pied de barre ; 09 et 10 cartes des tubes ; 11 à 13 bouts libres ; 14 ombres ; 15 et 16 portes ; 17 batterie dans le manuel ; 18 et 19 matières ; 20 bras ; 21 crochet cassé. Nous à gauche, référence à droite.

## a) Constats

### 1. Le pied de la barre qui tient la porte : à refaire, des deux côtés (images 03 à 08, 20, 21)
Sur le vrai avion, le gros tube blanc sert bien à tenir la barre. Chez nous le tube existe et sa bouche est ouverte (1,7 in de fond), mais le crochet passe à côté et se cache dans le bras voisin : on ne comprend pas ce qui tient la porte. Les deux images du 930 (930_6, 930_7 ; planche 03) montrent le même principe, lisible d'un coup d'œil : crochet coudé vert dans la bouche du tube blanc, bout qui ressort dessous.

| Élément | Chez nous | Vrai 960 | Correction exacte (gauche ; droite = miroir en x) |
|---|---|---|---|
| Crochet | descend tout droit et s'enfonce dans le bras à rubans, devant la bouche ; 1,3 in caché, jamais vu entrer | tige en Z d'une pièce avec la barre : coude, entre dans le BAS de la bouche, longe le fond, ressort par un trou dessous [865, 874, 876, 877] | axe (20,60 ; 10,93 ; s 65,11) → (20,60 ; 10,25 ; 65,09) → (20,72 ; 10,22 ; 66,33) → (20,72 ; 9,31 ; 66,30) ; Ø 0,28 in, coudes de rayon 0,30, 16 côtés, vert |
| Crochet en mouvement | cassé en deux pendant l'ouverture : il manque le coude (136 triangles gardés sur 260) | entier, vu décroché dans la main [846] | l'export efface les faces cachées porte ouverte ou fermée, jamais à mi-course (`calcule_visibles`) : garder TIGE_G/D et TIRANT_G/D entières, comme BOUCHON_HUILE |
| Décrochage | la barre pivote et coulisse en même temps (images 70 à 98) : la branche basse du vrai crochet couperait la paroi du tube de part en part [calculé] | manœuvre non vue | à la fermeture, la tige remonte d'abord de 0,8 in, puis la barre pivote ; à l'ouverture, l'inverse. Reste un frottement de 0,1 in caché dans l'épaisseur du tube. Donner à TIGE sa propre loi, en deux temps (`articulations.py` l. 13 et 38) : mêmes noms, même durée |
| Goujon sous le tube | pièce fixe séparée (CROCHET_TIRANT_G/D, 154 triangles) avec une rondelle blanche inventée ; elle reste en place quand la barre s'en va | c'est le bout du crochet : rien ne reste sous le tube [846] | supprimer la pièce fixe et sa rondelle ; le bout dépasse de 0,67 in sous le tube |
| Trou de sortie | absent | trou net dans la paroi du bas | Ø 0,32 in, centré sur la branche basse, 0,74 in derrière la bouche (mesuré 0,65 ± 0,12) |
| Gros tube | Ø 1,21 in, bien placé ; peau gris sombre (point 3) | blanc, bouche ronde et sombre | garder l'axe (20,65 ; 10,60 ; s 65,6) → (21,15 ; 10,45 ; 70,9), 32 côtés, blanc |
| Bras voisin | touche le tube et bouche la moitié de l'ouverture (axes à 0,71 in) | côte à côte (1,3 à 1,5 in), bouche dégagée | dans `_struts`, bout arrière de `haut` : (20,95 ; 10,40 ; s 68,4) → (20,01 ; 10,30 ; 68,4). Vérifié sur quatre images (20) |
| Gousset | absent | plaque blanche soudée entre tube et bras | à créer, à partir de s 65,9 |
| Épingle | piquée sur le goujon fixe, anneau à côté | passe dans le bout percé, deux anneaux et un manchon serti | longueur 1,5 in, trou à 0,1 in du bout |
| Cordelette | gros fil à 6 côtés | câble fin dans une gaine claire, sur une languette vissée à la barre | 10 à 12 côtés |
| Barre | tiers du bas presque noir ; bout trop haut et trop vers le moteur (0,35 in) | alu nu, clair de haut en bas ; bout à (20,60 ; 10,93 ; s 65,11) | dans `_tirant`, point F = bouche + (−0,10 ; −0,44 ; 0,38 devant) au lieu de (−0,36 ; −0,20 ; 0,36) : 0,6° de plus, le reste se recalcule ; diamètres bons (0,355 et 0,385 in) |
| Barre rangée | 2,4 in du pied à moitié enfoncés dans le raidisseur du bas de la porte, crochet noyé ; patin presque noir, trop mince | agrafe noire et patin beige clair [934] ; hauteur non visible | agrafe à 1,25 in sous la peau au lieu de 0,80 ; la tige tourne d'un quart de tour pendant qu'elle coulisse, pointe vers la charnière (270° autour de l'axe pivot → pied ; il faut 0,45 in de plus au pied) ; patin plus épais et clair |

Le nouveau bras fait avancer rubans et colliers de 0,8 in (dernier ruban : s 65,45 → 64,7). À gauche, écarter de 0,3 à 0,4 in vers le moteur la grosse tresse n163, la tresse n166 et le collier de la gaine rouge (s 51 à 54). À droite, rien à déplacer.

### 2. Des pièces entières effacées à l'export (image 02) : visible de loin
- **Le bulbe et le venturi inox** entre la vanne horizontale et le collier en V : 840 triangles fabriqués, absents à tous les niveaux. La vanne finit sur un disque gris et le gros tube n132 est suspendu dans le vide. Cause : coque ouverte dont le dernier anneau est évasé, retournée par `recalc_face_normals` (geo.py), puis effacée par `calcule_visibles` comme « jamais vue ».
- Effacées aussi, sans doute pour la même raison (non vérifié une par une) : lèvre de la gaine crème, bride du nœud gauche à la cloison, une pièce du démarreur, une de l'alternateur, bords noirs du caisson, connecteurs du boîtier d'allumage et du régulateur, passe-cloisons, capuchons rouges, colliers de durites, ressort noir n215.
- Correction : `garde_sens` sur la pièce finale (il se perd dans `Piece.T` et `+`) ou coque fermée, puis un **contrôle automatique après export : « pièce fabriquée mais absente du jeu »**. Ne pas remettre la boîte crème de `ferrures_vertes` (l. 420) : la vidéo ne montre rien là ; l'ôter de la source.

### 3. Noircissement : ombres cuites portes fermées (images 14) : visible de loin
- Ombrage cuit portes FERMÉES : joint rouge, cadre, bord des portes, pied des barres presque noirs. Surface visible presque noire : 15 % sur la planche ALENTOUR, 28 % sur MOTEUR.
- Tube du nœud gauche gris sombre, avec une coupure nette : 65 % de sa peau a moins d'un quart de sa lumière, parce que ses pixels sont ceux du tube droit, recopiés tels quels. 13 % de la surface vue partage ainsi ses pixels avec une pièce éloignée. Bords granuleux le long des rubans bruns.
- Correction : recuire portes ouvertes (ou sans pièces mobiles), place séparée pour les copies gauche et droite, plus d'échantillons, contrôle du minimum.

### 4. Les tuyaux (cartes 09 et 10, gros plans 11 à 13, liste complète dans `inventaire_tubes.txt`)
200 tubes, 366 bouts calculés : 34 tubes du jeu ont un bout dans le vide ou posé sans prise. **Garder 102, retoucher 22, raccorder 35, supprimer 13, déjà absents 28** (à ôter aussi de la source).

| Tube | Constat | Verdict |
|---|---|---|
| n162 grosse gaine basse à spire blanche [874, 877, 906] | les deux bouts dans le vide ; la deuxième bouche de la batterie a son collier et pas de gaine | raccorder : arrière dans cette bouche (18,25 ; −4,45 ; s 55,5), avant fixé au cadre |
| n184, 187, 190, 193 câbles noirs du démarreur | finissent à 1,2 à 2,1 in des bornes, et les bouts sont dessinés une deuxième fois | cosses serties sur les bornes (7,09 ; 4,55 ; s 65,3 à 67,5) ; supprimer n155 à 158 |
| n194, 195, 196 petites tresses vertes | bout dans le vide près du démarreur | connecteur sur son bornier |
| n163 grosse tresse verte | coupée dans le vide à droite (−11,49 ; 1,64 ; s 34,2) ; entre de 0,11 in dans le bras gauche | prolonger le long de l'arceau jusqu'à un connecteur |
| n170, 173, 176 câbles sombres à filets blancs | pendent dans le vide à l'avant, se confondent à l'arrière | les faire sortir de la gaine crème n169 ; les séparer |
| n168 câble de sonde | s'arrête contre un bras | le faire passer derrière l'arceau |
| n211, 212 gros câbles blancs, droite [E] | partent du vide | départ au dos des grands connecteurs, 3 in plus en avant |
| n94 et 39, n95 et 37 allumeurs | 1,7 et 1,6 in de vide entre câble et manchon | joindre |
| n82, 97, 132, 138, 145, 147, 152, 153, 179, 199, 200, 201, 210 | un ou deux bouts libres | raccord dessiné (à quoi : inventaire) |
| n139 jambe verte | pied sans appui, à 3,9 in du capot | la visser sur un support |
| n104, 105 fils de sonde | bouts libres | joindre à la sonde |
| n123 petite ligne inox, droite [E] | copie en miroir, aucun rôle connu, aucune photo | **supprimer**, avec ses deux colliers |
| n171, 172, 174, 175, 177, 178 | filets blancs modélisés | supprimer : les peindre |
| n1, n6 | jamais vus par les portes | supprimer, même condition que MOTEUR_AVANT (partie b) |

Croisements : le bras droit n119 coupe l'anneau noir de l'évent du plénum (−12,75 ; −2,06 ; s 40,25) ; la grosse gaine rouge n159 frôle le compresseur (8,07 ; 10,20 ; s 52,85). Presque tous les autres sont des jonctions normales.

### 5. Intérieur des portes (images 01, 15, 16) : visible de loin
- Bandes de part et d'autre des nervures (`raidisseurs` l. 899, finition composite_semelle) beaucoup trop sombres, à bords en dents de scie. Vrai : un seul brun olive sombre, nervures rondes et douces, bords usés plus clairs. Même couleur que le panneau, usure peinte.
- Loquet avant : boîte claire environ deux fois trop large. Crochet central : vrai = bec épais et poli, le nôtre est une plaque mince ; têtes rondes claires au lieu d'écrous dorés.
- Le dos de la prise d'air en demi-dôme (`event_porte` l. 1105) manque : le vrai montre une coupelle gris-vert [934]. Joint rouge trop sombre : viser environ (195, 90, 95) au lieu de (167, 69, 52).
- Portes à mi-course (15 vues, 0,7 à 2,8 s) : rien ne manque à l'œil, sauf le crochet cassé du point 1. Ce contrôle ne voit pas toutes les faces effacées : l'export doit réunir ce qui se voit à plusieurs ouvertures (`ouverte(nom, k)` accepte déjà une fraction).

### 6. Matières et finesse (images 18, 19)
- Inox trop clair et satiné : le vrai est presque un miroir, contrasté, doré près des soudures (rugosité 0,12 à 0,18 au lieu de 0,27). Coude du bas mesuré sur la planche 18 : nous 164 de clarté moyenne sur 255 et 0,96 de contraste, vrai 107 et 1,92 ; une partie vient du décor uni de nos rendus.
- Boîtes des vannes crème : le vrai est un métal champagne brossé (191, 174, 141). Gaines rouges à relief tissé : le vrai est un silicone lisse et brillant, plissé, marqué de blanc. Rubans bruns trop clairs : viser (134, 115, 107). Batterie : bien, il manque le pli vertical et la bosse des arêtes sous l'aluminium [877].
- Facettes : l'ombrage est déjà lisse, seul le contour des tubes est anguleux (0,2 à 0,4 mm d'écart ; un pixel 4K vaut 0,19 mm à 50 cm). Côtés visés : Ø 30 mm et plus 32 ; 20 à 30 : 24 ; 12 à 20 : 20 ; 8 à 12 : 16 ; 5 à 8 : 12 ; moins : 8.
- Répétitions : la trame des gaines rouges et le gaufrage de la batterie sont réguliers d'un bout à l'autre ; le vrai a des plis, des marques et des reflets cassés.
- Triangles : 61 172 sont une copie réservée au puits de train ; un tiers du compartiment n'est jamais vu par les portes (60 vues, capot en place). Un tube plus rond se paie avec ceux-là.
- Textures : les planches 4096 ne sont remplies qu'à 39 à 51 %. Mieux rangées, à mémoire égale : ALENTOUR 0,80 → 1,25 px/mm, CAPOT 1,03 → 1,45. MOTEUR garde 1,24 px/mm et sa place libre accueille l'intérieur des portes et les barres (0,48 → 0,96), ce qui supprime la petite planche CAPOT_INT de 2048 : tout est en 4096, avec 17 Mo de moins. Le reste par des **cartes de détail répétées et partagées** (inox brossé, silicone, tresse, peinture), prévues par la documentation du jeu. Pas de planche 4K de plus : le total extérieur est déjà de 690 Mo pour 600 conseillés.

## b) Liste des pièces
Planches 4096 : A = TBM960_ALENTOUR ; M = TBM960_MOTEUR, qui accueille aussi l'intérieur des portes et les barres (aujourd'hui TBM960_CAPOT_INT). Chacune : couleur, relief, et ombre-rugosité-métal. Chaque triangle n'est compté qu'une fois.

| Pièce (* module CAPOT) | Action | Triangles : actuels → visés | Matière ; planche |
|---|---|---|---|
| TIGE_G + TIGE_D (crochet, épingle, cordelette) * | refaire | 2 333 → 7 000 | alu nu, vert, inox ; M |
| TIRANT_G + TIRANT_D * | retoucher | 566 → 1 400 | alu nu ; M |
| CROCHET_TIRANT_G + D (fixes) * | supprimer | 308 → 0 |  |
| Intérieur de PORTE_G + PORTE_D (nervures, loquets, crochet, agrafe, patin, chape) * | refaire | 8 011 → 13 000 | composite peint ; M |
| Coupelle de la prise d'air en demi-dôme * | créer | 0 → 300 | gris-vert ; M |
| BATI_MOTEUR (bras, nœuds, gousset, trou) | refaire | 5 918 → 12 000 | blanc brillant ; A |
| RUBANS_BATI | retoucher | 15 118 → 10 000 | ruban brun, liens bleus ; A |
| TUBES_PRELEVEMENT (avec bulbe et venturi) | refaire | 5 315 → 12 000 | inox poli, doré aux soudures ; A |
| VANNES + COLLIERS_PRELEVEMENT | retoucher | 25 332 → 23 000 | champagne brossé, inox ; A |
| GAINES_ANNELEES | retoucher | 19 784 → 15 000 | caoutchouc noir, tissu gris ; A |
| GAINES_ANTIFEU (rouges) | refaire | 8 498 → 13 000 | silicone lisse ; A |
| COLLIERS_DURITES + COLLIERS | garder | 10 818 → 10 500 | inox, caoutchouc ; A, M |
| TRESSES, FAISCEAUX, FAISCEAUX_CLOISON, CONNECTEURS | retoucher | 22 359 → 28 500 | tresse, nickel ; A, M |
| CAISSON_ISOLE + CAISSON_FERRURES (batterie) | retoucher | 7 383 → 10 000 | aluminium gaufré ; A et tuile GAUFRE |
| DEMARREUR, BOITIER_ALLUMAGE, SILENTBLOCS, BRAS_TENDEUR, REGULATEUR_CARBURANT | retoucher | 15 636 → 19 000 | remettre les pièces effacées ; A, M |
| ALTERNATEUR + COMPRESSEUR + CONDENSEUR | garder | 27 637 → 26 000 | A |
| CLOISON_PAREFEU, PLENUM_RACCORD, FERRURES_VERTES | retoucher | 17 160 → 17 700 | A |
| INJECTEURS, RAMPES_CARBURANT, CLOISON_MOTEUR_1 à 3 | retoucher | 5 639 → 2 600 | ôter ce qui est caché ; M |
| Nœud MOTEUR_AVANT (réducteur, bride C, régulateur d'hélice, balais) | supprimer, sous condition | 11 072 → 1 000 | M |
| Reste (poutre, circuit d'huile, platines, pompe, boîtiers, bouchon, arbre) | garder | 38 574 → 40 000 | A, M |
| Nœud MOTEUR_OUVERTURES (prise d'air, tuyères) | retoucher | 27 946 → 18 000 | M |
| Nœuds MOTEUR_PUITS_1, 2, 3 (copie vue par le puits de train) | refaire | 61 172 → 15 000 | M, A |

Totaux : module MOTEUR 325 361 → 273 300 ; pièces du capot 11 218 → 21 700 ; compartiment affiché portes ouvertes 236 243 → 240 300. Les seuils de distance actuels restent bons.
**Condition.** MOTEUR_AVANT, n1 et n6 ne se voient pas par les portes, mais se verraient avec le réglage facultatif `TBM960_MOTEUR_TOUJOURS_VISIBLE` (moteur montré sans capot, déjà incomplet aujourd'hui). Demander à la personne avant de les ôter.
Par nœud, visé : ENTOURAGE_EQUIPEMENTS 58 000 et _2 15 000 ; ENTOURAGE_GAINES 52 000 ; ENTOURAGE_STRUCTURE 58 000 et _2 8 000 ; MOTEUR_ARRIERE 19 000 ; MOTEUR_FAISCEAUX 16 000 ; MOTEUR_GENERATEUR 12 000 ; MOTEUR_AVANT 1 000 ; MOTEUR_OUVERTURES 18 000 ; MOTEUR_PUITS 15 000 ; bouchon et arbre 1 400. Moins de 65 000 sommets par maillage : `exporter_moteur.py` coupe déjà au-delà.

## c) Ce que le vrai 960 montre et que nous n'avons pas
Crochet en Z, trou, gousset, épingle dans le bout percé [865 à 877, 846] ; bulbe et venturi inox [854, 865] ; teinte dorée et soudures de l'inox [854, 874] ; coupelle de la prise d'air [934] ; bec poli du crochet central et loquet avant étroit [934] ; pli et bosses de la batterie [877] ; marques blanches des gaines rouges [865, 874] ; patin beige de la barre [934]. À 846 s, une tringle claire relie loquet avant et crochet central, absente à 934 s : non identifiée, ne pas la créer.

## d) À préserver : un nom changé casserait le jeu
- Nœuds CAPOT : TBM960_CAPOT, CAPOT_FIXE, CAPOT_FIXE_2, PORTE_G, PORTE_D, PORTE_G_MESH, PORTE_D_MESH, TIRANT_G, TIRANT_D, TIRANT_G_MESH, TIRANT_D_MESH, TIGE_G, TIGE_D, TIGE_G_MESH, TIGE_D_MESH, FX_ECH_G, FX_ECH_D.
- Nœuds MOTEUR : TBM960_MOTEUR, COMPARTIMENT_MOTEUR, MOTEUR_OUVERTURES, MOTEUR_PUITS, MOTEUR_PUITS_1, MOTEUR_PUITS_2, MOTEUR_PUITS_3, MOTEUR_AVANT, MOTEUR_ARRIERE, MOTEUR_FAISCEAUX, MOTEUR_GENERATEUR, ENTOURAGE_EQUIPEMENTS, ENTOURAGE_EQUIPEMENTS_2, ENTOURAGE_GAINES, ENTOURAGE_STRUCTURE, ENTOURAGE_STRUCTURE_2, ARBRE_HELICE, ARBRE_HELICE_MESH, BOUCHON_HUILE, BOUCHON_HUILE_MESH, ATTACH_POINT_Oil_Dipstick, TAMIS_ENTREE.
- Animations (0 à 3,33 s, 101 clés) : CAPOT_PORTE_G et CAPOT_PORTE_D (PORTE tourne sur la charnière, TIRANT sur son pivot, TIGE coulisse de 0,117 m), MOTEUR_BOUCHON_HUILE.
- Variables et repères lus par le jeu : TBM960_CAPOT_GAUCHE_POSITION, TBM960_CAPOT_DROIT_POSITION, TBM960_CAPOT_GAUCHE_OUVERT, TBM960_CAPOT_DROIT_OUVERT, L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE, Anim_Oil_Cap_Position, Anim_Oil_Cap_Position_Progression, OIL_COVER.
- Le compartiment n'est affiché que si une porte est ouverte ; MOTEUR_PUITS que train sorti et portes fermées.

## e) Ordre de travail et points à vérifier
1. Export : pièces retournées, pièces mobiles gardées entières, contrôle des pièces absentes ; ombres recuites portes ouvertes. À faire d'abord : cette étape rend les pièces perdues et ôte le noir sans rien remodeler.
2. Pied de barre, des deux côtés : bras, gousset, trou, crochet, épingle, cordelette, rangement, mouvement ; vérifier à dix instants de l'animation.
3. Tuyaux : raccorder 35, supprimer 13, ôter les 28 absents ; refaire le calcul des bouts, qui doit rendre zéro bout libre, hors bouches ouvertes justifiées (gaine crème n169, gros tubes des nœuds).
4. Matières, rangement des planches, cartes de détail.
5. Tubes plus ronds, triangles cachés, copie du puits, intérieur des portes, niveaux de distance.
6. En jeu : portes gauche et droite, à mi-course, vue par le puits de train, images par seconde.

**Non vérifié** : rien n'a été rejoué dans le jeu ; tout le côté droit du compartiment (aucune photo du vrai) ; manœuvre réelle de décrochage et hauteur de la barre rangée ; départ avant de n162, n170 à 176 et n179 ; pied de n139 ; fluide de n122 ; rôle du soufflet derrière l'alternateur et des embouts de la prise d'air ; tringle vue à 846 s ; prise de parc et son câble dans le coin bas gauche de la cloison ; triangles « jamais vus » depuis le puits, la prise d'air et l'échappement (à recalculer avant de supprimer) ; seconde carte de pixels pour les ombres dans le jeu.
