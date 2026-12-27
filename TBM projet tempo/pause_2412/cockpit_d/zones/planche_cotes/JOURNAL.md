# REPRISE (pause demandée le 24/12/2026 à 23 h 39 ; ne rien relancer avant le message « reprise »)

## Fini
- `sortie/` : dernier dépôt complet de **22 h 34 min 14 s**, relu à 23 h 40 (trois cartes 4096 entières, deux fichiers .blend, JSON lisibles, aucun fichier `.neuf`). 26 534 triangles pour 45 000, 176 nœuds. Ses contrôles : 0 face à plus de quatre côtés, 0 double, 0 face nulle, 0 sens contraire, 0 collision à l'arrêt et en mouvement, 0 recouvrement de texture, 0 défaut de livraison.
- Dans ce dépôt, deux fichiers sont en retard : `LISEZMOI.md` (brouillon de 21 h 42) et `images/` (22 h 15).
- `src/` : corrections faites après ce dépôt, **pas encore passées dans Blender ni cuites** : dessous de planche et bord gauche en courbe, PARK BRAKE, roue du levier de train, capots d'ANCILL, MICRO et DUMP, bouton rouge DISPLAY BACKUP, taille des vitres des écrans tactiles, tirette de prise statique. L'aperçu logiciel les monte sans erreur et leurs contours tombent à 1 mm près sur les photos ; collisions, textures et règles de livraison restent à contrôler sur cette version.

## En cours à l'arrêt
- **Socle rond du frein et de la prise statique** (`stele()` dans `src/familles.py`, appelée par `frein()` et `statique()`) : sa face avant est modélisée trop en avant. Rien n'est écrit, `src/` garde l'ancienne forme, complète. Mesures du frein sur la photo E (`travail/socle_mes.py`, à recouper sur 03e), en mm dans le repère du bouton (z' vers le pilote) :
  - pied sur la tôle juste : demi-largeur 14,6, haut 14,7, bas −19,2 ;
  - paroi en retrait de 2,4 mm (demi-largeur 12,2, haut 12,3), reliée au pied par un congé creux ;
  - face avant en creux : z' 4,8 en haut, 5,3 à y' 2, 6,2 à y' −3,4, 7,4 à y' −9,3, 8,8 à y' −16 (aujourd'hui 9,9 partout) ;
  - trou de rayon 9,3 environ ; le cylindre commence à z' 7,9, avec un col plus étroit derrière (rayon 8,6 estimé).
  - Prise statique : même dessin, pied 17,6 / 24,4 / −14,2 ; retrait et face avant à lire sur les photos 05c et D (`travail/cal05c.py`, `travail/sur05c.py`). Vérifier aussi qu'on ne voit pas de vide derrière la tête quand elle est tirée de 15 mm.
- La passe complète demandée à 23 h 21 a été retirée de la file avant d'avoir commencé (`travail/j9.log` est vide, c'est normal).

## Prochaine commande exacte
Corriger d'abord `stele()`, puis comparer (depuis `travail/`) :
`"/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 superpose.py E E_socle -342 -292 -64 -18 bas largeur=1400 gamma=2.3`

Ensuite la passe complète, en tâche de fond, une seule demande dans la file (elle est utilisable telle quelle si on renonce à corriger le socle) :
`cd "/h/TBM 980/TBM 960" && DUREE=2400 bash "TBM projet tempo/cockpit_d/zones/planche_cotes/travail/enchaine.sh" "textes haut range volumes sauve controle" "taille=4096 livre controle allume=sol images=oeil,degivrage ech=48" > "TBM projet tempo/cockpit_d/zones/planche_cotes/travail/j9.log" 2>&1`

Après elle : lire les contrôles, regarder les deux images, prévenir `g3000` de la nouvelle taille des vitres, montrer une ou deux images avec `montre.py` et les copier dans `sortie/images/`, refaire le LISEZMOI (`travail/lisezmoi.py travail/j9.log`), puis rendre le compte final.

