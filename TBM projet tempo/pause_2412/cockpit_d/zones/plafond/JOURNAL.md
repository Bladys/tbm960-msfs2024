# Journal de la zone plafond

## REPRISE (pause demandée par la personne, écrit le 24/12/2026 à 23 h 41)

Ne rien relancer avant le message « reprise » du coordinateur. Aucun calcul à moi ne tourne.

**Fini**
- Toutes les formes : panneau supérieur, plafond du poste, 83 places de disjoncteurs, 338 gravures, 110 mouvements, 14 voyants.
- Dernier dépôt complet : `sortie/plafond_bas.blend` de 22 h 45 et ses fichiers JSON de 22 h 42, en couleur provisoire. Contrôle de ce dépôt : 37 933 triangles sur 40 000, aucune collision, aucune face retournée ni en double.

**En cours**
- **La cuisson 4K n'a jamais commencé** : elle attendait son tour, puis la file a fermé. Il n'y a donc ni cartes dans `sortie/texture/`, ni `plafond_haut.blend`, ni images finales, ni `LISEZMOI.md` (brouillon : `travail/LISEZMOI_brouillon.md`).
- `src/` est en avance sur le dépôt. Corrections faites depuis 22 h 45, jamais passées dans Blender :
  - titre « ELT », dépliages qui se recouvraient, faces confondues, faces à plus de 4 côtés, filets de la bande, joue avant des disjoncteurs ;
  - fonds noirs derrière les basculeurs et les poussoirs (on voyait au travers par leur jeu) ;
  - parois des creux du plafond en retrait de 1 mm du trou de `coque` (0,6 mm pour la molette), dont le bord se voyait à l'intérieur ; charnière de PASSENGER OXYGEN avancée de 1 mm avec sa paroi ;
  - joue avant des disjoncteurs prolongée vers le bas, pour une fente de 4 mm sur 0,5 mm.
- Vérifié hors de Blender à 23 h 38 : aucune pièce ne se traverse (`verif.py`) ; plus aucun jour à travers les commandes du plafond.
- **Pas encore revérifié** : la fente des disjoncteurs après correction ; garde et levier de PASSENGER OXYGEN dans toutes leurs positions ; compte de triangles, dépliage et faces confondues.
- **Reste faux** : un coin du creux OXYGEN (`SUP_035`) laisse voir 0,4 à 0,8 mm² de garniture.

**À lancer à la reprise**, depuis `zones/plafond/src`, dans cet ordre
1. Contrôles rapides, sans Blender (`PY` = `"/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8`) :
   `PY verif.py` ; `PY ../travail/mesures/couples.py` ; `PY ../travail/mesures/jour_pieces.py DRO_ DIS_00` ; `PY ../travail/mesures/intrus.py`
2. Le passage qui livre tout (contrôle, cuisson 4K, deux images), en tâche de fond :
   `rm -rf __pycache__; DUREE=1800 bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python construit.py -- gravures livre controle cuit v:oeil_haut v:disj < /dev/null > ../travail/construit.log 2>&1`
3. Lire `travail/construit.log` : triangles, collisions, recouvrement, « pixels sans forme haute » sous 0,1 %, facettes, défauts de livraison. Regarder `travail/vues/oeil_haut_bas.png` et `disj_bas.png`, les montrer avec `montre.py`, écrire à `integration/A_LIRE.md`, finir le `LISEZMOI.md`.

**À ne pas toucher** : `src/` ; `sortie/ouvertures.json` (`coque` perce ses trous avec) ; `sortie/plafond_bas.blend` et ses JSON tant que le passage n'a pas réussi ; `travail/mesures/*.npy` (caméras calées sur les photos). Copie de sécurité : `travail/sauvegarde_24_2340/`.

**Attendu des autres zones**
- `coque` : garniture finale aux deux bouts du panneau supérieur (plis signalés à 23 h 11) ; petit jour vu du copilote à x −22,1 à −22,3, y 0 à 1. Ses trous de projecteurs sont corrigés depuis 23 h 31.
- `integration` : dire si le triangle blanc en pointillés est bien mon étiquette PANEL EMER (réponse déposée chez eux à 23 h 23), sur la version 2.
- `socle` : ordre de passage dans la file ; ombre d'ensemble après ma cuisson.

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
