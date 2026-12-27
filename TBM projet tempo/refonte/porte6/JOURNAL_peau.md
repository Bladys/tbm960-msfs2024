# JOURNAL peau : surface intérieure commune, courbes, outils (26/12/2026)

## État
- `src/peau.py` (numpy seul) : écrit, tous les exemples de l'en-tête essayés, 62 essais sans échec dans `$PY` ; dans Blender 5.2 (numpy 2.3.4, sans scipy) 61 essais sans échec, `vers_blender` compris ; les deux dégagements de porte n'y ont pas été lancés.
- `src/peau_table.npz` : la surface. Ne pas la refaire (`peau_construit.py`) sans prévenir les autres modeleurs : tout bougerait.
- `src/peau_essais.py` : essais. `src/peau_images.py` : images. `src/travail/` : brouillons, mesures de S (`surface.py`), caméras des photos (`releve_camera.py`).
- Rien d'autre n'a été modifié dans le projet. Rien n'a été essayé dans le jeu.

## Commandes
    cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh
    $PY refonte/porte6/src/peau.py                 # exemple, 6 s
    $PY refonte/porte6/src/peau_essais.py          # tous les essais, 3 min ; VITE=1 saute les dégagements ; ESSAI=decoupe filtre par nom
    $PY refonte/porte6/src/travail/surface.py      # épaisseur, courbures, accessoires de plafond
    $PY refonte/porte6/src/peau_images.py          # img/peau_vues.jpg et img/peau_zebre.jpg

## Mesures
- S sous la peau extérieure : 47,8 à 116,6 mm sur 78 423 points utiles, aucun dehors. Le plus mince est au bas de la soute (a -262).
- Lissage : normales à 0,89° au plus sur 5 mm ; plus petit rayon 285 mm ; saut de courbure sur 6 mm 0,65 /m au plus.
- Joints (tous les 10 mm) : porte pilote 3,95 à 4,09 mm, marche 0,040 mm ; porte cabine 3,97 à 4,05, marche 0,069 ; issue 3,95 à 4,06, marche 0,043.
- Contour de porte : 3,96° au plus entre deux segments, flèche 0,082 mm.
- Découpe : 15 panneaux, aucun recouvrement sur 57 665 points ; aucun point hors panneau à plus de 2 mm d'un bord (c'est le jeu).
- UV, centiles 2 et 98, mm d'UV par mm réel : panneaux 0,959 à 1,037 ; ébrasements jusqu'à 0,915 et 1,056, donc un peu hors des 5 % du cahier ; aucune en miroir.
- Triangles, parois et plafond de cabine : 27 982 avec maille_mm=(60, 140), pas_mm=40, n_arc=2, garde_mm=0, bord_trous_mm=0, retombee_trous_mm=0 (budget 30 000, ébrasements non compris).
- Buse GAU_034 : sa face est à 0,9 mm devant S. Accessoires du plafond : -2,6 à +1,0 mm.

## À savoir avant de s'en servir
- Ouverture des portes : passage mini calculé 0,4 mm (pilote, chant de 10 mm) et 0,1 à 0,3 mm (cabine), pour une paroi de baie d'équerre sur 12 mm puis droite jusqu'à la tôle. C'est positif mais serré : creuser la baie ou dépouiller le chant arrière, et relancer `K.degagement` sur la pièce finie.
- Boîte du tuyau de masque : elle n'est qu'à 7 mm (F1) et 10 mm (R1) de la glace du hublot. Elle garde sa place ; l'ouverture du hublot a été resserrée en haut, il reste 4,9 et 5,2 mm de garniture : bord_mm=1 à cet endroit.
- Montant oblique : 50 mm seulement entre la tôle de porte et le pare-brise. Il reste 33 mm de garniture visible.
- `montant_arriere` passe derrière le masque : son trou est partagé entre panneaux du poste et de cabine (déjà fait dans `decoupe`).
- Trappes SUP_030 : à environ 6 mm du coffret supérieur.

## Reste à faire, ou pas mesuré
- Caméras des photos retrouvées à peu près : erreur jusqu'à 9 px (photo 20), 30 px (16), 37 px (21), 70 px (17), sur des images de 2 000 px (955 pour la 21). La comparaison est visuelle.
- S n'a pas été testée contre la tablette, la plaque des limitations, les pare-soleil, les sièges ni les volants ; le contact casquette / planche est relevé à ± 0,3 po.
- `jours.py` n'a pas été lancé sur ces panneaux : c'est aux pièces finies de le passer.
- Hauteur de la ceinture en cabine : y 9,0 à 9,7 (mesure N960MR) ; une autre source du projet donne 11,6. À trancher ; elle se change dans `_y_ceinture`.
- S ne contient ni accoudoir, ni poche, ni jonc, ni coffret, ni volume de casquette.
