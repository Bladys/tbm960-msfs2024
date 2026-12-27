# REPRISE après le contrôle (27/12, 0 h 45 à 1 h 25) : cette partie l'emporte sur la suite
Seul le module `porte_pilote` est reconstruit (65 objets, 153 464 triangles). Rien n'est réuni, cuit, compilé ni vu en jeu. Planche refaite : `planche.png` (photo, copie 6, version refusée de 0 h 23, reprise). Images : `r2/n/`.

## Corrigé (vu sur mes images, hors jeu, couleurs unies)
1. **Prise de main, version 8** (`pieces6_prise.py` ; la 7 est gardée dans `pieces6_prise_v7.py`). La languette naît maintenant SOUS l'arête du montant, 3 mm derrière la face : l'arête file droit de haut en bas. Avance 35,5 mm à gauche et 32 à droite (46 et 42 avant ; fiche 31, tolérance 15 %). Mesuré au pixel sur `r2/n/v24.jpg` (`r2/saillie.py`) : saillie / largeur visible du montant 0,31 (0,37 à 0 h 23 par la même méthode), saillie / bord oblique 5,9 % (7,4 avant). Vrai 960, points lus à la main : 0,30 (image 24), 0,33 et 5,3 % (image 02). À droite, `v20.jpg` : 0,26 et 4,6 % (0,37 et 6,7 avant), contre environ 0,28 lu sur l'image 20. Je n'ai donc pas réduit davantage. Lèvre 10 mm (12 avant), angles arrondis sur 40 mm (20 avant), bout bas à 32 degrés. Place des doigts : 41 mm jusqu'au plan de la glace, 20 mm de creux depuis le bord libre (18 à droite).
2. **Cran sous la languette** : c'était l'ébrasement ordinaire, à arête sèche (9), lu comme une seconde plaque, et son passage brusque à l'arrondi du coin (34). L'arrondi du montant passe à 15 et file en pente continue jusqu'au pied de la languette (`BORD_M`, `oblique()`, `cloche()` dans `pieces6_fente.py`). Le bec a disparu, à gauche et à droite.
3. **Étiquette** : redressée. Ligne vue du siège à environ 20 degrés au lieu de 42 ; tournée davantage, la perspective couche les lettres (`REDRESSE`, 0 à 1, réglé à 0,62). Toujours 33 x 24 mm.
4. **Capot** : la languette de métal qui traversait le cuir était le nez de `PP_SEUIL` ; il s'arrête maintenant avant la joue du capot (`MARCHE_A`, `pieces6_mecanisme.py`). Doublure noire : 0 point devant le cuir sur 102 000 (elle suit les mêmes hauteurs que lui). Dessus un peu plus rond (10,7 mm au lieu de 8,6), joint piqué horizontal comme sur la photo 10 à la place de la couture verticale.
5. **Fente ouverte**, 18 x 0,04 mm, au bout bas de la languette gauche, vue pendant la reprise (tri des faces avant soudure ; je n'ai pas vérifié si la version de 0 h 23 l'avait). Fermée ; aucune arête libre hors des deux bords normaux.

## Rejeté ou nuancé, avec la raison
- **« Creux » dans le coin avant bas** : pas de cuvette. La profondeur croît tout le long de chaque coupe, du bord de l'ouverture vers la glace, sur les deux portes (`r2/iso.py`, plus petit pas +0,29 mm). Le long du contour, elle varie de 0,6 mm au troisième rang, avec trois changements de sens à gauche. La forme est une selle, comme le dit le contrôle, et un essai sans recul, à arrondi 30 constant sur le montant et le coin (`BORD_M` = `BORD`, la barre du bas restant à 9), donne les mêmes anneaux de zébrures : la selle vient du coin arrondi lui-même. **Mais la teinte sombre reste visible** au cadrage du contrôle (`r2/coin_soleil.jpg`, à gauche 0 h 23, à droite la reprise) : le bec et le bord brusque ont disparu, la zone tournée vers le bas reste plus sombre. À confirmer en jeu.
- **Capot « caisse de 41 cm »** : réel, mais l'échelle repliée monte presque aussi haut ; un coussin bas la laisserait à nu. Ouvert vers le dehors, forcément : l'échelle bascule par là. Le garder ou l'enlever est un choix de l'utilisateur ; le coordinateur a écrit de le garder.
- **Coque et `reunion.sh` non modifiés** : volontaire, ce sont des fichiers d'autres équipes. Pour ne rien oublier, tout tient en une commande : `poser_porte.sh` (pas lancé).
- **Poche des doigts vue du dehors** : à juger en jeu, avec les ombres. **Joint noir plus large en haut du montant** : réel, pas fait.

