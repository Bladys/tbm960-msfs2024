# Poste détaillé du TBM 960 : ce que contient ce dossier

Écrit par `socle/jeu.py` à partir des formes basses des zones (`zones/*/sortie/*_bas.blend`). Rien ici ne se modifie à la main : on relance l'export.

| Fichier | Contenu |
|---|---|
| `model/TBM960_COCKPIT_LOD0..4.gltf`, `.bin` | Le poste, du niveau vu du siège au niveau vu de loin (un seul matériau, moins de 500 sommets, taille entière) |
| `texture/` | Cartes `_ALBD` (couleur), `_COMP` (occlusion, rugosité, métal), `_NORM` (DirectX) de chaque zone, atlas `CKP_GRAVURES` et `CKP_VOYANTS` avec leur carte `_EMIS` |
| `TBM960_COCKPIT_NIVEAUX.xml` | Seuils de taille à l'écran des cinq niveaux, à reprendre dans le XML du modèle |
| `animations.json` | Pour chaque animation : le nœud, le genre, les bornes, et le pour cent de chaque position nommée |
| `mouvements.json` | Les mouvements des zones tels qu'ils étaient au moment de l'export |
| `noeuds.json` | Pour chaque nœud : son parent, ses triangles, sa taille, ses matières, les objets fondus dedans, son pivot |

## Règles tenues

- Repère du jeu : x vers la gauche de l'avion, y vers le haut, z vers le nez, en mètres. Un nœud au repos n'a qu'une translation, sauf les nœuds de lampe `LUM_POSTE_*`, dont le +Z donne l'axe du faisceau.
- Chaque nœud porte `ASOBO_unique_id` ; l'animation a le nom du nœud. Second mouvement du même nœud : `<nœud>_ROTATION` ou `<nœud>_TRANSLATION`.
- Animations de 0 à 100 images ; poussoir : 0 % = relâché ; molette sans fin : 0 à 100 % = un tour.
- Tout le poste est porté par `COCKPIT_VIB_X` puis `COCKPIT_VIB_Y` (vibrations, ±5 mm, repos à 50 %). `PANEL_COLLISION`, `WINDSHIELD_COLLISION` et `COCKPIT_OCCULTEUR` sont directement sous la racine, au niveau 0 seulement.
- Pièces fixes fondues par zone (`COCKPIT_<ZONE>`) ; les pièces fixes sur lesquelles on clique restent séparées (`comportements/noeuds_a_part.json`).

## Contrôle

`python socle/verifie_jeu.py [dossier]` relit les fichiers : bornes, normales, triangles nuls, coordonnées de texture, cartes citées, noms, animations, taille du dernier niveau, et rejoue chaque position de `mouvements.json` (écart au plus 0,25 mm).