## Fichiers à ne pas toucher
- `sortie/` : seule la passe complète y écrit, en une fois.
- `travail/cuisson/` : `socle` en a besoin pour l'occlusion d'ensemble.
- `src/` : cohérent à 23 h 34, tous les fichiers se compilent. `travail/familles_j9.py` et `structure_j9.py` sont des copies plus anciennes (23 h 21) : ne pas les remettre en place.
- `cockpit_d/outils/PAUSE` : c'est le coordinateur qui l'enlève.

## Ce que j'attends des autres zones
- `coque` : réponse à ma note de 22 h 50. Sa garniture et sa casquette passent 25 à 35 mm trop à l'intérieur et cachent CB LIGHT, la moitié de BARO et une rangée de vis à gauche. Pas de réponse à 23 h 40. Mes platines restent à leur place mesurée. Si c'est non : rentrer de 8 mm les vis au-delà de 546 mm (`places.VIS_HEX`) et arrêter les cadres gravés avant x 21,5 (`textes.py`).
- `socle` : une place de calcul (ordre donné à 23 h 12 : `sieges`, puis moi) ; l'occlusion d'ensemble, c'est lui qui la fait.
- `g3000` : rien. C'est moi qui lui dois une note au prochain dépôt : vitres de 129,5 × 79,6 mm, centres à u −27,55 et +164,45, v +1,65 ; coordonnées de texture inchangées (0 à 1).

---

# Journal

