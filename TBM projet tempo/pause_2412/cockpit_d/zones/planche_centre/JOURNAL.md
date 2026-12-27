## REPRISE (pause du 24/12 à 23 h 41, demandée par l'utilisateur ; ne rien relancer avant le message « reprise » du coordinateur)

**Fini.** `sortie/` est complet et cohérent : formes basse et haute, trois cartes 4096, JSON, neuf images, LISEZMOI (calcul de 23 h 04, déposé de 23 h 04 à 23 h 10, images à 23 h 25). Relu à 23 h 40 : tout s'ouvre, rien n'est à moitié écrit. Copie de sûreté : `travail/livraison_2325/`.

**En cours.** Les sources (`src/`, copie dans `travail/sources_2340/`) sont en avance sur `sortie/`. Changé, vérifié hors Blender, pas encore cuit :
- plaque d'immatriculation en plexiglas transparent sur fond gris (dans `sortie/` elle est encore noire à biseau gris) ;
- anneau clair au milieu du bouton HOMESAFE, son voyant recalé 0,08 mm devant le dôme ;
- tour du logement de la tablette plus rond (28 435 triangles en tout), nervures du plancher resserrées à 6,2 mm (forme haute seulement).

**Jamais exécuté** : `src/fin.py` (contrôle de livraison du socle, vitres relues dans le `.blend`, noms, facettes). Sa tâche attendait une place, je l'ai arrêtée à 23 h 40 sans qu'elle ait démarré. Lire d'abord ses messages d'erreur, s'il y en a.

**Prochaine commande exacte** (en tâche de fond, une seule demande dans la file, environ 8 minutes de calcul ; elle remplace les fichiers de `sortie/`) :

`cd "/h/TBM 980/TBM 960"; DUREE=1500 bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/final.sh"`

Ensuite : lire `travail/c9.log` et `travail/f2.log`, regarder `travail/images/*_f.png`, remplacer les images changées dans `sortie/images/`, montrer le gros plan du GMC avec `outils/montre.py`, mettre à jour les tableaux de `sortie/LISEZMOI.md`, relire `A_LIRE.md`, rendre le compte rendu final.

**À ne pas toucher** : `sortie/` à la main (l'assemblage et l'intégration le lisent) ; le bord x = ±19,30 et y = 9,11 (frontière avec `planche_cotes`) ; `sortie/contours.json` (la casquette de `coque` est faite dessus) ; les noms de nœuds (repris par `comportements`, `g3000` et `integration`).

**Attendu des autres** :
- `coque` : un sommet de doublure de chaque côté (x ±17,92 ; y 18,686) à reculer à a = −112,613, et la casquette à dégager devant MASTER WARNING, caché à 79 % ;
- `comportements` : lettres LVL allumées de jour aussi (ma note de 23 h 36) ;
- `socle` : la liste des facettes et l'ordre de passage ;
- l'utilisateur : l'immatriculation (N530VX par défaut).

---

