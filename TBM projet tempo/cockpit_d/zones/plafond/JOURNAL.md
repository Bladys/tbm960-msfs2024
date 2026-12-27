# Journal de la zone plafond

## État (25/12/2026, 9 h 16) : livré

Formes, cartes 4K, JSON, images et `LISEZMOI.md` sont dans `sortie/`. Rien ne tourne. Reste : voir les cartes dans le jeu, et les écarts listés dans le `LISEZMOI.md`.

## Suivi

- 24/12 20 h 10 : lecture de la consigne commune, des faits et des photos 02*, 07*, 12*.
- 24/12 20 h 25 : caméra calée sur la vidéo (écart 0,5 pixel) ; places des bouches d'air, plafonniers, projecteurs, creux d'oxygène, molette et haut-parleur trouvées ; ouvertures données à `coque`.
- 20 h 27 : cinq vues compensées ensemble ; `sortie/ouvertures.json` donné à `coque`.
- 20 h 47 : trois images de la vidéo calées ensemble : places de tout le panneau supérieur, barre de coupure (pivot, course), garde d'ENGINE MODE. Vues du 930 regardées pour les formes seulement.
- 20 h 52 : début du modelage (script `src/construit.py`).
- 21 h 07 : pièces du plafond et disjoncteurs écrits ; `voute.py` calé sur la surface de `coque`.
- 21 h 12 : messages à `coque`, `planche_cotes` et `socle` ; réponses reçues (réglette DRO_010 descendue à v = −71,3 sous la tôle PRISES).
- 21 h 26 : premier passage complet dans Blender : 37 234 triangles, `sortie/plafond_bas.blend` déposé. Contrôle : 15 collisions en mouvement à corriger (sens des trois gardes, manchon d'AP/TRIMS, barre baissée, pied des leviers d'oxygène), basculeurs du socle à l'envers.
- 21 h 28 : deux images montrées (volumes en place : panneau, disjoncteurs).
- 21 h 50 : photos 07a et 07b recalées ensemble (écart type 0,94 pixel) ; places des 83 disjoncteurs, noms, filets et barres relevées ; moitié avant de la bande haute lue sur F-WWRJ.
- 22 h 10 : corrections écrites : panneau de disjoncteurs refait (cadre noir, deux tôles rapportées, nouvelle tête, collerettes fendues, cercles gravés de STORM et ADF, bandes de barre lues de haut en bas), même garde rouge pour ENGINE MODE et ESS BUS TIE, basculeurs remis à l'endroit, leviers, barre, balise, molette, projecteurs et garde de PASSENGER OXYGEN sans traversée aux butées. Bord de l'ouverture donné à `coque`.
- 22 h 42 : garde d'ESS BUS TIE refaite d'après deux avions : photo entière F-HAHF (6 720 × 4 480, focale connue, caméra calée à 0,9 pixel sur la plaque) et F-WWRJ. Elle est 8,7 mm plus longue que celle d'ENGINE MODE et 5 mm plus haut sur la bande que ma première version. Les mêmes caméras retrouvent les cinq boutons de la bande à 0,8 mm près.
- 22 h 42 : réglette des disjoncteurs reculée de 7,5 mm du flanc (elle entrait dans la garniture de `coque`) ; retour du cadre noir rentré de 0,7 mm.
- 22 h 47 : premier contrôle complet dans Blender depuis les volumes : 37 933 triangles, aucune collision, aucune face retournée ni en double, 8,1 pixels par mm. Images de détail comparées aux photos ; deux montrées à 22 h 50.
- 23 h 07 : défauts trouvés et corrigés : titre « ELT » coupé (la tôle à facettes dépassait le texte de 0,02 mm), jour noir à l'avant du panneau de disjoncteurs (joue ajoutée derrière le retour du flanc), dépliages qui se recouvraient (barre, deux gardes), faces confondues, faces à plus de quatre côtés, filets qui dépassaient aux coins de la plaque.
- 23 h 11 : message du coordinateur : cuisson 4K lancée. Plis du plafond aux deux bouts du panneau : ils sont dans la garniture de `coque` (nappes 7 et 8), signalés avec leurs coordonnées ; mon contour ne change pas. Trous des projecteurs de secours trop anguleux chez `coque` : signalés aussi.
- 23 h 20 : cuisson retirée de la file pour laisser passer `sieges`, `planche_cotes` et `coque`, comme demandé par le socle ; contrôle des facettes et des défauts de livraison ajouté au passage.
- 23 h 23 : réponses déposées chez `integration` (triangle blanc, plis) et chez `socle` (ses trois points de 22 h 46).
- 23 h 38 : deux défauts trouvés en regardant chaque commande de près : on voyait au travers des basculeurs et des poussoirs, et le bord de la garniture de `coque` se voyait dans mes creux (mes parois étaient exactement sur le trou que j'avais donné). Corrigés dans les sources, contrôlés hors de Blender.
- 23 h 41 : pause demandée par la personne. Travail enregistré, rien ne tourne. Voir REPRISE en tête.
- 25/12 6 h 23 : reprise. Quatre contrôles rapides refaits sur les sources (sans Blender) : aucune pièce ne se traverse, huit paires mobiles dans toutes leurs positions sans contact, plus aucun jour à travers les disjoncteurs (la petite fente de 23 h 39 est fermée) ; reste le coin de `SUP_035` (0,4 à 0,8 mm² de garniture de `coque` visible).
- 6 h 31 : ciel commun pris pour toutes mes pièces crème (`src/ciel.py`) : teinte et rugosité de `CABINE_PLAFOND`, grain du carreau CIEL de 64 mm à la force 0,8, cuit dans la carte de relief ; même relief que l'image commune, sans écart. Proposé à `coque` pour `COQ_PLAFOND`. Passage complet en 4K lancé dans la file.
- 6 h 40 : formes déposées (`plafond_bas.blend`, joue noire des disjoncteurs comprise) avec leurs JSON. Contrôle dans Blender : 37 840 triangles sur 40 000, aucune collision, aucune face retournée, en double, nulle ou à plus de quatre côtés ; recouvrement des textures 0,008 % ; 8,0 pixels par mm.
- 6 h 51 : cuisson coupée au milieu de la troisième passe sur sept, par un changement de réglage. 6 h 54 : relancée sans rien changer aux formes, pour reprendre les passes déjà faites.
- 8 h 10 : cuisson 4K finie, trois cartes 4096 déposées, forme basse enregistrée avec elles. Relues hors de Blender : 28 finitions sur 28 à leur teinte et à leur rugosité, 0,00 % de pixel sans forme haute, 0 défaut de livraison.
- 8 h 42 : mes premières images étaient fausses (une carte non chargée après l'enregistrement, chemins relatifs) ; refaites en rouvrant le fichier. Le haut-parleur et les creux se fondent dans le plafond.
- 8 h 48 : comparaison avec les photos 12a et 12b : la coupelle des bouches d'air est peinte du même gris clair que l'anneau, je l'avais faite en métal sombre. Finition corrigée, passes couleur et rugosité relancées (`src/recuit.py`), formes inchangées.
- 8 h 57 : demande arrêtée puis remise dans la file avec le nouveau `tour.sh`, à sa place de 8 h 45 (consigne du coordinateur). Rien n'avait commencé.
- 9 h 12 : couleur et rugosité refaites et relues, coupelle des bouches d'air en gris clair. `integration` et `socle` prévenus à 9 h 15.
- 9 h 16 : images finales regardées et montrées, images avant et après dans `sortie/images/`, `LISEZMOI.md` complété.
