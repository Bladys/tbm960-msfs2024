# Journal de la zone `sieges`

## REPRISE (pause demandée le 24/12 à 23 h 40)

**Dernière version complète, dans `sortie/`** : celle de 21 h 54 (`sieges_bas.blend`, trois cartes 4K, `mouvements.json`, `gravures.json`, `voyants.json`, `controle.json`), forme et cartes vont ensemble. Après l'arrêt, cartes et fichiers JSON relus sans erreur ; les `.blend` n'ont pas été rouverts, mais ils n'ont pas changé depuis que `socle` a assemblé celui des sièges (22 h 14 à 22 h 38). `sieges_haut.blend` est de 22 h 06. Elle n'a pas encore ce qui a été fait depuis.

**Fini dans `src/` et `travail/`, pas encore livré** : sangles ventrales refaites, assise affinée, masques et petit boîtier repris, casque, épaule du dossier arrondie, 43 normales retournées corrigées, 10 textes enfoncés remontés. Rangement fait (4,04 px/mm, 389 îlots, 0 superposé, 44 612 triangles hors gravures), peinture faite, ombres des groupes 1 à 8 faites.

**En cours à l'arrêt** : ombres des groupes 9 à 14, puis réunion, cartes 4K, assemblage Blender. Arrêté avant toute écriture dans `sortie/`.

**Prochaine commande exacte** (une seule demande dans la file, environ 15 min) :

    cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src"
    DUREE=2700 bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" bash chaine_reprise.sh

Ensuite :

1. Regarder `sortie/images/v4_avant.png`, `v4_oeil.png`, `sortie/controle.json`, `travail/v4.log` ; montrer une image avec `montre.py`.
2. `DUREE=2400 bash …/outils/tour.sh bash chaine_fin.sh` : autres vues, essai de toutes les positions contre les voisins (`travail/voisins.log`), forme haute resculptée et `sieges_haut.blend`.
3. `python bilan.py ecrit` : termine `sortie/LISEZMOI.md` à partir de `LISEZMOI.md.brouillon`, à effacer ensuite.
4. `socle/livraison.py -- sieges`, puis compte rendu final.

**À ne pas toucher avant la fin de `chaine_reprise.sh`** : dans `src/`, tout ce qui donne la forme ou la peinture (`noyau`, `cuirs`, `siege`, `sangles`, `masque`, `casque`, `quincaillerie`, `finitions`, `construire`, `relief`, `peinture`, `occlusion`, `compose`) ; dans `travail/`, `basses.*`, `noeuds.*`, `rangement.json`, `textes.json`, `mouvements.json`, `peint_*.npy`, `ao_*.npz`. Sinon tout est à refaire avec `chaine_tout.sh range v4` (environ 30 min).