24/12 20:10 lecture de la consigne et des releves, tri des photos de reference
24/12 20:16 images de video redressees (03b, 03e, 08b) : ANCILL, MICRO, train, frein, ECS places a 1 mm pres
24/12 20:19 contours des onze toles ecrits dans sortie/contours.json ; notes laissees a volants, planche_centre, g3000, coque
24/12 20:25 regle du coordinateur : je fais aussi toute la peinture des plans bas et colonne, le fond noir jusqu'a la casquette, la levre et le dessous (45 000 triangles au plus)
- 20 h 32 : bibliothèque commune lue ; zone montée avec elle (poussoirs, boutons, touches, vis), gravures écrites (textes, filets, pictogrammes, cellules de voyants).
- 20 h 46 : aperçu logiciel terminé (sans Blender, 5 s) ; plaques comparées aux photos ramenées à plat : places justes, texte de dégivrage, train et pressurisation passés en gras.
- 20 h 50 : vues du TBM 930 du jeu regardées (03, 34, 36, 37) : utiles pour la prise statique et l'horamètre ; nos relevés du 960 gardés partout.
- 20 h 55 : premier passage dans Blender : 167 nœuds, 19 986 triangles en forme basse, 119 s. Creux des vis refaits sans booléen (les booléens échouaient).
- 20 h 57 : passage complet mis dans la file (rangement des textures, contrôles, deux images).
- 20 h 58 : fiches des 41 voyants et noms du kit écrites ; appuis des boutons à double geste (STD, DIRECT-TO) notés en second mouvement.
- 21 h 00 : premier passage complet dans Blender (20 242 triangles, 169 nœuds, deux images, contrôle). Défauts trouvés : 592 faces longues et fines, 7 arêtes de sens contraire, faces confondues dans les prises USB et la lampe du levier.
- 21 h 05 : bourrelet autour des écrans tactiles et bossages coniques des boutons ajoutés d'après la photo A. Lèvre relevée au-dessus de la console, cotes exactes envoyées à `console`.
- 21 h 12 : triangles nuls et faces confondues supprimés à la source, trous du fond noir bouchés (aires de toutes les tôles vérifiées), joints entre les écrans tactiles nettoyés : il reste moins de 60 faces fines, toutes sur des chanfreins.
- 21 h 15 : réponse à `plafond` pour la réglette DRO_010. Une matière par écran tactile, comme demandé par `g3000`. Forme livrée = une position qui vaut 0 (BLEED sur AUTO, FAN sur OFF).
- 21 h 20 : comparaison du frein de parc avec trois photos : textes trop petits d'un quart, corrigés ; arc qui s'épaissit vers ON.
- 21 h 22 : passage complet dans Blender : 23 895 triangles, 176 nœuds, aucune face retournée, aucun doublon, aucune collision en mouvement ; formes basse et haute déposées dans `sortie/`. Première image montrée (`01_volumes_cote_pilote.png`).
- 21 h 30 : capots d'ANCILL, MICRO et DUMP refaits d'après les photos 03b et 03e agrandies : boîte à jupe, deux oreilles plus serrées, ressort entre elles, tête ronde de l'axe (à droite, à gauche pour MICRO). Lampe du levier de train réduite à sa surface visible.
- 21 h 34 : graisse des titres de colonne mesurée sur les photos (quantité de blanc comparée à celle d'un filet) : DISPLAY BACKUP, BARO et SEATS HTRS MASTER passent en gras, CB LIGHT reste maigre. Traits des touches des écrans tactiles ramenés à 1,15 mm.
- 21 h 36 : rangement des textures refait par mon propre programme (`src/serre.py`) : 6,9 px/mm au lieu de 6,4.
- 21 h 39 : second passage complet : 24 009 triangles, aucune collision à l'arrêt ; deux en mouvement (capot d'ANCILL et de MICRO contre la touche à 25 degrés), corrigées en creusant le capot.
- 21 h 44 : tôle noire de fond raccourcie au-dessus de la console (croisement vu par `socle`), réponse donnée à `console`.
- 21 h 48 : teinte de la visserie mesurée sur la photo 03b (gris brun presque neutre), une seule vis à tête cuivrée.
- 21 h 51 : troisième passage : 24 108 triangles, aucune collision, ni à l'arrêt ni en mouvement ; première cuisson d'essai en 2048 (137 s, aucun pixel sans forme haute en face). Reste vu : un filet clair au pli entre la colonne et le bas (fond noir trop court de 2 mm), corrigé.
- 22 h 00 : mots lumineux (OFF, ON, AUTO, MAN, MICRO, MASK, NORM, DUMP) refaits en lettres découpées, hauteur et largeur mesurées sur les photos A et D (4,3 mm de haut) : plus de cartouche noir autour ni de mot coupé. Vis plus rondes, fond des lamages en noir.
- 22 h 02 : passage complet et cuisson 4K mis dans la file.
- 22 h 05 : roue du levier de train refaite d'après la photo E agrandie : joues bombées, creuses au milieu, petit moyeu plat à trou central. Jour de 2,5 mm derrière le joint du bas fermé.
- 22 h 08 : vitre du compteur d'heures passée à l'écran `TBM960_ECRAN_HOR` (page de `g3000`) ; `comportements` prévenu de ne la montrer que pendant l'affichage.
- 22 h 14 : première cuisson 4K finie (327 s) et forme basse texturée déposée : 26 166 triangles, 176 nœuds, aucune collision, règles de livraison sans défaut.
- 22 h 15 : deux images montrées : vue de l'œil du pilote et gros plan sur l'écran tactile de gauche.
- 22 h 16 : faces d'ANCILL, MICRO et DUMP remises au rapport de clarté lu sur quatre photos ; seconde cuisson 4K lancée avec la roue du train, l'afficheur et le fond noir corrigés.
- 22 h 19 : réponse à la question du coordinateur sur les deux surfaces éteintes, photos agrandies à l'appui :
  - afficheur HOUR METER éteint : sur 03a et 03b, rectangle uni, sans aucun chiffre, gris violet, **plus clair** que la tôle (environ 1,3 à 1,8 fois). C'est ce qui est modélisé (nœud `GAU_015`) ; la page à chiffres (`GAU_015_VERRE`) ne se montre que pendant les dix secondes d'affichage.
  - rectangle sous les trois vertes : c'est GEAR UNSAFE, rouge quand il s'allume. Éteint, il est gris beige, un peu plus clair que la tôle (1,3 fois sur 03e, 1,55 sur 03g), avec ses lettres plus sombres au milieu, presque illisibles. Teinte ramenée à ce rapport (elle était trop claire et trop brune). Sur 03e, un liseré sombre reste autour des disques verts allumés : ajouté.