## Contrôles
- Ouverture de la porte, 33 positions de 0 à 100 %, module neuf contre avion assemblé (`r2/ouv1.txt`) : garniture, languette, étiquette et capot ne touchent rien, sauf l'occulteur invisible du poste, que la garniture coupe porte fermée ; la copie 6 le coupait déjà, davantage (`r2/ouv0.txt`). Jeu mini de la garniture dans la baie : 0,45 mm, le même qu'à 0 h 23.
- Échelle et cordons contre le capot, 81 positions (`w/cap.py`) : échelle 2,4 mm au moins, cordons 22 mm, garniture de porte 0,9 mm. Siège au repos : 0,6 mm.
- Garniture et montant droit : 0 face retournée, 0 face nulle. Capot : 1 face retournée, un éclat de 0,2 mm de large contre la paroi, déjà là avant, et 10 faces nulles au bord du dessus. `PP_SEUIL` : 1 face retournée dans une joue (avant : non comparé).

## Fichiers changés dans la reprise
`refonte/porte6/src/pieces6_prise.py`, `pieces6_fente.py`, `pieces6_porte.py` (capot), `pieces6_mecanisme.py` (`MARCHE_A`), `pieces6_prise_v7.py` (nouveau) ; `montage/fus/modules/mod_porte_pilote.*` ; `porte/poser_porte.sh` (nouveau) ; `porte/r2/`. Sauvegardes : `refonte/porte6/avant_montage/porte_reprise_0h45/`.

## À lancer, jeu fermé (remplace la liste plus bas)
```
cd "/h/TBM 980/TBM 960/TBM projet tempo"
bash refonte/retours_copie6/porte/poser_porte.sh      # branche construire6.py et repose la platine du copilote ; à relancer après toute livraison de la coque
bash refonte/porte6/reunion.sh
# refaire l'inventaire refonte/porte6/montage/semis6.py, AVANT de cuire
bash refonte/porte6/cuissons.sh P
bash refonte/porte6/cuissons.sh C
# puis E et les autres lettres que la réunion annonce ; relancer reprend.sh SANS SANS_EXPORT=1 pour la platine
```

## Reste
- Vue du siège, la prise se lit doucement : son bord mord à peine sur le joint noir. C'est le prix de la taille demandée ; l'ombre cuite dessous doit la marquer, à juger en jeu.
- Joint noir de porte plus large en haut du montant ; siège avancé à fond (+70 mm) qui entre dans le capot : inchangés.
- Budget : 153 464 triangles, 1 647 de plus qu'à 0 h 23.
- Aux deux bouts de la languette, un fil clair d'un pixel suit la silhouette en gros plan (reflet rasant ; le pli a des normales à plus de 60 degrés de leurs faces sur 35 coins à gauche, 23 à droite). À regarder en jeu.
- `poser_porte.sh` n'a jamais été lancé : seulement relu et vérifié par `bash -n`.

---
# Porte du pilote et paroi du copilote : retour sur la copie 6 (26/12, 22 h à 0 h 25)

Rien n'est assemblé, cuit, compilé ni installé. Seul le module `porte_pilote` est reconstruit (65 objets, 151 817 triangles ; 64 et 145 410 avant). Planche : `planche.png`. Les images « après » viennent du module reconstruit, rendues hors jeu, en couleurs unies, sans ombre cuite.