**J'attends** : de `coque`, l'extincteur `DIV_004` 6 à 8 mm plus près de la paroi (il touche l'assise droite, siège avancé à fond seulement) ; le trou du petit boîtier est percé dans son dépôt de 23 h 09, à vérifier avec `voisins.py`. De `comportements`, avance du siège à 70 mm au lieu de 75 et nœud fixe `SIE_CASQUE` (écrit chez eux à 22 h 36).

## Journal

- 20 h 08 : consigne lue en entier ; faits (photos ch. 3.10, 3.13, 3.15, 4 ; commandes ch. 4 zone 9), figures du manuel et photos des sièges lues ; agrandissements de travail dans `refs/`.
- 20 h 14 : photo beige du guide 2025 (01d) calée sur 21 points connus de la planche (écart 2,5 pixels) ; assise, coutures, ruban et épaule mesurés ; dos des sièges mesuré sur EB237653.
- 20 h 22 : noyau de géométrie (`src/noyau.py`) et formes tendues de cuir (`src/cuirs.py`) : assise, dossier, coque, appuie-tête.
- 20 h 28 : message à `coque` : rails, place des sièges, trous des masques.
- 20 h 34 : ceintures posées sur le siège (deux harnais tendus sur le dossier, deux ventrales, sangle du milieu, boucle ronde), calculées sur la surface exacte du cuir.
- 20 h 48 : châssis, bac, tiroir, leviers, articulation, accoudoir, commande du chauffage, coque arrière ; aperçus sans Blender comparés aux photos.
- 20 h 58 : premier passage dans Blender en échec (il n'a pas la bibliothèque scipy) : tout le calcul se fait maintenant hors de Blender, qui ne sert plus qu'à assembler et à rendre.
- 21 h 05 : masques à oxygène dans leur coupe, petite boîte du tuyau, commandes du masque, rails ; harnais séparé pour suivre le dossier incliné. 43 196 triangles en tout.
- 21 h 10 : textures rangées par mon propre programme (les deux sièges et les deux moitiés partagent leurs pixels) : 3,85 pixels par mm sur le cuir. Images des volumes montrées.
- 21 h 15 : relief du cuir écrit (`relief.py`) : grain, perforations en quinconce, coutures en creux, ligne de points bleus de chaque côté du ruban, plis de tension, joncs, sangles tissées ; peinture des cartes sans Blender (`peinture.py`, 70 s pour tout).
- 21 h 28 : textes et pictogrammes (chauffage, masque), témoin de débit, nœuds PILOT_0 et PILOT_1, 36 mouvements ; premier contrôle officiel : 43 988 triangles, 18 croisements en mouvement à corriger.
- 21 h 37 : corrigés : îlots superposés au rangement (sens de rotation), biellettes trop serrées, sangle ventrale dans le dossier, creux noir derrière l'assise, leviers dans le cuir, tiges de hauteur, corps du masque remis dans un seul repère.
- 21 h 54 : premier contrôle officiel avec les textures 4K : 43 988 triangles, aucune face à plus de quatre côtés, inversée, double ou nulle ; densité médiane 4,1 px/mm. Restaient un vrai croisement (tiges de hauteur, siège en bas) et le coin des sangles ventrales.
- 22 h 00 : image montrée (sièges texturés). Sangles ventrales refaites : ruban droit dans le développement du dessus et de l'arrière de l'assise, il plonge dans le creux comme une vraie sangle ; bande de cuir au fond du creux (on ne voit plus au travers).
- 22 h 08 : casque pendu à sa patère (paroi droite, photo 2206t_03), plaquette « SEAT BUCKLE POSITIONER ONLY », rails ombrés sans le siège ; toute la chaîne des cartes relancée. Contrôle contre les pièces des autres zones lancé.
- 22 h 13 : sièges passés dans toutes leurs positions contre les pièces déposées par console, volants, planche et coque (volant en butée arrière compris) : le volant, la console et la porte passent ; deux contacts trouvés, l'assise trop large contre la console (siège tout avancé) et contre l'extincteur de droite.
- 22 h 20 : assise affinée vers l'avant (de 221 à 203 mm de demi-largeur), avance limitée à 70 mm : plus aucun contact, sauf l'extincteur siège avancé à fond (demandé à `coque`).
- 22 h 27 : images montrées (œil du pilote, gros plan de la boucle). Masques repris d'après EB655 : petit boîtier remonté au-dessus du hublot (note de `coque`), tuyau refait, harnais qui passe sous le nez, coupe taillée sur le trou réel de la coque. Plus rien ne se traverse dans le masque.
- 22 h 35 : casque : micro relevé contre l'arceau, pour que l'épaule du siège passe dessous dans toutes ses positions. 44 612 triangles. La chaîne des cartes 4K attend sa place dans le tour de rôle depuis 22 h 18.
- 22 h 56 : pendant l'attente, épaule du dossier arrondie vers l'arrière (elle finissait par une face plate et une pointe) ; défaut trouvé et corrigé par un nouveau contrôle (`normales_coins.py`) : 43 coins de cuir avaient une normale d'éclairage retournée ou vide, au bout des flancs et aux deux bouts des accoudoirs (ils auraient fait de petits triangles noirs dans le jeu). Densités retouchées pour atteindre 4 px/mm sur le cuir. Chaîne des cartes 4K remise dans le tour de rôle.
- 23 h 11 : nouveau contrôle des textes (`essai_textes.py`) : dix gravures étaient enfoncées de 0,2 à 0,3 mm sous leur surface (plaquette de la sangle, NOISE REDUCTION, OFF WHEN STOWED, OFF), donc invisibles dans le jeu ; `textes.py` les pose maintenant sur la vraie facette. Mes pièces d'aujourd'hui essayées contre l'export assemblé (`essai_jeu.py`) : rien d'autre que les trous de masque attendus chez `coque`. Toujours en attente d'une place pour les cartes 4K.
- 23 h 24 : la chaîne des cartes 4K a sa place : rangement, peinture, occlusion, puis assemblage final, contrôles et deux vues dans la même place. `coque` a percé la paroi pour le petit boîtier des masques sur mon contour exact.
- 23 h 40 : pause demandée ; calcul arrêté entre deux groupes d'ombres, `sortie/` intacte, tout est noté dans la partie REPRISE en tête.
