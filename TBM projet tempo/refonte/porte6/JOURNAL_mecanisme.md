# Journal du mécanisme de la porte pilote (26/12)
État à 12 h 05 : module écrit, essayé dans Blender contre la version de `sortie/pieces6_porte.blend` présente à 12 h 03. **Pas assemblé, pas compilé, pas vu en jeu.**

## Fichiers
- `src/pieces6_mecanisme.py` : pieces(), DECORS, LIGNES, FEUX, PENES6, TIGE6, applique_mouvement(), REMPLACE (liste des anciennes pièces à ne plus prendre).
- `sortie/mecanisme_essai.blend` (sortie de `bl`), `sortie/mecanisme_passages.txt` (contrôle des passages), `sortie/mecanisme_valeurs_mouv.txt` (valeurs à recopier).
- `src/travail_meca/` : essai.py (construit), passages.py, fentes.py, controle.py, d3.py et d5.py (profondeurs sous S), rend.py et planche.py (images), oeil.py (points de vue), valeurs.py. `voisins.npz` : pièces voisines de `fus1.blend`. Les ed*.py sont des retouches déjà faites, à ne pas relancer.
- Images : `img/mecanisme/porte_ouverte.jpg` (ensemble), `d.jpg` (charnières, cordon, tige, seuil), `e.jpg` (les quatre pênes et leurs prises).

## Commandes
`cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh` puis `bl refonte/porte6/src/travail_meca/essai.py` (30 s), `LIMITE=1500 bl …/passages.py`, `LIMITE=1500 bl …/fentes.py`, `bl …/controle.py`.

## À faire par le coordinateur à l'assemblage
1. Charger ce module et retirer de `pieces_fus_porte_pilote` les pièces de REMPLACE et les décors `pp_tamis`, `pp_tamis_cadre` (refaits ici, mêmes noms). `cockpit_d/integration/outils/cabine.py` (l. 13 et 33) cite PP_HABILLAGE_CLAIR et PP_HABILLAGE_GRIS : noms gardés.
2. Recopier `sortie/mecanisme_valeurs_mouv.txt` dans `mouv_fus_porte_pilote.py` (PENES, TIGE) : les anciens pivots ne tombent plus sur la nouvelle surface (celui du pêne arrière était 2,9 mm au-dessus de S). Importer le module fait déjà ce changement en mémoire. Noms, angles, durées, parents : inchangés ; la direction des axes suit la nouvelle tranche.
3. PP_BRAS, PP_BRAS_NEZ, PP_BRAS_PLAQUES, PP_POCHES, PP_POCHES_VIS, PP_BOSSAGES, PP_PEAU et la poignée extérieure restent les anciens.

## Reste
- Tige basse (PP_CORDON_BAS) : elle coupe encore le bord de PP_GARNITURE_BAS de t 0,29 à 0,32 (6 paires de triangles, vers l 2464 à 2492), malgré la retombée ramenée à 4 mm côté porte ; la chape ne la touche plus.
- Le cordon vert (souple) traverse le caisson jusqu'à t 0,19 et la tranche jusqu'à t 0,32, porte encore peu ouverte.
- Joint : jusqu'à 7,9° entre deux segments aux plongées près des charnières (médiane 1,3°) ; le cahier demande moins de 4°.
- Quelques petits triangles à normale douteuse (3 dans PP_TRANCHE_SOMBRE, 2 dans PP_CADRE vers l 2373, 1 ou 2 dans PP_SEUIL).
- Non faits : `jours.py`, zebre, erreur de corde mesurée, grain et textures, niveaux de détail.
- Places des vis de la tranche ailleurs qu'à l'arrière, mécanisme interne des pênes, tamis : estimés.

## Fond noir du jeu (26/12, après-midi, défaut du contrôle indépendant « joint au droit du marchepied et pan bas arrière »)
État : fait dans `src/pieces6_mecanisme.py`, reconstruit et mesuré contre `pieces6_porte.blend` de 13 h 52. **Pas assemblé, pas vu en jeu.** Version d'avant : `src/travail_meca/avant_joint/`.
- **Pièce neuve PP_FOND_JOINT** (nœud PORTE_PILOTE, matière joint_noir, 1 568 triangles) : lèvre noire portée par la porte sur tout le tour, à 6,3 mm sous S, soit 1,3 mm derrière la lèvre fixe, qu'elle double de 2,15 mm ; dans le renfoncement du marchepied elle suit le bord de la garniture (34,5 mm sous S). Et une languette sous la tôle, derrière les lèvres du cadre, l 2100 à 2425.
- **PP_SEUIL** : dos ajouté à la contremarche ; il était invisible (face simple) vu de la cabine par l'échancrure.
- **Le compte « percées » d'`essai_montage/mesures.py` est faux** : il prend prof > 90 mm pour « rien derrière », alors que le caisson et le dos de la tôle de porte sont à 88 à 106 mm. Avant retouche, aucun rayon normal ne sortait de l'avion ; seuls 3 rayons penchés à 40° sortaient (l 2250 et 2400). Ce script comptera encore des « percées » au marchepied : y mettre 999 au lieu de 99 pour « rien touché », et compter prof > 900.
- **Reste ouvert, voulu** : au marchepied la largeur vue reste de 20 à 36 mm et le noir est à 34 mm, pas à 5 : les montants repliés occupent la place de la lèvre (l 2150 à 2355 côté entourage, 2150 à 2605 côté porte).
- **Commandes** : `bl …/scene6.py` puis `$PY …/sections6.py <image> l1,l2 [échelle]` (coupes en travers) ; `bl …/joint6.py` (normale, penchés, dix têtes ; résultat copié dans `sortie/mecanisme_joint.json`) ; `bl …/trace6.py -- "t1,t2" l1,l2` (tout ce qu'un rayon traverse). `scene6.py` et `joint6.py` lisent `essai_montage/apres.npz`.
- Image : `img/mecanisme/fond_joint.jpg` (haut : porte fermée, marchepied ; bas : porte ouverte).
- À l'assemblage : ajouter PP_FOND_JOINT aux pièces de la porte ; `essai_montage/fige` contient encore l'ancienne version.
