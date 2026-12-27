# Journal de la zone porte_cabine (25/12/2026)

Zone : la grande porte de cabine, son encadrement fixe, son seuil, sa charnière, ses vérins, le coin de carénage que la porte emporte.
Repère : H = (x vers la gauche, y vers le haut, a vers le nez), en pouces. Coordonnées de bord (s, e, d) : s le long du contour, e hors du contour, d au-dessus de la peau.

## Départ
- Copies : `avant/` (4 fichiers source, `fus1_avant.blend`, `projet/` complet pour refaire les vues d'avant).
- porte_cabine : 52 pièces, 66 262 triangles, 74 759 sommets (1,128 sommet par triangle). karman : 46 288 triangles, 43 558 sommets.
- Contrôle de départ conforme ; 8 contacts de départ entre la porte et ses voisins (rotules des vérins, charnière, tablette).

## Tour 1, dessous de la pointe et cloison (C1, C2)
- `pieces_fus_karman.py` : `coin_interieur()` refaite, tout en composite noir (retour avant, bande sous le bord, pli, plancher à un trou de purge avec collerette, nervures), `rivets_coin()` ajoutée en décalcomanies, `cloison_g()` refaite, soudée à la coque, intérieur noirci.
- Vu en essai complet (vues k2) : plus de tôle blanche sous la pointe, plus de jour entre la cloison et la coque.

## Tour 2, bord de la porte (C3)
- Contour redessiné en 164 points ; filet clair de 2 mm au bord de la tôle ; joint tubulaire à bande `joint_perfore` ; mur du chant en 12 points ; joint à quatre lèvres du cadre.
- Le contour se lit rond à 20 cm (vues bord_ar, bord_ba).

## Tour 3, coins bas, crochets, renfoncement (C5, C4, C7)
- Bande noire du bas d'une seule pièce avec trois logements ; caisson du renfoncement, bosse et accoudoir en champs de distance (arrondis exacts).
- Trois crochets en C de 28 mm d'épaisseur sur leur axe, attaches dorées à deux vis, écrous dorés, gâches à galet de bronze.
- Renfoncement : bouchon à collerette, sangle en S et sa boucle, plaquette à deux vis, bossages, filet clair au pied, patte avant.
- Raté puis corrigé : les coupes en arc du bas taillaient la jupe en éclats ; retirées.

## Tour 4, chant arrière, levier, montant (C6, C9, R1)
- Goujons : disque brun de 22 mm, rondelle de 17 mm, cosse vers le câble, patte argentée, plaque noire à deux vis dorées ; bagues dorées de 17 mm dans des plaques en losange ; barillet incliné et sa gaine ; doigt noir et sa vis à rondelle rouge.
- Levier intérieur : lame courbe à cadre poli, insert foncé, disque noir derrière le pied, butée grise.
- Bout de garniture du montant arrière : une seule ligne nette, plus d'escalier.
- Toutes les pièces du dedans sont passées sur la planche P ; vis, rivets et couture en rubans (planches U et H).
- La tranchée noire entre le chant arrière et la bosse a disparu : le flanc de la bosse est une surface réglée qui part du mur du chant ; le bout de la bande noire est coupé en biais comme sur F-HAHF.

## Tour photo 1 (essai complet 1024, images `t1_*`)
- 29 vues et 3 photos calées ouvertes. Contours, garnitures, hublot, vérins, câbles et charnière tombent sur les photos à quelques pixels.
- Corrigé ensuite : coin de la niche mou, liseré ondulé, poulies qui se lisaient comme du bois, tirets sur le levier dus à la petite taille des planches.

## Coussin, coin de la niche, marche du flanc arrière
- Poche d'accoudoir : coussin clair en demi-lune (`coussin_accoudoir`) et sa couture. Estimé `[E]` : demandé par la mission et par 930_8, mais la poche paraît uniformément sombre sur F-HAHF.
- Flanc arrière de la garniture : le premier dessin occupait la place de la large lèvre noire du montant fixe porte fermée (contact de 23 mm). Une marche plate la reçoit maintenant : 9 contacts au lieu de 11 (`passe3.log`), plus aucun entre la garniture et l'encadrement.

## Tour photo 2 (essai complet 2048, images `t2_*`)
- 29 vues et 3 photos calées ouvertes, très proches de F-HAHF. Défauts vus : bouts de la tablette en métal clair ébréché, grain du coussin étiré, rivets du carénage coupés en demi-lune par les facettes, embases des gâches à .04 du crochet 3.
- Corrigé dans le code : bouts de tablette plaqués bois, UV vraies du coussin, pieds du coussin baissés, embases plus étroites, rivets assis sur le maillage réel.

## Contre-examen de 5 h 45 (CONTRAT, chapitre 9), qui passe avant l'ancien cahier
Trois écarts à corriger, vérifiés sur mes propres agrandissements des photos :
1. Bande grise du bord : 16 à 20 mm, gris moyen, striée en long, plus le filet clair de 2 mm. La mienne faisait 10 mm.
2. Dessous de la pointe : `noir_mat` au lieu de `composite_noir` (le coin blanc du jeu est un reflet du soleil). Fait dans `coin_interieur()`.
3. Coin arrière bas : un pan plat continue d'environ 12 cm derrière le dernier crochet sur F-HAHF et N960DH, avec un bord arrière net. J'avais lu à tort une coupe en biais.

## Reprise de 6 h 55
- `n11.py` (bande grise large, pan arrière bas) était déjà appliqué ; `n12.py` ajouté : teinte du bas (`PAROI_BASSE`, variable `TBM_PAROI_BASSE`) et matière de la tablette (`TABLETTES_EN`, variable `TBM_TABLETTES`), mêmes réglages et mêmes défauts que `pieces_fus_cabine_meubles.py`. Bas de porte beige vu sur le vrai N960DH, noir sur F-HAHF : les deux sont vrais.
- En carbone la tablette part sur la planche X, son filet clair devient PC_TABLETTE_FILET (planche P).
- `suite.py` : plusieurs scripts dans un seul Blender (une seule place dans la file) ; `complet.sh` : essai complet en deux passages.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `porte_cabine/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

> **Coordinateur, 25/12, 7 h 35** : limite de sommets pour les portes : lire la toute fin de `refonte/CONTRAT.md`. Donner sommets et triangles dans le compte rendu.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.

## DU COORDINATEUR, 25/12 14 h
Repères de verrou : le manuel dit « all latch pins and hooks correctly engaged, with green marks visible ». Vert verrouillé, vert caché (rouge visible, estimé) dès que la poignée tourne. Détail : point 2 en fin de refonte/porte_pilote/JOURNAL.md.

## Fin de la reprise (25/12, 14 h)
- Tour photo 3 (`t3_*`) : bout arriere noir dechire (zone de couleur par faces), structure noire qui percait le fond du renfoncement, rivets coupes.
- Tour photo 4 (`t4_*`, `n22.py`) : joue noire modelee (`joue_arriere`), rivets assis sur les deux diagonales, poutre rabaissee sous le renfoncement. Ma decoupe ouvrait un creux au coin avant : limitee a a < -199,7, controle sur `b23_*`.
- Une premiere passe t4 avait echoue a la construction et repris l'ancien modele : jetee. `complet2.sh` s'arrete maintenant si une etape echoue.
- Fini : voir `COMPTE_RENDU.md`.

## Reprise après jugement (25/12, 15 h à 17 h 50)
- 11 défauts repris dans `pieces_fus_porte_cabine.py` seulement ; état par défaut dans `COMPTE_RENDU.md`. Outils et images dans `reprise/` : `essai.sh` (essai complet), `fin.sh` (photos, jours, rendu à une face, collisions), `zone.sh` (vues de l'avant/après), `croise.py` (vraies intersections de triangles, 13 positions).
- Essais 2048 : f1 (72 492 triangles, trop), g1 (71 602), h1 (71 802, version finale, copie `pieces_final.py`).
- Pièges : le pan arrière doit s'arrêter avant le pli, sinon un trou s'ouvre ; la tablette ne doit pas dépasser e = -1.22 (elle entre dans l'habillage) ; la paroi avant de la niche garde .28 po de recul pour `ESC_VERROU` ; le bombé de la baie reste plat sous PULL & TURN.