- 20 h 09 : consigne, cotes, photos et commandes lues ; je commence la liste des pièces.
- 20 h 18 : photos redressées à l'échelle sur les plans de la planche ; contours relevés (cadre d'écran, bandeau, logement, HomeSafe) ; frontières écrites à `planche_cotes` et `coque`.
- 20 h 42 : formes basses et hautes écrites par script (cadres d'écran, GMC 711, MD302, alarmes, LVL, HOMESAFE, logement de la tablette).
- 20 h 59 : première construction dans Blender : 102 nœuds, 19 205 triangles en forme basse, 182 000 en forme haute ; formes et textes comparés aux photos 01a, 01b, 01c, 04a, 04c et corrigés.
- 21 h 05 : image « volumes » montrée ; la tablette rangée, puis pendant toute sa sortie, ne traverse rien (0 croisement sur 21 instants, 2,1 mm de jeu au plus serré).
- 21 h 12 : forme basse des écrans refaite en boucles de quadrangles ; joints cachés à part, une matière par écran (TBM960_ECRAN_G, _C, _D), voyants portés par leur bouton, molette du MD302 et DN / UP dégagées ; second calcul complet lancé.
- 21 h 21 : contrôle du second calcul : 21 618 triangles, 7,7 px/mm, aucune collision en mouvement ; gros plans comparés aux photos 01a, 01b, 01c, 04a ; corrigé : cadre et molette du MD302, bague et mots des alarmes, fond du logement gris, plaques en quadrangles ; écart entre formes basses et hautes mesuré (0,2 à 0,4 mm au plus à 99 %) ; première cuisson 4K lancée.
- 21 h 35 : première cuisson 4K relue (224 s, pixels sans forme haute en face 0,00 %) : cadres, GMC et plaque HOMESAFE conformes à la forme haute ; trois écarts trouvés et corrigés : alarmes trop sombres (le voyant posé devant faisait de l'ombre à la cuisson), vis du MD302 noires (tête de 1 mm, maintenant modélisée), fausses rayures autour des vitres sur la forme haute (deux surfaces au même endroit à l'image). Vitres du MD302 : matière TBM960_ECRAN_SEC de g3000. Puits des vis des cadres creusés pour de vrai. Seconde cuisson lancée.
- 21 h 47 : seconde cuisson 4K : alarmes et vis du MD302 bonnes, bord des vitres net en gros plan ; vue de l'œil du pilote montrée, forme basse, pages du G3000 sur les trois écrans.
- 21 h 58 : troisième cuisson 4K (330 s) sur la forme finale : retour du bandeau aligné entre formes basse et haute (0,3 mm), couronne FMS / MAN livrée sur FMS, molette DN / UP avec une position de repos ; tablette revérifiée : aucun croisement, rangée et sur 21 instants de sa sortie.
- 22 h 40 : arêtes de la forme basse projetées sur les photos 01a, 01b, 01c et 04a (`superpose.py`) et hauteurs mesurées entre deux photos (`releve_h.py`) : le contour des écrans, du GMC, de HOMESAFE et du bandeau tombe juste, mais six hauteurs étaient fausses. Corrigé : MD302 encastré dans la tôle (il dépassait de 8,4 mm, la vraie face dépasse de 0,5), encoches rondes et noires autour de ses vis ; platine du GMC à fleur (elle était 1,2 mm en retrait), touches hautes de 1,75 mm (0,8), boutons de 13,5 et 27,4 mm avec collerettes, HDG à trois gouges, ALT SEL à dix cannelures ; plaque d'immatriculation épaisse de 4,8 mm (2,45) ; coins bas des fenêtres d'écran et cellules ; bouton LVL en relief ; joues de la molette. Contrôles sans Blender refaits : 29 361 triangles, aucune face confondue, aucune arête à l'envers, tablette sans croisement. Le calcul complet attend son tour.
- 22 h 41 : contours du bandeau et de HOMESAFE réécrits pour la casquette (`sortie/contours.json`, au plus 0,17 mm d'écart avec les précédents) ; voyant `CEN_GMC711_LUM` accepté par `comportements`.
- 22 h 49 : coins hauts de la structure coupés 4 mm sous la peau de la casquette (vus au-dessus d'elle à l'assemblage du socle) : plus aucun croisement avec les surfaces de `coque` de 22 h 49.
- 22 h 55 : textes comparés aux photos (`superpose_textes.py`) : étiquette HOMESAFE plus grande et sur fond gris, immatriculation plus petite, flèches DN / UP sans recouvrement.
- 23 h 01 : touches des écrans refaites d'après les photos 01a, 01b, 01c : face plate, arête, bas incliné, triangle de 3,8 × 2,3 mm ; lettres HOMESAFE agrandies, flèches de XFR rapprochées de la touche, lettres LVL recalées.
- 23 h 04 : quatrième calcul complet lancé (il attendait une place depuis 22 h 26). Contrôle du socle : 28 213 triangles, aucune face de plus de 4 côtés, aucune face retournée, double ou nulle, aucune collision ; cuisson 4K en cours.
- 23 h 10 : cuisson 4K finie en 283 s (aucun pixel sans forme haute en face), fichiers déposés dans `sortie/` ; images regardées et comparées à 04a, 04c et 05a ; image de la forme basse montrée à 23 h 17 ; `images/` et `LISEZMOI.md` déposés à 23 h 25.
- 23 h 28 : retouches groupées pour un dernier passage : plaque d'immatriculation en plexiglas transparent sur fond gris (photos 04a, 04b), anneau clair au milieu du bouton HOMESAFE (01a, 04c), son voyant recalé 0,08 mm devant le dôme, tour du logement plus rond (coins en six pans au lieu de quatre). Vérifié hors Blender : aucune face confondue, tablette sans croisement. Je laisse passer d'abord les zones qui n'ont pas encore leurs textures (`coque`, `volants`, `plafond`).
- 23 h 38 : nervures du plancher du logement mesurées sur 01c (6,1 à 6,5 mm) et resserrées ; vitres relues hors Blender : planes, 261 × 164 mm, coordonnées 0 à 1, face au pilote. Note à `comportements` : LVL reste allumé de jour sur 04a et 04b.
- 23 h 41 : pause demandée ; tâche en attente arrêtée, sorties vérifiées, partie REPRISE écrite en tête.