## Fait
1. **Prises de main (version 7), d'après le vrai 960 N1253C** (`refs/video_n1253c`, images 02, 24, 20). La version 6, avec sa poche ouverte côté cabine, est abandonnée. Plus aucune ouverture dans la face du montant : une languette moulée prolonge cette face vers la vitre. Trapèze de 200 mm hors tout, avance de 46 mm depuis le bord de l'ouverture, soit 24 mm au-delà du bord de la glace ; 12 mm d'épaisseur, bord rond, face en léger creux de 0,7 mm. Les doigts passent derrière, dans une poche sombre : 32 mm libres jusqu'au joint de la glace. **Écart à la fiche** : elle donne une avance de 6 % du bord oblique (31 mm). Notre ébrasement en couvre déjà 22 ; à 32 mm d'avance la languette ne se voyait presque pas contre la glace (essayé). Pour la réduire : `AVANCE` dans `pieces6_prise.py`.
   - Contrôle du maillage (garniture de porte et montant droit) : 0 face retournée, 0 face nulle, aucune arête ouverte hors des deux bords normaux.
   - **Copilote** : la même, ajoutée sur le montant droit fixe (186 mm, avance 42 mm).
2. **Étiquette HANDLE HERE** : 33 x 24 mm (plus une pointe de 5 mm), soit un peu moins de la moitié du montant (66 à 71 mm). Entière, à plat sur la face cabine, au-dessus de la languette, lisible depuis le siège.
   - **Voyants verts** : trois du haut à 11,5 mm (16 avant), un sixième du montant ; liseré gris d'environ 1 mm qui dépasse de 0,12 mm, disque à 1 mm sous la face. Toujours rayés verts. Le quatrième (bas de porte) reste à 25 mm.
   - Le trou, tracé sur la carte courbe de la peau, est un peu ovale : la bague et le disque prennent maintenant sa forme. En très gros plan il reste un croissant beige de 0,2 mm dans le puits, invisible depuis le siège.
3. **Coin bas** : la plaque des limites avait deux lignes avalées par son pli et « FLAPS DOWN » haché ; elle est maintenant déroulée sur la feuille, tout se lit.
   - **Fente d'air du coin de vitre (DEMANDE_FENTE.md)**, nouveau fichier `pieces6_fente.py`. Elle est maintenant dans l'ébrasement, parallèle à l'arrondi : axe à 16,5 mm du joint, 78 x 8 mm, bouts ronds, fond noir fermé à 10 mm. Plaque en gélule accolée au joint, en relief de 1,3 mm, coins arrondis ; lèvre ronde de 2 mm côté face, pente douce de 6 mm côté vitre. Même pièce à la vitre droite (`PP6_MONTANT_D`).
   - **Bords doux** : l'arête du coin avait 3 mm de rayon, elle en a 26 à 29 à gauche et 24 à 25 à droite (demande : 25 à 35). Chant avant de la porte : rayon 5 mm au lieu de 2,5 ; il revient à 2,5 au joint de ceinture et plus haut sur le montant.
   - Derrière la fente gauche, la pièce la plus proche est à 11,8 mm ; à droite, dans le module, à 10,8 mm.
4. **Capot rembourré** `PP6_CAPOT_MARCHEPIED` (cuir, 1 506 triangles), fixe, solidaire du seuil, ouvert vers le dehors. 81 positions de l'animation PORTE_PILOTE contrôlées avec `w/cap.py` (pas `ouvre.py`, qui ne compare que l'avion assemblé) : échelle à 2,7 mm au moins, garniture de porte à 0,9 mm, cordons à 22 mm. Durée et noms de l'animation inchangés.
5. **Marques noires du copilote** : c'est `DIV_002`, la platine des prises de casque, posée contre l'ancienne paroi. `pieces6_porte.retouche_prise_droite` la repose à plat sur la paroi neuve. Essayé sur une copie ; le fichier de la coque n'est PAS modifié.
6. **Fente noire au-dessus de l'accoudoir (m2.jpg)** : pas de défaut de forme. Sans l'ombre cuite, le joint est fin et régulier. C'est l'ombre de la planche de textures : à recuire.

