# Lumière enregistrée de l'intérieur : journal (27/12/2026, repris, fini à 2 h 47, après le refus du contrôle)

Rien n'est posé, compilé ni installé. Tout a été essayé dans des copies, sur les formes de la copie 6 (fus1.blend de 17 h 46), avec des cartes d'essai en 2048. La cuisson finale en 4096 reste à faire avec `tout.sh`. Image : `planche.png` (colonne « après » = essai `final9`).

## Les neuf défauts du contrôle
Aucun n'était faux. Six sont corrigés (1, 2, 4, 5, 6, 7 ; pour le 2, il reste une petite marche mesurable au joint même), un l'est en partie (8), deux sont des défauts de forme, hors de mes fichiers (3, 9).

**Cause des points 1 et 2, prouvée.** La lumière calculée est continue à travers les joints. C'est mon lissage, large de 22 mm, qui mélangeait le bord glissé sous la pièce voisine (presque noir, invisible) au bord éclairé : 0,72 au lieu de 0,93 en haut du pare-brise. Il faisait aussi un liseré sombre au plafond, que personne n'avait signalé.
- Correction A, `lisse_lumiere` dans `ensemble.py`, utilisée aussi par `ensemble_fus.py` : lisse sans traverser un saut franc. Seule, elle ramène les joints à 7,8 % de médiane, ce qui ne suffit pas aux pieds (12,8 %) ni au sol (18,6 %).
- Correction B, `refonte/porte6/src/raccord_lumiere.py` (neuf) : au joint, les deux côtés vont à leur moyenne ; la correction s'éteint entre 3 et 10 cm et ne dépasse pas 30 %. **C'est une retouche, pas un calcul de lumière.** Elle touche 1,9 % de la carte de la coque et 0,9 % de celle des parois. Elle égalise la bande de 6 à 21 mm : plus large (8 à 30), elle créait aux pieds une petite marche inverse au joint même ; plus étroite (4 à 14), la bande de 8 à 30 mm repassait au-dessus de 10 %.
- Le lissage plus fin laissait voir du grain au plancher : les cuissons de lumière passent à 256 échantillons (poste) et 512 (fuselage).

| n° | défaut | état |
|---|---|---|
| 1 | haut du pare-brise et du montant | **Corrigé** : 1,6 % et 4,8 % ; aucun joint au-delà de 10 %. En gros plan, dans l'ombre seule, l'arête arrondie du montant fait un liseré clair irrégulier de 1 à 3 pixels : elle est vraiment éclairée, l'ancien flou la cachait ; à peine visible au ciel. Quatre joints sur cinq du montant sont entre deux couleurs différentes (beige et noir) : écartés, ce ne sont pas des cassures d'ombre |
| 2 | creux des pieds | **Corrigé dans la bande du critère** : 4,7 %, 3 endroits sur 28 au-delà de 10 %, dans une zone très sombre (0,2 à 0,3). Tout contre le joint (2 à 8 mm), l'écart reste de 29 %, comme à l'essai refusé (26 %) : c'est le trait sombre du joint. De 8 à 14 mm : 3,4 %. Prolongé au joint sans ce trait : 12,2 %, au-delà de la limite (voir Mesures) |
| 3 | dents de scie en haut du montant | **Réel, pas corrigé ici.** L'escalier est déjà dans la couleur seule, sans aucune ombre, copie 6 comprise : c'est la forme. L'équipe des parois l'a en point 1 de `parois/DEMANDE_PAROIS.md` |
| 4 | sol du poste / moquette | **Corrigé** : 0,75 / 0,75. La moquette est un carreau répété, elle ne peut pas changer : le plancher du poste fait tout le chemin, par un dégradé de 10 cm au plus. C'est une retouche, pas une lumière calculée ; pas de bande visible au ciel |
| 5 | témoin gardé après une panne | **Corrigé** : les témoins tombent avant de commencer. Essayé : `refait=4`, panne, relance sans mot : repart à 4 |
| 6 | LETTRES et cuissons.sh hors de l'empreinte | **Corrigé** : un témoin par planche. Ajouter D ne recuit que D ; une panne à G garde C et P |
| 7 | rien n'est sauvegardé | **Corrigé** : chaque étape copie ce qu'elle va écraser dans `lumiere/avant_tout/<date>/<étape>`, et s'arrête si la copie échoue. Environ 0,6 Go par passage complet. `lumiere_mobiles.py` écrase toujours sa propre sauvegarde (`socle/ensemble_avant_*`) à chaque passage : je n'ai pas le droit d'y toucher, l'étape 3 garde donc la sienne, datée |
| 8 | « après » pas fidèle | **En partie.** Console et planche centrale sortent maintenant du vrai `lumiere_mobiles.py`, non modifié ; le contact de la coque est celui de la copie 6 (l'essai précédent avait pris celui, plus récent, de l'équipe casquette). Restent composées : les planches C, P, G, en 2048 |
| 9 | pointillés clairs au sol | **Réel, pas corrigé ici** : le plancher du poste finit à a -151,600 et la moquette commence à -151,620. On voit à travers une fente de 0,5 mm. `cockpit_d/integration/outils/cabine.py`, modifié à 2 h 17 par une autre équipe, traite cette fente ; pas vérifié par moi |

