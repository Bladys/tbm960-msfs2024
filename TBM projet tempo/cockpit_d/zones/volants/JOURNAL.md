# Journal de la zone volants

## TERMINÉ le 25/12/2026 à 9 h 40 : rien à relancer. État final dans `sortie/LISEZMOI.md`

Ce qui suit, jusqu'au journal, est l'ancien état de la pause du 24/12 ; les points 1 à 4 et 6 sont faits, le point 5 a été essayé et n'est pas retenu.

## Ancienne REPRISE (pause du 24/12/2026, 23 h 39)

**Fini.** `sortie/` est complet et vient d'une seule construction (23 h 25 pour les mouvements et les gravures, 23 h 36 pour les formes et les cartes) : `volants_bas.blend`, `volants_haut.blend`, les trois cartes 4096 × 4096, `mouvements.json` (34), `gravures.json`, `voyants.json` (vide), `reperes_vr.json`, `controle.json`, `collisions_voisins.json`, `LISEZMOI.md`. 34 896 triangles sur 35 000. Aucune face à plus de quatre côtés, retournée, double ou nulle. Aucune collision en mouvement dans la zone. Fente des pédales fermée, au repos et enfoncées. Aucun calcul de la zone ne tourne.

**En cours au moment de la pause.** Les corrections vues sur les premières images avec les cartes 4K. Rien n'en est encore dans `sortie/` :

1. `src/pedales.py`, stries plus fines et maille haute plus serrée : **déjà écrit, pas construit**.
2. `src/pedales.py`, fonction `verin()` : tache claire sur les semelles hautes. La ferrure du haut arrive à 2 mm de la face avant. À faire dans `h` et `b` : remplacer `(-10, 10)` et `tr_(0, 92, 30)` par `(-8.5, 8.5)` et `tr_(0, 92, 31.5)`.
3. `src/construit.py` : reflets marbrés sur les platines CWS et TIMER. À faire : une finition `platine` ((22, 22, 24), rugosité 0,22, saleté 0,02, variation 0,015) à la place de `noir_brillant` sur les platines.
4. Usure des stries trop faible (usure moyenne de la carte : 0,002). À faire : une finition plus claire d'une douzaine de points pour les zones striées et une autre pour l'arête des rainures, posées par face dans `panneau`.
5. Facettes au contour des têtes de cornes, vues de très près. `src/raffine.py` est un **brouillon jamais lancé** ; il faut aussi faire lire `travail/peau_bas.npz` par `construit.peau()`, retourner la moitié gauche sans changer la diagonale des quadrangles, et trouver environ 900 triangles (fourreaux `VOL_001_FIXE` de 36 à 24 côtés, poignées `PAL_005` allégées).
6. `croise.py` a rendu 0 croisement avec 503 pièces voisines, mais en 3 secondes : le vérifier une fois avec un volant déplacé exprès dans la planche.

**Prochaine commande**, après les points 2 à 4 (le point 5 peut attendre), en arrière-plan :

```
bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src/suite.sh" 3600 tout5 construit controle cuire:4096 sortie texturee image:txt,bas,volant,ext,int,ped,pedale decor poste:bas,oeil,genoux croise
```

