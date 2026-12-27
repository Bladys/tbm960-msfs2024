# Journal : escalier, rampe, marchepied, coffre, prise de parc, issue de secours

## 25/12, avant de toucher : ce que l'œil voit (vrai avion / 930 d'Asobo / nôtre)
Rangé par importance pour l'œil. Images de départ : images/avant_*.png ; mêmes angles à la fin : images/apres_*.png.

1. **Planche** : tout le dedans est sur D (refait pour chaque livrée, 1 px/mm). -> planche T, moquette du coffre sur M, sangles et bordures sur R, vis et coutures sur U.
2. **Coffre, feutre** : le vrai est un feutre gris chiné à fibres ; le nôtre est flou et étiré « comme du béton ». Même défaut sur le joint boudin de la porte (vrai : boudin rond gris uni).
3. **Coffre, sangles** : le vrai et le 930 : sangle tissée, bouclée, à plis ronds ; la nôtre : bande unie à arêtes vives.
4. **Coffre, coins** : cadre, porte et joint à facettes (22 degrés par pas).
5. **Coffre, étagère** : trous à huit côtés qui coûtent 5 000 triangles ; vraie tôle : deux zones perforées serrées.
6. **Garnitures noires** (panneaux de l'escalier relevé, tablier, porte du coffre) : unies, sans grain ni couture ; vrai : similicuir grené, deux rangs de couture sombre au pli.
7. **Marches** : côtes plates ; vraies : côtes arrondies, sillons étroits, crêtes usées un peu plus claires ; coins des joues à facettes.
8. **Poches des limons et des montants du marchepied** : pas de congé au pied des parois ; vraies : fraisage à grands rayons, fond arrondi qui accroche la lumière.
9. **Têtes de goupille du marchepied** : jaune orangé ; vraies : champagne pâle, satiné, bord chanfreiné.
10. **Prise de parc** : fiche rouge et jupe à facettes, baie lisse, pas de joint ni de capuchon ; bande brune de la trappe cachée.
11. **Issue de secours** : garniture blanche sans grain, trous à dix côtés, tranche noire à facettes dans les angles du bas, moulure de verre trop simple.
12. **Vis affleurantes en volume** (3 500 triangles à l'escalier, 2 000 au coffre) -> décalcomanies à 16 px/mm, plus nettes et presque gratuites.

Mesures de départ (fus1.blend du 25/12, 01 h 32) : escalier 44 960 triangles, 51 976 sommets (1,16) ; coffre 54 149 et 62 776 (1,16) ; issue 6 232 et 6 365 (1,02).

## Tour 1 (essai 1024, 25/12 vers 03 h) : images t1_* (escalier, marchepied, issue) et t1c_* (coffre, prise)
Vu :
- **Escalier** : marches, joues à coins ronds, poches à fond brossé, vis du nez en décalcomanie : justes. Arêtes des limons dentelées (chanfrein plus fin qu'un pixel en 1024 : à revoir en 2048). Petits points clairs au bout des côtes.
- **Marchepied** : têtes de goupille champagne, vis noyées, bras polis : justes. Vue mp_haut mal cadrée (recadrée depuis).
- **Coffre** : coins ronds, vrai boudin, boucles à came, bordure : justes. Moquette de la planche M trop sombre et trop brune (mesure sur LVY1 et yt900 : gris neutre, trois fois plus clair) ; sangles évasées en trapèze près des anneaux ; trait clair sous le joint de la porte fermée ; trous de la tablette absents ; housses très lisses.
- **Prise de parc** : la fiche rouge du câble branché cache la prise dans les vues avec câble ; filets sombres nets sur la trappe ; soufflet de la fiche dentelé (chanfrein < 1 pixel).
- **Issue** : trous du cache ronds, garniture blanche à grain, rouge de la poignée visible au fond du trou de doigt : justes.
Corrigé dans la passe 3 du coffre : feutre passé sur T (`garniture_grise`, grain répété MOQUETTE), étriers des sangles, joint avancé sous la peau, tablette à trous dessinés, normales soudées des cinq pièces coulées (−7 900 sommets), dos jamais vus retirés.

## Tour 2 (essai 1024, 25/12 vers 03 h 20) : images t2_* (coffre, prise, marchepied) et t1_issue_*
Vu :
- **Feutre** : la teinte est maintenant celle du vrai (gris chiné neutre), mais le grain est mou : 15 px par pouce sur la planche. Il en faut le double.
- **Sangles, tablette, cadre, boudin, doublure** : justes. Le liseré clair de la porte ondule un peu (à juger en 2048).
- **Barre de remorquage** : bague blanche et tube à facettes visibles ; filin anguleux.
- **Housses** : un gros volume rouge lisse au milieu de la vue de face ; les vraies sont froissées, avec des plis nets.
- **Dessus de la tablette** : trois connecteurs blancs sans câble devant un coffret sombre sans plaque.
- **Étiquettes** : le placard de charge a un fond noir (vrai : lettres seules sur le feutre) ; trois autres portent des tirets à la place des mots.
- **Prise de parc** : jupe et broches nettes ; fond de baie sans joint visible ; jupe trop beige (vraie : olive ; aucune finition commune ne convient, demandé à l'assembleur).
- **Porte du coffre fermée** : un trait clair verdâtre au bas. Cause : j'avais trop raccourci l'aile du cadre sous la tôle (.05 in au lieu de .85), on voyait la structure par la fente.
- **Marchepied, cabine et cache de l'issue** : justes. Vues de l'issue déposée à refaire (l'avion entier était dans l'image).
Corrigé dans les passes 4 et 5 du coffre et 4 de l'issue : feutre à 26 px par pouce, aile du cadre à .30 in, barre à 32 côtés, filin plus fin, housse à crêtes étroites avec sa couture, câbles et manchons de repérage des trois connecteurs, plaques « EPS » et « DCTU » (noms du manuel 7.9 et 7.15.8), consignes de la trappe de parc tirées de la note du manuel 7.9.6, joint boudin au bord de la baie, vis du coffret crème ; triangles rendus là où rien ne se voit. Mesures : coffre 44 926 triangles (0,87 sommet par triangle), issue 6 141 (0,90).

## Tour 3 (essais 2048, 25/12 de 03 h 50 à 04 h 10) : images t3_* (tout, photos calées comprises)
Vu :
- **Escalier déplié, replié, seuil, rampe, marchepied** : justes ; devant ho_escalier et dh_escalier, mêmes pièces aux mêmes places (nez polis à quatre vis, contremarche à trois trous, gousset du bas poli avec son arc noir, coin clair de la marche basse).
  Défaut : **arêtes des limons en dents de corde**, encore en 2048. Cause : la longue arête est posée en biais sur la planche et son chanfrein fait moins d'un pixel.
- **Coffre** : feutre, sangles, compas, tablette, barre : justes. Défauts : coins de la porte à facettes de 12 degrés (mon réglage PAS_C sautait un sommet sur deux) ; couture de la housse en zigzag (le point le plus proche tombe au fond des plis) ; plaque EPS cachée par le bandeau ; bas des goussets de la barre en escalier ; coins du plafonnier anguleux.
- **Prise de parc** : tache sombre au bas de la jupe. Cause : le corps rouge de la fiche du câble de parc touchait la jupe à 0,02 mm, et l'arrondi cuit (nœud Bevel) mélangeait les deux pièces. Capuchon du chargeur à reflets bosselés : gorge plus étroite que l'arrondi cuit.
- **Issue** : vue de la cabine, cache, panneau déposé dedans et dehors : justes, noir et blanc nets. Défaut : coins bas du joint, de la structure et du retour blanc à facettes de 12 à 20 degrés, visibles seulement panneau déposé.
Corrigé (passes 6 du coffre, 3 de l'escalier, 5 et 6 de l'issue) : `aligne()` tourne chaque îlot de la carte pour que ses longues arêtes suivent les pixels ; coins à 5,4 degrés par point ; couture tracée depuis la porte puis lissée ; fiche rétrécie (1,5 mm de jour) ; capuchon à un seul bord rond ; plafonnier et boîtier du loquet de trappe à 11 degrés ; plaque EPS descendue ; coins de l'issue affinés, dos jamais vus retirés.
Mesures : escalier 40 414 triangles (0,83 sommet par triangle), coffre 44 961 (0,87), issue 6 150 (0,88).

Trouvé pour l'assembleur : `cuire_fus.py` ombre l'intérieur de la prise de parc comme si la fiche rouge y était toujours enfoncée (AO à 0 dans la jupe), alors qu'elle ne s'affiche que groupe connecté.
Fichier partagé : `pieces_fus_vitrage.py` a deux autres auteurs (hublots, parois). Je n'y installe plus que par fusion à trois (`outils/installe_vitrage.sh`) ; vérifié à 04 h 13 : personne d'autre n'y avait encore publié.

## Tour 4 (essais 2048, 25/12 de 04 h 20 à 05 h 10) : images t4_* (toutes les vues, 48 passes) et images/envers/*
Vu, image par image :
- **Escalier** déplié, marches, limon, rampe, seuil, replié dehors, verrou, replié dedans ; photo ho_escalier : justes. Les dents de corde des limons ont presque disparu.
- **Coffre** de face, haut, fond, barre, porte, pêne, joint, sol, fermé : justes ; couture posée sur la housse ; goussets nets ; plafonnier rond.
  Défaut : la plaque EPS se projetait sur un connecteur (lettres tordues). Les étiquettes partent 2,5 pouces devant la pièce et s'accrochent à tout ce qui dépasse : plaque réduite et déplacée dans une zone libre.
- **Prise de parc** : la tache de la jupe a disparu, capuchon net. Défaut : dents au raccord du manchon de la fiche rouge (deux surfaces à moins de 0,04 pouce, mélangées par l'arrondi cuit) : vrai retrait entre les deux.
- **Marchepied** : vis du nez coupées en haut (décalcomanie parallèle au montant alors que la lèvre s'amincit) : elles suivent maintenant la vraie face.
- **Issue** : cabine, cache, panneau déposé dedans et dehors, tranche : justes.

**Contrôle nouveau, et il a trouvé de vrais défauts** : le jeu n'affiche pas l'envers des faces, mes rendus Cycles le montrent. `outils/regarde2.py envers=1` peint l'envers en magenta et compte les pixels, `outils/liste_envers.py` fait le tour de chaque mécanisme (208 vues, états 0 à 1).
- **Dessus des trois tapis de l'escalier à l'envers** : ils auraient été invisibles dans le jeu. Causes : côtes ouvertes dessous, écrites dans le mauvais sens.
- **Plancher du coffre à l'envers** : `oriente()` jugeait chaque corps au signe du volume sans accorder d'abord les faces voisines. Réécrite : le sens se propage d'arête en arête, puis le volume tranche.
- **Bouts des sangles** cousus sur l'anneau : on voit l'autre face de la bande ; deux brins retournés.
- **Joint de la porte du coffre** : sa semelle dépasse la tôle de 0,6 mm et n'avait pas de dessus.
- **Lèvre claire de la porte du coffre** : jour de 0,4 mm avec la doublure ; la lèvre passe maintenant dessous.
- **Contremarche** : anneau vide de 0,6 mm entre la tôle et le bord tombé des trois trous.
- **Garniture de l'issue** : elle déborde du panneau de 4 cm devant et derrière et de 6 cm en haut ; son dos se voit panneau basculé. Dos ajouté sur ce seul débord.
- **Volet extérieur de l'issue** : son dos allégé laissait un croissant ouvert, visible par le trou de doigt du cache.

**Second juge des collisions** : `collisions_fus.py` tire un seul rayon et compte les faces traversées ; sur une coque ouverte ce compte ne veut rien dire. `outils/collisions_ouvertes.py` y ajoute l'indice d'enroulement (plus de 0,5 : dedans).

## Consignes reçues en cours de route (CONTRAT.md, chapitre 9, 5 h 45)
- Renfoncement de l'escalier, point blanc dans le coin (constat 19) : c'est la poche moulée du DEDANS de la porte cabine (`portes/z_trait.png`), module `porte_cabine`, refaite par son auteur (son journal, tour 3). À vérifier avec mon escalier devant.
- Noms de clic : ISSUE_BAIE_MESH s'ajoute à la liste.
- Juger aussi à 8, 10 et 13 m, là où le jeu montre le niveau 1.
- `PAUSE_JEU` : essai dans le jeu depuis 05 h 47 ; aucun Blender pendant ce temps.

## Tour 5 (constructions rapides, 25/12 de 05 h 10 à 06 h 45)
Tournée des envers refaite sur l'avion assemblé (85 vues du coffre et de la prise, 123 vues de l'escalier, du marchepied et de l'issue). Les trois tapis et le plancher sont à zéro pixel d'envers. Corrigé ensuite (passe 9) : sangles à trois rubans, semelle du joint, lèvre de la porte du coffre, contremarche, dos de la garniture et du volet de l'issue.
**Plis retournés** (`outils/plis.py`) : dans une coque pourtant fermée, un contour rentré peut se croiser et retourner une languette. L'indice d'enroulement calculé juste devant chaque face les trouve toutes.
- Montants du marchepied : le bord plat entre le contour et les poches avait une largeur négative (−0,08 mm). Chanfrein de 1,3 à 0,8 mm : le bord a maintenant 0,6 mm, comme sur la photo de F-HAHF.
- Col de la rampe : l'œil était plus étroit que son trou du côté du nez ; méplat avant avancé de 1 mm, bague avec lui.
- Cinq bouts de vis de la platine : deux chanfreins plus longs que le bout.
- Languette magenta du limon arrière : fausse alerte, deux corps y ont une face dans le même plan ; le jeu n'en montre qu'une, la bonne.
- Cadre de la trappe de parc : dix triangles, 3 mm² en tout, laissés.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `escalier_coffre/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

> **Coordinateur, 25/12, 7 h 35** : la soute avant laisse voir au travers dans l'essai d'ensemble de la découpe ; lire la toute fin de `refonte/CONTRAT.md` et fermer avant le compte rendu. Donner aussi le nombre de sommets.


> **Coordinateur, 25/12, 11 h 50 : TA ZONE EST PRIORITAIRE, en mode économe.** L'utilisateur veut d'abord : porte, fuselage, cockpit, séquence de démarrage. Il reste environ 28 % du quota de la semaine. Moteur, trains, cabine et Guinault sont en pause : les places de calcul sont à vous.
1. Finis le tour en cours. Nouveau tour seulement pour un défaut qui se VOIT dans le jeu à la distance normale (trou, jour, pièce qui traverse, couleur fausse, texture cassée, animation fausse).
2. Un détail que seul un gros plan montre : noté « à reprendre plus tard ».
3. Ce qui compte le plus : la porte, le fuselage et le poste se touchent sans jour, sans croisement et sans ligne noire ouverte, vus du siège pilote et de dehors.
4. Tous les contrôles obligatoires restent dus (trous, croisements, noms, animations, triangles et sommets). Ce qui n'est pas contrôlé est écrit « non contrôlé ».
5. N'attends jamais par une suite de `sleep` : chaque réveil relit tout ton contexte. Lance le calcul en tâche de fond et termine ton message, tu seras réveillé à la fin. Regarde des planches réduites, pas chaque image une par une.
6. Compte rendu court (60 lignes au plus) dans `COMPTE_RENDU.md`, puis rends la main.

## Tour 6 (essais 2048, 25/12 de 7 h 10 à 12 h 40)
- Housses du coffre en `silicone_rouge` : rouge cramoisi satiné, plus proche de la photo LVY1.
- **Défaut trouvé sur `t5_issue_cabine.png`** : quatre éclats polygonaux perçaient la garniture blanche de part et d'autre du hublot. Cause : rive du dos de bordure tendue sur 7 pouces. Corrigé (cordes de 3,5 pouces, rive reculée à −2,50) ; `t6_issue_cabine.png` est propre, 6 triangles de plus.
- Magenta du plancher du coffre vu d'en dessous par un trou du capot : faux, disparaît avec le moteur et le train entiers.
- `outils/jours.py` : preuve par rayons qu'on ne voit plus au travers du coffre.
- `outils/niveau1.py` : calcule maintenant les niveaux à la suite et montre les couleurs.

## Tour 7 (reprise après le juge indépendant, 25/12 de 13 h 30 à la fin d'après-midi)
Tout passe par trois scripts qu'on relance à volonté depuis les copies `avant/tour7_*` : `outils/tour7_coffre.py`, `tour7_escalier.py`, `tour7_issue.py` (ce dernier installé par `installe_vitrage.sh`). Vues du juge refaites : `outils/t7v.sh`, images dans `images/t7/`.
- **Porte du coffre** : deux creux emboutis, nervure, galon cousu, vis à cuvette, fentes de loquet encadrées. La finition `feutre` rendait noir : remplacée par `garniture_grise`, celle du coffre. Entourages de loquet et platine du compas étaient à moitié enfoncés dans le caisson : relevés.
- **Dessous des marches** : bord roulé, marge, gorge, centre un peu bombé, deux rangs de couture sombre, tirette à cadre chromé, cuvette et palette.
- **Feutre** : galons sombres aux angles et aux arêtes ; les taches venaient de `patine_fus._feutre` (commun). Remède essayé en privé dans `outils/peint_prive.py`.
- **Housses** : la grande a son jonc, sa fermeture, sa sangle tendue de crête en crête et sa boucle ; la petite devient un sac à coulisse. Le marquage posé droit sur les plis se coupait : il est maintenant sur une pièce de toile lisse cousue par-dessus.
- **Appareillage** : tringle jusqu'au plafond, trois fiches câblées au faisceau, passe-cloison, deux fils du bandeau à la paroi arrière. La plaque EPS était cachée par une fiche : montée.
- **Loquet de la trappe de parc** : bec raccourci, et le levier se rabat dès que la trappe bascule. Plus aucun croisement en position ouverte.
- **Budget** : le compte de référence inclut les étiquettes. Oublié d'abord (48 115), ramené à 44 961 en allégeant ce qui est dans l'ombre (câbles, sac, loquets). Les deux zones perforées coûtent à elles seules 2 688 triangles pour un rectangle plat : demande faite sur `atlas.pose_decor`.
- **Issue** : joint moins facetté, retour de tranche de 5 mm, joues aux deux bouts du boudin de cuir. La joue avant touchait le cadre à mi-course (4 mm) : reculée et rétrécie, plus de contact.
- **Envers** : le dessus du coussin de la marche du bas était ouvert et se voyait derrière le tapis (trou dans le jeu) : fermé, 28 triangles pour les deux marches.
- **Ordre des scripts de fin** : `t7c.sh` (forme), `essai_prive.sh` (essai 2048), `t7ctrl.sh ec|issue`, `finale_vues.sh t7 PEROCGM I J`, `t7v.sh`.