## À savoir d'abord : le poste devient plus sombre par endroits
La correction de `cockpit_d/socle/ensemble.py` assombrit de plus de 0,10 entre 6 et 24 % des pixels de chaque zone du poste (coque 24 %, côtés de planche 20 %). Au regard des vues au ciel : surtout le fond du creux des pieds et les palonniers ; dos des sièges avant, à peine visible. Mesuré : dos des sièges signalé sombre sur 1 000 cm² par siège, contre 30 avant. C'est plus juste, mais la plainte d'origine portait sur des endroits trop sombres : à juger dans le jeu. Pour adoucir, relever `MINI` (0,16) dans `ensemble.py`.

## Un défaut de mesure trouvé en route
`ombres.py` lisait la distance à l'œil comme une profondeur : les points étaient faux loin du centre de l'image (jusqu'à 1,10 m pour une pièce qui s'arrête à 0,63 m). Le défaut existait dans l'outil d'origine. Les surfaces « suspectes » publiées avant le 27/12 à 0 h 25 sont donc fausses, et mes premiers chiffres de joints aussi. Tout a été refait après correction.

## Mesures
106 joints poste/fuselage de même couleur, vus de près, bandes de 8 à 30 mm : écart médian, puis part au-delà de 10 %.

| | copie 6 | essai du soir | essai refusé | après |
|---|---|---|---|---|
| haut du pare-brise (23) | 13,9 % / 83 % | 14,3 / 83 | 19,1 / 91 | **1,6 / 0** |
| montant (1) | 14,4 | 20,7 | 25,6 | **4,8** |
| pieds (28) | 47,1 / 100 | 51,8 / 100 | 17,6 / 82 | **4,7 / 11** |
| sol (10) | 24,7 / 100 | 24,7 / 100 | 17,3 / 70 | **1,8 / 0** |
| plafond (44) | 0,4 / 16 | 0,4 / 0 | 1,8 / 0 | **0,1 / 0** |
| tous (106) | 14,7 / 61 | 13,0 / 55 | 9,8 / 49 | **0,8 / 3** |

`ombres.py`, 36 vues sur 36, 136 joints, écart médian (et part au-delà de 10 %) :

| lecture | copie 6 | essai du soir | essai refusé | après |
|---|---|---|---|---|
| bandes de 8 à 30 mm (critère demandé) | 14,3 % (58) | 11,8 % (52) | 9,2 % (49) | **0,8 % (5)** |
| prolongée au joint, sans le trait de contact | 16,4 % (60) | 15,6 % (54) | 11,6 % (55) | **1,3 % (17)** |
| prolongée au joint, trait compris (ancienne lecture) | 18,2 % (74) | 17,2 % (62) | 12,5 % (59) | 15,3 % (67), **MANQUE** |

La dernière ligne empire et `ombres.py` l'affiche toujours. Elle est faussée par le trait sombre du joint : au plafond, les deux côtés valent 1,00 et la droite tombait à 0,66. La deuxième ligne, ajoutée à la reprise, écarte ce trait.
**Aux pieds, la deuxième lecture reste au-delà de la limite** : 12,2 % de médiane, contre 7,3 % à l'essai refusé. La lumière y monte vraiment d'un côté à l'autre ; égaliser les bandes laisse une petite marche au joint même. Dans les images, le dégradé passe le joint sans cassure visible.

