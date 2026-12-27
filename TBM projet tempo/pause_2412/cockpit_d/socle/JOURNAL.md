# Journal du socle

## REPRISE (pause demandée le 24/12/2026 à 23 h 39, écrit à 23 h 42)

Ne rien relancer avant le message « reprise » du coordinateur. C'est lui qui retire `cockpit_d/outils/PAUSE`.

**Fini**
- Bibliothèque publiée et utilisée par les sept zones ; les 22 scripts de `socle/` se lisent sans erreur, aucun fichier à moitié écrit.
- Assemblage des sept zones. Derniers contrôles de livraison, de frontière, de visibilité et de trous : 22 h 37 à 22 h 42, sur 210 522 triangles. Ils datent d'avant la coque de 23 h 09, `planche_centre` de 23 h 10, `console` de 23 h 11 et `volants` de 23 h 36.
- Export : `jeu.py` de 23 h 11 a servi à `integration` à 23 h 23 (niveau 0 : 445 nœuds, 230 318 triangles), sans la lumière d'ensemble, qui n'existe pas encore. Je n'ai pas passé `verifie_jeu.py` sur cet export-là ; celui de 22 h 57 donnait 0 échec.
- Message du coordinateur de 23 h 07, point 1 (ordre dans la file) : fait.

**En cours, sans aucun résultat**
- Une seule passe attendait dans la file depuis 23 h 33 (`travail/passe3.log`, vide). Elle n'a jamais commencé ; arrêtée à 23 h 41.
- Points 2, 3 et 4 du message de 23 h 07 : le code est écrit, rien n'est calculé. Jamais exécutés dans Blender : `ensemble.py`, `controle.facettes`, `voir_jeu.py`, et dans `passe.py` les options `redresse`, `croise`, `facettes`, `ensemble`, `voir`. S'attendre à des corrections au premier essai.
- La liste des commandes cachées (MASTER WARNING à 79 % par la casquette) est celle de 22 h 42, avant la coque de 23 h 09 : à refaire. `plafond` répond que `SUP_024`, `SUP_033` et `SUP_035` sont cachés par leur propre logement, comme sur les photos : à vérifier par ce même contrôle.
- `MODE_D_EMPLOI.md` ne parle pas encore de `passe.py`, `visibilite`, `facettes`, `ensemble.py`, `voir_jeu.py`, `etat.py`.

**Prochaine commande exacte** (outil Bash, avec `run_in_background: true`)

    T="/h/TBM 980/TBM 960/TBM projet tempo"; D="$T/cockpit_d/socle"; rm -f "$D/travail/passe3.log"; DUREE=900 bash "$T/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "$D/passe.py" -- livraison redresse controle ensemble taille=512 ech_ens=8 > "$D/travail/passe3.log" 2>&1 < /dev/null

Résultats attendus : `travail/passe3.log`, `assemblage/frontieres.json`, `caches_pilote.json`, `facettes.json`, `mouvements_croises.json`, et `ensemble/<zone>.npy` et `.json` (chiffres : `"$T/venv/Scripts/python.exe" -X utf8 "$D/ensemble.py" bilan`). Envoyer ensuite les facettes à `coque` et `plafond`, la liste des commandes cachées à plus de 20 % au coordinateur.

Quand les sept zones ont leur forme finale et leurs cartes, dans cet ordre :
1. la même commande avec `DUREE=1800` et les options `livraison controle export images ensemble vues=oeil,large lumiere=jour ech=48 taille=2048 ech_ens=20` ;
2. `"$T/venv/Scripts/python.exe" -X utf8 "$D/verifie_jeu.py"` (0 échec attendu) ;
3. la même commande avec `voir voir=0,3,4 vues_jeu=large` (les glTF relus) ;
4. vue d'ensemble montrée avec `outils/montre.py`, prévenir `integration` que les cartes `_COMP` de `socle/jeu/texture/` portent l'ombre d'ensemble, puis compte rendu final.