Ensuite : `src/lisezmoi.py` (effacer d'abord les défauts corrigés dans `travail/notes_lisezmoi.md`), `socle/livraison.py -- volants` (**pas encore passé** sur cette version), copie des images dans `sortie/images/` (vide), puis les demandes de 23 h 08 pas encore faites : montrer avec `outils/montre.py` le volant vu du pilote (`travail/images/poste_bas_oeil.png` est prêt) et les palonniers, et prévenir `integration/A_LIRE.md`.

**À ne pas toucher.** `sortie/` ; `travail/cuisson/` (le socle y prend mes passes pour l'ombre des autres zones) ; `travail/grille_bas.npz`, `haute.npz`, `champ_tete.npz`, `creux.json`, `etiquettes.json` ; les noms des nœuds, leurs axes et leurs positions.

**Attendu des autres.** `socle` : l'ombre des autres zones sur les volants et les palonniers. `integration` : reprendre le dépôt de 23 h 36 (mêmes nœuds, mêmes mouvements). `planche_cotes`, `coque`, `comportements` : rien.

## Journal

- 20 h 10 : début, lecture de la consigne et des faits (photos 3.8 et 3.9, cotes ch. 8, commandes zones 7 et 8, poste actuel).
- 20 h 14 : ouverture des colonnes mesurée sur trois photos (centre x ±12,55 y 7,55 a −114,25, Ø 56 mm), transmise à planche_cotes ; tube Ø 38 mm incliné de 7,0°, bague Ø 47 mm à 3 mm derrière la tôle.
- 20 h 24 : douze boutons calés ensemble sur trois photos (deux volants, quatre cornes en miroir) : écart type 0,3 mm en largeur, 0,9 mm en hauteur, 0,4 mm en profondeur ; platines rondes de 22,5 mm (AP/TRIM DISC, CHECK, IDENT) et 19,7 mm (CWS, TIMER). Accord reçu de planche_cotes sur l'ouverture (Ø 56,0, face arrière à 2,0 mm).
- 20 h 44 : forme générale du volant calée sur les contours relevés dans trois photos (2 000 points, deux volants) : écart médian 0,4 mm ; axe des poignées, moyeu plus profond de 60 mm que les poignées, cornes penchées vers le nez.
- 20 h 58 : boutons recalés sur cinq photos (deux vues de près en plus) : écart type 0,2 mm en largeur, 1,0 mm en hauteur, 0,4 mm en profondeur. Vues du 930 lues pour comprendre l'avant des cornes et les pédales, rien de copié.
- 21 h 15 : têtes des cornes corrigées pour passer par 1 048 points de contour relevés sur cinq photos : écart médian 0,2 mm (0,9 mm avant) ; crochet du haut, creux du doigt et gâchette côté nez retrouvés.
- 21 h 23 : volumes en place (deux volants, colonnes, boutons, quatre pédales, deux caissons) : `sortie/volants_bas.blend`, première image montrée.
- 21 h 27 à 21 h 51, reprises demandées à 21 h 24 :
  1. têtes des cornes relissées (surface tendue, écart aux contours relevés sur les photos : 0,5 mm en moyenne quadratique) et mailles basses réparties régulièrement ;
  2. collier refait en une seule surface fermée derrière le moyeu ; bague de guidage déplacée derrière la tôle, sans contact avec les plaques de `planche_cotes` ;
  3. sigle TBM redessiné d'après deux vraies photos redressées : le B a ses deux fentes et son encoche ;
  4. bord du cuir comme sur les photos : côté moyeu un bourrelet replié et un jour fin, côté tête une bague lisse avec deux joints, couture à deux rangs de points sur toute la longueur.
- 21 h 52 : écusson retracé sur la photo redressée (contour à 0,3 mm près), faces des pédales remises à l'endroit (demande de `socle`), fentes du caisson avec leurs lèvres de caoutchouc.
- 21 h 58 : poignées de réglage posées dans les creux de la coque au lieu d'un boîtier en applique (accord écrit dans leur `A_LIRE.md`).
- 22 h 04 : première construction complète dans Blender : 33 236 triangles pour la forme basse, 1,9 million pour la forme haute, textures rangées à 5,7 px/mm en moyenne (8 px/mm sur les commandes). Les quatre points de 21 h 24 regardés sur les images à côté des photos : têtes lisses et tendues, collier fermé sans rayures, « TBM » se lit, bord du cuir comme sur les photos.
- 22 h 09 : mesure des jeux avec les pièces voisines : à 56 mm de poussée le moyeu touchait la commande de PARK BRAKE dès 45° de roulis. Butée avant ramenée à 36 mm, dit à `comportements`.
- 22 h 13 : inscriptions posées (118 lettres ou traits), largeur des lettres reprise sur les photos ; `mouvements.json` livré (34 mouvements) pour le premier essai dans le jeu.
- 22 h 16 : contrôles : aucun chevauchement de texture, aucune face à plus de quatre côtés. À corriger : dos des pédales replié, fente des palonniers trop courte vers l'avant, bouton DISC trop enfoncé, caisson ouvert de 1 mm en haut du dos.
- 22 h 23 : ces quatre points corrigés ; noirs éclaircis et cuir plus brillant d'après les photos. Nouvelle construction en attente de son tour.
- 22 h 32 : trois images montrées à la personne (volant détaillé, gros plan de la corne, palonniers). Forme basse resserrée sur la forme haute : cinq rangs de quadrangles de plus sur le moyeu et au bord du cuir, écart moyen au cuir ramené de 0,3 mm à moins de 0,1 mm.
- 22 h 34 : `sortie/mouvements.json` est posé (depuis 22 h 13, vérifié à l'instant) : 34 mouvements, roulis, tangage, palonniers, freins au pied, boutons, compensateurs ; les 34 nœuds existent tous dans la forme livrée à 22 h 16.
- 22 h 38 : palonniers repris après la remarque de 22 h 33 : la plaque haute descend maintenant derrière une lèvre du bloc bas, comme sur la photo 09a. Plus de fente : aucun rayon ne passe depuis l'œil du pilote, palonnier et frein dans toutes leurs positions (12 essayées). Stries comptées sur la photo (19 côtes en haut), noir des pédales plus clair avec bords usés, caisson à part. Rendu à venir.
- 23 h 07 : consigne reçue après le premier essai dans le jeu : volants bien placés, palonniers trop brillants. Rugosité des pièces basses montée (pédales 0,46 → 0,68 ; caisson 0,36 → 0,62 ; ferrures et vis ternies).
- 23 h 25 : nouvelle construction (40 min d'attente dans la file) : 34 896 triangles sur 35 000, aucune face à plus de quatre côtés, retournée, double ou nulle, aucune collision en mouvement entre les pièces de la zone. Inscriptions COM 2 et PTT reposées une à une sur la surface basse. Fente des pédales fermée, vue au repos et palonnier et freins enfoncés. Cuisson 4K en cours.
- 23 h 36 : première cuisson 4K finie (587 s, 0,00 % de pixels sans forme haute en face) et dépôt complet dans `sortie/`. Comparée à la forme haute : fidèle ; quatre défauts trouvés, listés dans « REPRISE ».
- 23 h 42 : volant regardé dans le poste avec les zones voisines, depuis l'œil du pilote : bien placé, inscriptions lisibles. Aucun croisement annoncé avec les voisins, sièges avancés compris.
- 23 h 43 : pause demandée. Dernier calcul fini tout seul, fichiers de `sortie/` rouverts un par un, plus rien ne tourne.
- **25/12**, 6 h 23 : reprise. Nouvelles règles lues (`REPRISE_2512.md`), cuir commun de la cabine lu.
- 6 h 26 à 6 h 45 : cuir des poignées relevé à plat sur onze vues de photos calées. Trois écarts trouvés avec mon ancienne forme, corrigés :
  1. la ligne de couture s'écartait de la vraie jusqu'à 8 mm à mi-hauteur : elle est maintenant droite, comme sur les photos (reste ± 0,7 mm d'une photo à l'autre) ;
  2. les points étaient tous les 2,45 mm ; mesurés à 3,0 mm (2,8 à 3,2 selon la photo), deux rangs à 3,0 mm de l'axe ;
  3. le grain était trop fin : cellules de 1,5 × 2,2 mm et rides en travers tous les 1,6 à 2 mm, donc la même échelle que le cuir commun de la cabine.
  Ajoutés : le laçage du cuir côté nez (pas mesuré 5,2 mm, vu sur la photo 01b), le fil plus clair que le cuir (photos 08a et 09a, avion à garniture beige).
- 6 h 40 : retouches 2, 3 et 4 de la REPRISE écrites : ferrure des semelles hautes éloignée de la tôle, platines des boutons d'un noir brillant uni, côtes des pédales plus claires avec bords usés, traces sombres de semelles comme sur la photo 09a.
- 6 h 43 : point 5 essayé sans Blender (contour des têtes de cornes affiné) : l'écart au contour passe seulement de 0,26 à 0,24 mm pour 900 triangles de plus. Pas retenu.
- 6 h 47 : passage complet en 4K demandé à la file (un seul, tout compris).
- 6 h 53 : arrêt court demandé pour un réglage ; ma demande attendait encore dans la file et a été coupée avant de commencer (journal vide). Relancée à l'identique.
- 7 h 25 : nouvelle construction finie (25 min, machine très partagée) : 34 896 triangles sur 35 000, aucune face à plus de quatre côtés, retournée, double ou nulle, textures sans chevauchement, aucune collision en mouvement dans la zone. Cuisson 4K en cours.
- 8 h 28 : cuisson 4K finie (3688 s) : trois cartes de 4096 pixels, 0,00 % de pixels sans forme haute ; `volants_haut.blend` et `volants_bas.blend` écrits. Les images du passage étaient fausses (relief perdu à l'affichage par ma propre étape `facettes`, pas dans les cartes) : passage arrêté après la livraison, étape corrigée, images et croisements relancés seuls.
- 9 h 00 : croisements avec les voisins : 0, y compris aux butées combinées ; le contrôle voit bien deux des trois déplacements faux exprès (la pédale reculée de 150 mm ne rencontre rien, il n'y a pas de pièce derrière elle).
- 9 h 05 : comparé à la photo 01b, mon cuir était trop fripé. Corrigé sans nouvelle cuisson, dans les passes déjà cuites (`src/grain_doux.py`, passes d'origine gardées dans `travail/cuisson_2512_plis`) : plis ramenés à 30 %, grain à petits points ; coutures, laçage et bords inchangés.
- 9 h 28 : contrôle de livraison du socle : 0 défaut (34 896 triangles, 40 pièces, trois cartes de 4096 pixels, mouvements complets). Images du nouveau cuir en attente dans la file.
- 9 h 34 : grain du cuir encore adouci (plis à 15 %) après une nouvelle comparaison avec la photo 01b ; cartes 4K définitives. Formes inchangées depuis 8 h 28.
- 9 h 40 : images avant et après dans `sortie/images`, notice à jour, volant et palonniers montrés, intégration prévenue. Zone terminée ; pas encore vue dans le jeu avec ces cartes.