Autres contrôles : ceintures SIE_013, rouge médian 0,23 à 0,69 ; SIE_002, caché, reste à 0,03 ; silhouettes 264 en copie 6, 250 à l'essai refusé, 256 maintenant.
Images regardées en grand : pieds des deux côtés, ceintures, plafond, haut du pare-brise, montant, sol. Je n'y vois plus de cassure d'ombre. Un filet clair d'un pixel reste au pied de la paroi, des deux côtés, dans l'ombre seule ; à peine visible au ciel, plus étroit qu'en copie 6. Le joint du plafond est un trait fin et continu, là où la copie 6 avait des pointillés.

## Les six points
1. **Lumière d'ensemble du fuselage** : `refonte/porte6/src/ensemble_fus.py`. Même ciel, fond, référence et formule que le poste. Porte fermée ; ce qui n'est bouché que par la porte garde son ombre propre ; leviers sans ombre ; pièces dépliées non touchées. Fondu gardé de a -135 à -165. Porte ouverte : vues du cadre et de la porte regardées à l'essai précédent, pas de bande noire ; pas refaites depuis la reprise (la carte des portes n'a bougé de plus de 0,10 que sur 0,3 % de ses pixels, tous plus clairs).
   Un défaut à moi, corrigé : le facteur débordait sur la porte de cabine, qui partage la planche P (0,96 contre 0,13).
2. **Refaire la lumière du poste.** Le semis6 de 18 h 09 ne change rien : le script d'origine relancé ce soir redonne les cartes de 17 h 52 (0,0 % de pixels à plus de 0,10). Il faut quand même la refaire, pour deux autres raisons :
   - le script d'origine, à 20 échantillons, lisait 18 à 35 % des pixels couverts comme vides (aucun rayon n'avait trouvé de lumière) et leur donnait la valeur, plus claire, d'un voisin. Preuve : le même script à 512 échantillons s'assombrit lui aussi, de 3 à 17 % des pixels ;
   - les écrans neufs (`ecrans6.npz`) changent 0 à 9 % des pixels.
   Commande : étapes 1, 3 et 4 de `tout.sh` (elles se font toutes seules).
3. **Ceintures** : pas de double compte du contact. Le dessus et le dessous de la sangle partagent les mêmes pixels, et la cuisson gardait la dernière face écrite, le dessous collé au siège. `ensemble.py` cuit maintenant dans les deux ordres et garde la face la plus éclairée. Rien corrigé sur SIE_006.
4. **Plafond** : les deux ovales et les rectangles à côté des boîtiers étaient l'ombre des masques et boîtiers de l'ancien poste (lettre K). Son retrait, déjà fait par le coordinateur, suffit. L'intérieur des boîtiers reste sombre, c'est un creux.
   Haut du montant central : même mécanisme. Cinq pièces de la cabine que l'intégration remplace par celles du poste (VITRE_PB_MONTANT_INT, VITRE_PB_CADRE_INT, VITRE_PB_DEGIVRAGE, CABINE_PLANCHER_POSTE, CABINE_RAILS_POSTE) faisaient encore de l'ombre dans `cuire_fus.py`. Sans elles, l'ombre propre passe de 0,09 à 0,87 à cet endroit, et rien ne s'assombrit. Corrigé (`REMPLACEES=0` rend l'ancien calcul).
   Il reste là un **bord en dents de scie** entre CABINE_PAROIS et CABINE_FOND_TOLE, devant l'œil du pilote en gros plan. C'est une forme, elle se voit même un peu mieux maintenant que la bande est claire : à reprendre par l'équipe des parois.
   Bouts des pare-soleil et SUP_030 : **non corrigé**. Le sombre est surtout dans l'ombre propre des zones : SUP_030 0,28 (zone plafond, puis lumière 0,43), SUP_032 0,49 (zone coque, puis lumière 0,98). À voir par les équipes de ces deux zones ; je n'ai pas cherché si cette ombre est fausse.
5. **Grain** : ombre propre des planches C, P, G, S, T en 640 échantillons au lieu de 160, puis lissage îlot par îlot (`lisse_ao.py`). Parois en 4096 : 5,75 à 0,37 sur 255. Portes et meubles vérifiés en 2048 seulement (1,4 et 1,9) ; sièges et escalier pas essayés.
6. **`ombres.py`** : positions corrigées, marches entre pièces voisines, silhouettes, cartes d'essai, 36 vues sur 36 (une vue sans faute n'était pas comptée comme faite). Ajouté à la reprise : une lecture au joint qui ignore le trait de contact. Il signale encore le creux des pieds et le dos des sièges avant, sombres à cause de la lumière d'ensemble : une liste à regarder, voir « À savoir d'abord ».

