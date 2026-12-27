# Zone tuyaux : air, fluides, vannes, caisson de la batterie, prises d'air

Repères : x côté gauche de l'avion, y vers le haut, s station vers l'arrière, en pouces.
[V] mesuré sur les images de la vidéo, [E] estimé (personne ne l'a vu en photo).

## 1. Écarts relevés avant de commencer, du plus visible au moins visible

Vrai 960 = images 854, 865, 873, 874, 876, 877, 906 ; 930 = les deux images d'Asobo ; nous = projet du 23/12.

| N° | Écart | Où on le voit |
|---|---|---|
| 1 | Bulbe et venturi inox absents en jeu : fabriqués, puis effacés, coque ouverte retournée. Un trou entre la vanne et le collier en V | 854, 906 |
| 2 | Tubes inox : diamètre constant, pas de soufflet, pas de rotule, pas de soudure, 16 à 18 côtés visibles sur la silhouette | 906, 874 |
| 3 | Colliers en V : anneaux ouverts, effacés en partie ; vis en T sans écrou ni vernis | 906 |
| 4 | Vanne horizontale : corps trop court, plaques rondes au lieu de carrées, pas de plaque mince à l'avant, douilles absentes | 874, 906 |
| 5 | Vanne carrée : plaque mal orientée (2 à 4 degrés), pas de grain brossé, connecteur sans câble | 865, 906 |
| 6 | Commande de la vanne (n° 138) : deux bouts nus | 906 |
| 7 | Gaines rouges : relief tissé, ternes, colliers ouverts, pas de plis aux coudes | 865 |
| 8 | Gaines annelées : ondes trop douces, creux invisibles sur la silhouette | 906, 877 |
| 9 | Gaine à fil blanc (n° 162) : flottait à l'avant et à l'arrière, passait au mauvais endroit | 906, 874 |
| 10 | Caisson : bombé deux fois trop plat, pas de pli vertical net, arête avant en zigzag, bouches décalées, tirant doré au mauvais endroit | 877, 906 |
| 11 | Boîte crème en surplomb au coin avant : la vidéo ne montre rien là | 906 |
| 12 | Jambe verte (n° 139) : s'arrêtait dans le vide en bas | 906, 874 |
| 13 | Retour d'huile (n° 210) : bouche ouverte sous le boîtier d'accessoires | dessous |
| 14 | Sortie droite du plenum : traversée par le bras inférieur droit | côté droit |
| 15 | Ferrures vertes : coques ouvertes, peu de trous et de plis | 906 |

## 2. Méthode

- Axes, plaques et diamètres : points relevés sur les images, rayons des caméras calées, ajustement joint sur sept vues. Écart moyen des deux vannes : 0,09 pouce ; axes des tubes : 0,08 pouce au plus.
- Un petit atelier sans Blender (`essais/atelier.py`) dessine mes pièces par-dessus la photo en quelques secondes : chaque pièce a été comparée ainsi trois à dix fois avant Blender.
- Les calages des différentes images ne s'accordent entre eux qu'à 0,1 ou 0,2 pouce près : je n'ai pas cherché plus fin.
- Défaut trouvé dans l'outil commun `refonte/outils/regarde.py`, option `video=` : caméra décalée d'environ 4 pouces dans la longueur. J'utilise ma copie corrigée (`essais/regarde_v.py`). L'outil commun n'est pas touché (signalé aussi par deux autres zones).
- Toutes mes coques sont FERMÉES : c'est ce qui effaçait le bulbe, le venturi, des colliers et les bords du caisson à l'export.

## 3. Première version complète (05:40)

Fonctions écrites dans `essais/neuf1.py` (tubes, colliers en V), `neuf2.py` (vannes, ferrures vertes), `neuf3.py` (gaines), `neuf4.py` (caisson), morceaux isolés dans `essais/remplace_lignes.py`, mis en place par `essais/remplace.py` (remplace ou s'arrête). Banc privé : `refonte/tuyaux/banc/`.

Mesure nouvelle du caisson : le décalage des rangs du gaufrage, lu par transformée de Fourier sur six images, donne la saillie du flanc. Pli franc à s 59,0 (0,35 pouce en un demi-pouce), puis montée à 1,1 pouce vers s 63. L'ancien modèle avait 0,46 pouce au plus. Écart moyen entre les six vues : 0,006 pouce. Jeu avec la porte fermée : plus de 1 pouce.

Gaufrage mesuré : pas 0,165 pouce dans la longueur, 0,171 en hauteur, et surtout en QUINCONCE (un rang sur deux décalé d'une demi-case). Demande faite à l'auteur des matières.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `tuyaux/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

## 4. Premier tour devant les photos (06:10 à 06:50)

Huit rendus `essais/tuyaux/f1/r_v*.png` comparés aux images de la vidéo (`c_*.jpg` côte à côte). Tubes, vannes, caisson, fil de retenue, tirant et gaines tombent à 0,1 ou 0,2 pouce près. Écarts vus, mesurés, puis corrigés :

| Écart vu | Correction |
|---|---|
| Coude inox du bas trop serré et 0,3 pouce trop haut | axe refait sur 906, 874, 876 et 877 (rayon 1,5 pouce), manchon coulissant raccourci |
| Gaine de l'alternateur : plongeait trop tôt à l'avant | elle passe derrière la rotule haute et entre dans la cloison noire du capot avant (16,6 ; 2,5 ; s 30,3) ; une côte étroite entre deux larges |
| Fils blancs de la gaine basse trop épais | bande de 0,07 pouce au pas de 0,34 |
| Bulbe trop maigre à la bride | 1,15 à la plaque, 1,235 au plus gros |
| Bride arrière de la vanne deux fois trop épaisse | quatre oreilles comme devant, joint noir mince, plaque inox de 0,11 pouce |
| Support vert : deux douilles fausses | un bloc à encoche ronde ouverte vers l'arrière, joint, contre-plaque |
| Corps du connecteur de l'actionneur trop orange | jaune cadmié |

## 5. Reprise (06:55)

- Contrôle des fichiers : les quatre brouillons se lisent, le remplacement s'applique (60 changements), le fichier commun n'avait pas bougé.
- Gouttes de brasure de la mise à l'air refermées : plus aucune arête ouverte dans les ferrures du caisson.
- Marquage blanc des gaines rouges : il existe bien sur le vrai avion, en long sur la deuxième gaine du coin arrière (877, x 1625 à 1655, y 370 à 500), illisible ; la grande gaine n'en porte aucun sur sa partie visible (874, 906) : je n'en ajoute pas là. Étiquette `marquage_gaine`, texte [E].
- Plaque de l'actionneur : étiquette `plaque_actionneur`, champs vides [E].
- La machine ne donne que deux à six places pour vingt calculs : tout passe maintenant dans un seul Blender (`essais/lance.sh`, `plan.py`, `suite.py`) : forme, construction complète, mise en place, contrôle, cuisson, peinture, rendus.

## 6. Deuxième tour devant les photos (08:02)

Huit rendus `essais/tuyaux/f2/r_v*.png` (forme seule, sans textures) à côté des photos : `c_*.jpg`. Le coude du bas, le U, les deux vannes, l'actionneur, la bride à oreilles, le caisson et le fil de retenue se superposent. Restait :

- la gaine de l'alternateur trop lisse derrière l'actionneur (865g, x 480 à 760) : ses vraies ondes reviennent sur cette longueur et disparaissent là où l'actionneur la cache ;
- les deux durites roses du dessus passent de 22 à 18 côtés, pour le budget des gaines rouges.

Le rose vif des tiges de serrage dans ces rendus n'est qu'une couleur d'alerte de l'outil de forme (il ne connaît pas `vernis_rose`) ; la matière existe dans `finitions.py`.

## 7. Coques fermées partout (08:35)

- `essais/coques.py` compte, sans Blender, les bords libres de chaque pièce. Il en restait 131 dans les pièces que je n'avais que retouchées : 57 raccords du plenum, 38 radiateur d'huile, 14 prises d'air, 10 colliers en V, 8 condenseur, 4 colliers de gaines.
- `neuf5.py`, ajouté à la fin du fichier : `_sans_bord` ferme deux bords jumeaux par une bande, un long ruban par son dessous, un petit bord par un fond ; `_fermees` l'applique à la sortie de six fonctions. Le filet noir du plenum reçoit une épaisseur.
- Résultat : 0 bord libre dans mes seize pièces comptables hors Blender. Les 15 restants sont dans TRESSES (zone des câbles). SORTIES_SEPARATEUR et PLENUM demandent Blender : au contrôle suivant.

## 8. Allègement pour le budget (10:00)

Les tubes et vannes dépassaient les plafonds. Tubes gros diamètre à 26 côtés et vannes à 22 (flèche de facette 0,2 mm) au lieu de 32 ; vis, colliers en V et connecteurs simplifiés. Gardés au tri des faces cachées, essai t2 : tubes 11 941, vannes et colliers 23 424, annelées 14 422, antifeu 11 576, caisson et ferrures 9 100.

## 9. Troisième tour, avec textures (essai t2, 10:15 à 10:43)

Huit vues de la vidéo ouvertes à côté des photos, six gros plans, deux vues de droite. Formes et positions superposées. Relevé et corrigé :

- gaine de l'alternateur : partie lisse encore visible derrière l'actionneur (906, 865g, `p_rotules`) : ondes sur toute la longueur ;
- fil blanc de la gaine à fil blanc en escalier : bande de moins de deux points couchée de biais sur la planche ; elle est maintenant déroulée droite et deux fois plus large sur la planche ;
- fil de retenue du caisson en ligne brisée : un point tous les 4 degrés au lieu de 9 ;
- six blocs avaient des triangles retournés (points presque confondus dans leur contour) : contours nettoyés ;
- pièces voisines aux couleurs fausses (grand conduit blanc, joint du capot) : défaut de l'outil de rendu seulement ; les rendus « avant », faits avec les mêmes pièces, sont justes. Les images du contexte sont maintenant relues dans son propre dossier.

Reste plus sombre que la photo : le dessus du caisson et la tôle vert foncé sous l'actionneur ; matières de la chaîne, non touchées.