**À ne pas toucher**
- `zones/*/sortie/` et `zones/*/travail/cuisson/` ; `zones/coque/travail/ext_mesh.npz` (écran de la lumière d'ensemble) ; `socle/atlas/` (gravures et voyants communs) ; les scripts de `socle/`, lus par les zones et par `integration`.
- `integration/travail/jeu/` : dernier export complet (23 h 24). `socle/jeu/` est ANCIEN (22 h 16, 13 échecs dus aux zones provisoires) : ne pas s'en servir pour une copie d'essai.

**Attendu des zones** (état des dépôts à 23 h 40)
- `coque` : cartes 4K et forme haute (forme basse de 23 h 09, aucune carte).
- `plafond` : cartes 4K, et la joue noire qui ferme l'avant des disjoncteurs (dépôt de 22 h 45, aucune carte).
- `sieges` : nouvelles cartes 4K (forme basse de 21 h 54, cartes de 21 h 44).
- `planche_cotes` : quatrième passage, dessous et bord gauche refaits (dépôt complet de 22 h 34 en attendant).
- `planche_centre` : dernier passage groupé (dépôt complet de 23 h 10 en attendant).
- `console` : retouche dans la file (dépôt complet de 23 h 11 en attendant).
- `volants` : dépôt complet à 23 h 36, à repasser dans les contrôles.

## Journal

- 20 h 08 : consigne lue ; ateliers existants (`avion/src`, `poste/outils`) et relevés lus ; photos de référence regardées.
- 20 h 32 : version 1 publiée (PRET.txt, MODE_D_EMPLOI.md). La cuisson est réécrite pour le processeur, car la carte graphique est réservée au simulateur ; essai en cours.
- 20 h 40 : version 2 publiée. Chaîne entière prouvée sur une platine d'essai (1 306 triangles en forme basse, 13 578 faces en forme haute) : rangement, cuisson en 2048 en 161 s, gravures, contrôles sans défaut.
- 20 h 47 : cuisson en 4096 prouvée au processeur (415 s, 1,2 Go) ; passes d'occlusion mises à demi-taille pour gagner du temps. Export vers le jeu écrit (jeu.py, verifie_jeu.py), à essayer.
- 21 h 08 : premier assemblage (planche_centre seule, 156 nœuds, 19 531 triangles) ; l'atlas commun, les contrôles de frontière et la vue de l'œil marchent.
- 21 h 13 : export essayé (cinq niveaux, pièces emboîtées, deux mouvements par nœud, animations, occulteur, collisions) : 0 échec au contrôle ; demandes de comportements et g3000 faites.
- 21 h 27 : assemblage de cinq zones (planche_centre avec ses cartes 4K, planche_cotes, console, volants, plafond) : 732 nœuds, 132 319 triangles ; vue d'ensemble montrée (`24_212727_socle.jpg`). Manquent coque et sieges.
- 21 h 34 : sièges reçus (43 988 triangles) : 786 nœuds, 176 307 triangles. Frontières : console contre lèvre du bas de planche, bagues des volants contre leurs plaques ; faces retournées signalées à volants (palonnier) et plafond (basculeurs).
- 21 h 36 : mon export provisoire a pris 16 Go (coordonnées de texture en mm dans les zones pas encore mises à plat) ; processus arrêté aussitôt, cause corrigée, et un plafond de 5 Go est maintenant posé sur chaque Blender qui charge atelier.py.
- 21 h 58 : coque déposée, les sept zones ont leurs volumes. Passe complète mise dans la file (livraison, frontières, export, deux vues). Un agent d'intégration lit socle/jeu.
- 22 h 27 : premier assemblage des sept zones (203 830 triangles) : livraisons, frontières, export (LOD0 207 108 triangles, dernier niveau 438 sommets, 682 positions rejouées dans le glTF), deux vues. Vue d'ensemble montrée. Notes envoyées aux sept zones.
- 22 h 46 : contrôle de visibilité ajouté (part de chaque commande cachée par une autre zone) et vues à fond magenta : MASTER WARNING caché à 79 % par la casquette, une vraie fente à l'avant des disjoncteurs. Zones prévenues.
- 23 h 13 : message du coordinateur (simulateur fermé, ordre de passage, occlusion d'ensemble, contrôle de visibilité à 20 %, facettes à plus de 3°). Ordre donné aux zones ; `ensemble.py` (lumière du ciel à travers les vitres, trois rebonds, toutes les zones comme écrans), `controle.facettes`, liste `caches_pilote.json` et mouvements contre les autres zones écrits, en attente d'une place.
- 23 h 42 : pause demandée. Passe en attente arrêtée avant d'avoir commencé, aucun processus du socle ne tourne, partie REPRISE écrite en tête.