## Fichiers changés
- `refonte/porte6/src/pieces6_prise.py`, `refonte/porte6/src/pieces6_porte.py`
- `refonte/porte6/sortie/decors/pp_etiquette_prise.png`
- `refonte/porte6/montage/fus/modules/mod_porte_pilote.{blend,json,log}`
- nouveaux : `refonte/porte6/construire6.py`, `refonte/porte6/src/pieces6_fente.py`, `refonte/porte6/src/pieces6_prise_v5.py` et `_v6.py` (anciennes versions), `refonte/retours_copie6/porte/pose_prise.py`
- sauvegardes : `refonte/porte6/avant_montage/porte_copie6/`. Les fichiers `*_v7a.*` sont la première version de la languette (0 h 00 environ). Je n'ai PAS copié `pieces6_fente.py` ni le module de 23 h 12 avant de les modifier : la version avec fente et ancienne prise se refait avec `pieces6_prise_v6.py`.
- **Deux erreurs de ma part** : (a) à 23 h 12 j'ai écrasé la sauvegarde du module `mod_porte_pilote` d'origine (17 h 40). Ses sources sont sauvegardées : il se refait en 5 minutes, voir `LISEZMOI.txt` du dossier ; `mod_porte_pilote_avant_fente.*` est la version de 23 h 06. (b) à 23 h 20 j'ai reconstruit `mod_cabine_parois` par erreur ; l'original de 17 h 37 est remis, contrôlé à l'octet près.

## À lancer, dans l'ordre (jeu fermé)
```
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
# 1. la réunion doit passer par construire6.py, sinon la plaque des limites reste hachée (pieces6_prise n'est jamais importé à la réunion)
cp -p refonte/porte6/reunion.sh refonte/porte6/avant_montage/porte_copie6/
sed -i 's#bl "$SF/construire_fus.py"#bl "$W/porte6/construire6.py"#' refonte/porte6/reunion.sh
# 2. platine du copilote (sans effet la deuxième fois), APRES toute nouvelle livraison de la coque
cp -p cockpit_d/zones/coque/sortie/coque_bas.blend refonte/porte6/avant_montage/porte_copie6/
LIMITE=300 bl "H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/pose_prise.py" "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/sortie/coque_bas.blend"
# 3. réunion puis cuissons ; P et E sont touchées par ce travail, les autres selon les lettres que la réunion annonce
bash refonte/porte6/reunion.sh
#    refaire ICI l'inventaire refonte/porte6/montage/semis6.py, AVANT de cuire
bash refonte/porte6/cuissons.sh P
bash refonte/porte6/cuissons.sh C      # paroi droite PP6_*_D : atlas C
# 4. suite3.sh garde l'ancien export du poste (SANS_EXPORT=1) : pour la platine, relancer reprend.sh SANS cette variable
```

## Reste
- Budget : le module fait 151 817 triangles avant allègement (146 267 à 23 h 06, avant la languette et la fente). Le cahier du 26/12 parlait de 56 000 pour la porte : déjà dépassé avant. L'export plafonne PORTES à 250 000 sommets au niveau 0 (`decoupe.PLAFOND`) ; compte après export pas vérifié.
- Le joint de porte ne s'élargit pas en haut du montant comme sur le vrai avion (fiche, point 4) : pas fait.
- La paroi du copilote porte maintenant les prises de casque, que le vrai avion de la vidéo ne montre pas (fiche, point 14) ; gardées, le coordinateur les a validées.
- Rien n'a été vu dans le jeu. Grain, ombres et étiquettes finales : après cuisson.
- Porte ouverte, le capot reste debout sur le seuil derrière l'échelle, haut d'une trentaine de centimètres au-dessus du seuil : le pilote l'enjamberait. Le rendre solidaire de la porte ferait passer le capot à travers l'échelle.
- Sur le vrai TBM, l'échelle est visible porte fermée (refs/15, d'après la note de `habille_marchepied`) : le capot suit la photo 10, c'est au choix de l'utilisateur. Pour le retirer : enlever la ligne `aj(capot_marchepied...`.
- Siège avancé à fond (+70 mm) : l'assise entre dans le capot ; elle entrait déjà dans l'échelle avant. Au repos, elle n'y touche pas (0,6 mm).
- La garniture de porte garde deux tons, comme le vrai 960 ; la photo 04 (930) montre une seule pièce claire.
- L'ouverture de la porte (81 positions) a été contrôlée avec la version 6, pas refaite avec la languette, la fente et les bords doux : elles sont dans l'ouverture de la glace, loin du chant de la porte. À repasser dans `ouvre.py` après l'assemblage.
- Depuis le siège, le joint noir du jeu de porte, vu par la tranche le long du chant avant, apparaît en pointillé sur mon rendu ; à regarder en jeu.