## Fichiers
Changés, originaux dans `refonte/porte6/avant_montage/lumiere_copie6/` : `cockpit_d/socle/ensemble.py`, `refonte/avion/src/fuselage/cuire_fus.py`, `refonte/porte6/ombres.py`, `refonte/porte6/ombres_tout.sh`.
Neufs : `refonte/porte6/src/ensemble_fus.py`, `refonte/porte6/src/raccord_lumiere.py`, `refonte/avion/src/fuselage/lisse_ao.py`, et ce dossier.
Versions d'avant la reprise, au même endroit : `*_v2_avant_reprise.*` (ensemble, ensemble_fus, ombres, tout, planche, journal). Outils et essais de la reprise : `lumiere/reprise/`.
Attention : `ensemble.py` corrigé sert aussi à `console/lumiere_mobiles.py`.

## Lancer
Avant, dans l'ordre : équipes fermées, `montage.sh`, `reunion.sh`, zones recuites (pour la console : `console/suite.sh cuit`).
1. `bash refonte/retours_copie6/lumiere/tout.sh` : environ 1 h 10 (estimation : durées de la copie 6, ombre propre comptée quatre fois plus longue). S'arrête avant la pose.
2. `bash refonte/retours_copie6/lumiere/tout.sh pose` : pose, intégration, export (`console/suite.sh export`), mesure des 36 vues. Ne compile et n'installe rien.

`etat` dit ce qui manque, `sec` montre les commandes, `refait=5` refait depuis l'étape 5. Relancer la même commande reprend là où elle s'est arrêtée. Il refuse de partir si le jeu tourne, à chaque étape ; il n'arrête pas une étape déjà partie si le jeu s'ouvre au milieu.
- Si la réunion annonce que la planche D a changé : `LETTRES="C P G S T D"` devant la commande.
- Si une pièce fixe neuve est ajoutée devant a -150, son nom doit entrer dans `montage/semis6_entieres.json`, sinon elle ne fait pas d'écran. L'étape 1 affiche les pièces « ignorées » : lire cette liste.
- Étape 7 : elle calcule le raccord des joints, donc après toute recuisson de la coque il faut la refaire. Un raccord qui ne va plus avec la carte de lumière est ignoré, et la pose s'arrête en le disant.
- Ne pas repasser `ensemble.py` sur console et planche_centre après l'étape 3.

Vérifié pour `tout.sh`, avec des étapes factices : enchaînement, reprise après panne (étapes 4 et 7, planche G), LETTRES allongé, refus de pose, refus avec un simulateur simulé. Outil : `lumiere/reprise/tout_factice.sh` (`essai_sec/tout_sec.sh` est dépassé). La sauvegarde a été essayée sur de vrais fichiers, copie impossible comprise ; l'annonce d'un raccord périmé, par le même chemin que l'export. **La chaîne réelle n'a jamais tourné d'un bout à l'autre.** Les calculs des étapes 1 (écrans seulement, pas semis6), 3, 4, 5 et 7 ont tourné sur les copies ; de l'étape 2, seulement l'ombre propre (C en 4096, C, P et G en 2048) ; 6, 8 et la pose, jamais.

## Attention aux copies
`lumiere/projet_soir`, `projet_final5` à `projet_final9` sont des liens physiques vers `cockpit_d/integration/final/projet` : ne jamais écrire dedans en place.

## Reste
- La cuisson finale en 4096, puis un contrôle dans le jeu : aucune de ces images ne vient du jeu.
- Bord en dents de scie du haut du montant central (forme), SUP_030 et bouts des pare-soleil (ombre propre des zones plafond et coque).
- L'assombrissement du poste, à juger dans le jeu.
- Fente de 0,5 mm au sol (point 9) : à regarder après la prochaine intégration.
- Creux des pieds : trois endroits au-delà de 10 %, et le trait sombre au joint même.
- Vues porte ouverte : pas refaites.
- `socle/ensemble` mélange en ce moment des cartes de 17 h 52 et de 23 h 46 : ne pas exporter avant les étapes 3 et 4.