- 22 h 19 : `sortie/` ne change plus qu'en une fois, en fin de cuisson (formes et cartes ensemble, environ 3 s) : la copie d'essai de 22 h 30 ne peut pas prendre deux passages mélangés.
- 22 h 39 : troisième passage terminé, dépôt complet à 22 h 34 : 26 534 triangles pour 45 000, 176 nœuds. Contrôles : 0 face à plus de quatre côtés, 0 double, 0 face nulle, 0 sens contraire, 0 collision (à l'arrêt et en mouvement), 0 recouvrement de texture, 0 défaut de livraison.
- 22 h 40 : réponses aux deux autres points du coordinateur :
  - *Pointes noires sous la planche* : ce sont de vraies pièces de l'avion (bossage de la prise casque côté pilote, et deux goussets de tôle contre les joues de la console), mais mon tracé était faux : goussets 7 mm trop bas, bossage recopié à tort côté droit, tranche en lame. Redessinées d'après cinq photos recoupées : la tôle s'incline de 15,6 degrés vers le nez sous son bord droit, les bords ont un retour de 18 mm, rien d'ouvert, plus rien à droite.
  - *Bord gauche du fond noir* : vérifié avec la forme basse de `coque`. De l'œil du pilote sa garniture recouvre le bord en facettes, mais le décrochement restait visible sous le bout de la casquette. Le bord est maintenant une seule courbe et va jusqu'à x 23,86, derrière la garniture.
- 22 h 45 : prise USB du dessous déplacée de 14 mm et son étiquette ramenée de 13 à 9,5 mm de haut (photos D et E) ; prise casque refaite (bague noire de 17 mm, cœur beige à cinq broches, creux carré) ; RAM AIR refait en boîtier carré à pastille ronde, 15 mm devant la tôle.
- 22 h 50 : la garniture et la casquette de `coque` passent 25 à 35 mm trop à l'intérieur et cachent CB LIGHT, la moitié de BARO et une rangée de vis. Vraies cotes mesurées sur quatre photos et envoyées à `coque` et au `socle`. Mes platines restent à leur place mesurée en attendant la réponse.
- 22 h 51 : quatrième passage lancé (dessous refait, bord gauche en courbe).
- 23 h 01 : ce quatrième passage est retiré de la file avant d'avoir commencé : une seule place de calcul à ce moment-là, je laisse passer les zones qui n'ont pas encore de cartes.
- 23 h 04 : nouveau contrôle, `travail/superpose.py` : les arêtes de ma forme haute dessinées sur une vraie photo, depuis le même point de vue. Panneau de dégivrage, vis, cadres, boutons ECS et socle du frein tombent à moins d'un millimètre. Deux pièces ne tombaient pas juste :
  - *poignée PARK BRAKE* : axe 2 mm trop bas, lame trop épaisse (8,4 mm au lieu de 4,8), marque blanche au mauvais endroit ;
  - *roue du levier de train* : trop large (21 mm au lieu de 16), bande claire de 8 mm au lieu de 6, roue 2,5 mm trop près de la tôle.
- 23 h 21 : les deux pièces refaites d'après deux photos prises de côtés opposés (E et 03e) et revérifiées par superposition : contours confondus à un demi-millimètre près. Marque blanche du frein : sur le bout haut de la lame, elle descend vers le cylindre, comme sur la photo 03e.
- 23 h 22 : passage complet relancé (dessous refait, bord gauche en courbe, frein, roue du train), une seule demande dans la file.
- 23 h 30 : capots d'ANCILL, MICRO et DUMP repris par superposition (jupe de 4,2 mm au lieu de 2,4, embase au ras du cadre, charnière lisse) ; bouton rouge DISPLAY BACKUP plus plat ; vitres des écrans tactiles portées à 129,5 × 79,6 mm (partie allumée mesurée sur la photo D).
- 23 h 32 : côté droit vérifié sur les photos A, D et Q : platines, vis, étiquette RAM AIR, prises USB et colonne à 1 mm près. Seule la tirette de prise statique ne tombait pas juste.
- 23 h 35 : photo 05c calée (écart moyen 0,7 pixel) ; tirette de prise statique refaite : axe 6,8 mm plus haut, tête plus large, socle plus haut. Tête et collerette tombent juste sur 05c et D.
- 23 h 38 : reste un défaut commun aux deux socles ronds (frein et prise statique) : face avant trop en avant. Mesuré, pas encore corrigé (détail dans REPRISE).
- 23 h 40 : pause demandée. Passe en attente retirée de la file avant son départ, aucun processus de ma zone ne tourne, `sortie/` relu et complet.
