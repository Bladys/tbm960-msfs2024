# Compte rendu : barre du capot, bâti moteur, dedans des portes

Repères : pouces, x vers la gauche, y vers le haut, s vers l'arrière. [V] lu sur la vidéo du vrai 960, [E] estimé.
Côté droit : aucune photo du vrai. Tout y est le miroir du gauche [E].

## Ce que le joueur voit de neuf
1. **Le pied de la barre, des deux côtés.** La tige verte en Z fait une seule pièce avec la barre : elle se coude, entre dans le bas de la bouche ouverte du gros tube blanc, longe le fond et ressort par un trou percé dessous. L'épingle passe dans son bout, avec son œil, son anneau, un manchon serti et un câble fin gainé tenu à la barre par une languette rivetée. La bouche est ronde, à paroi visible, sombre dedans. Le bras à rubans a reculé, un gousset blanc soudé le relie au gros tube.
2. **Rien ne reste sous le tube quand la barre s'en va** : la pièce fixe et sa rondelle inventée sont supprimées.
3. **La barre** : aluminium clair de haut en bas, deux tubes télescopiques nets, rivets, bouton à ressort, chape du haut usinée. Rangée, elle est tenue par une agrafe noire et posée sur un patin beige épais, à un demi-pouce de plus de la porte.
4. **Le bâti** : tubes blancs brillants ronds (32 côtés), cordons de soudure aux nœuds, ferrures arrière serrées sur les tubes, silentblocs et leurs vis, rubans bruns à bords nets, liens bleus dont la boucle, la tête et la queue sont vraies.
5. **Le dedans des portes** : une seule tôle brun olive, trois nervures rondes, retour du bord visible, plus de bandes noires ni de dents de scie ; loquet avant étroit et poli, crochet du milieu épais à deux têtes rondes, joint rouge rond et continu, charnière à piano verte sur toute la longueur avec son axe et 31 rivets, coupelle gris vert au dos de la prise d'air (porte gauche). Le bord avant et le bord arrière de la porte suivent la vraie courbe : plus de facettes contre le ciel.
6. **Les palettes des loquets** (oubli signalé à 5 h 45) : porte ouverte, chaque loquet se dresse au-dessus du bord, plaques PUSH, profil en U, petit crochet recourbé. À l'avant gauche, place, sens et levée (109°) lus sur la vidéo à 934 s [V]. Le loquet arrière se lève aussi : c'est lui que montre l'image 930_7, à côté de la chape ; sur le vrai 960 il est hors cadre [E]. Mouvement en un quart de seconde, avant que la porte parte [E]. Porte fermée, rien ne change dehors.

## Triangles, par pièce (fabrication complète de 7 h 59)
| Pièce | Avant | Maintenant | Permis |
|---|---|---|---|
| BATI_MOTEUR | 7 472 | 11 072 | 12 000 |
| RUBANS_BATI | 19 177 | 9 882 | 10 000 |
| SILENTBLOCS | 4 250 | 7 466 | - |
| TIGE_G + TIGE_D | 2 333 | 6 892 (2 x 3 446) | 7 000 |
| TIRANT_G + TIRANT_D | 566 | 1 048 (2 x 524) | 1 400 |
| FERRURE_TIRANT_G, _D | non relevé | 1 940 chacune | - |
| CROCHET_TIRANT_G, _D | 308 | supprimées | 0 |
| PORTE_G_INT + PORTE_D_INT, coupelle comprise (291) | 13 192 | 18 016 (9 339 + 8 677) avec les étiquettes ; 17 896 sans | 18 000 |
| PALETTE_G, _D, PALETTE_AR_G, _AR_D (nouvelles) | 0 | 400 chacune | 400 |
| VIS_PORTE_G / VIS_PORTE_D | non relevé | 2 558 / 2 094 | - |
| CADRE_PORTES / JOINT_ROUGE | non relevé | 3 152 / 5 928 | - |

## Contrôles (sur la fabrication complète de 7 h 59, journal travail/controles.log)
- **Barre contre tout le compartiment et la porte**, deux côtés, 19 images de 0 à 100 : rien, sauf l'œil du tirant posé dans sa chape (contact voulu) et, aux images 92 à 95, l'épingle, son câble et le manchon du bas qui traversent la paroi du tube blanc de 0,03 in au plus (un dixième de seconde).
- **Bouts libres** : 2 sur 31 tracés, les deux queues d'épingle, libres sur le vrai. Tout le reste part d'une pièce et y arrive.
- **Porte contre le reste**, images 0 à 70 : joint rouge écrasé de 0,08 à 0,21 in ; le retour de la tôle touche le cadre de 0,07 in et le pied de la charnière fixe (caché). La peau extérieure (pas à moi) entre de 0,09 in dans BANDE_CENTRALE et de 0,85 in dans BANDE_CENTRALE_INT porte ouverte : défaut d'origine.
- **Palettes** : quatre palettes, 10 images de 0 à 100 : elles ne coupent que leur propre logement et le bord de tôle où passe leur axe ; aucune pièce fixe, aucune autre porte (travail/coll_palettes.log).
- **Export au format du jeu** (essai complet de la chaîne, essais/chaine_moteur/final1, 8 h 44) : les dix pièces mobiles sont présentes aux niveaux 0, 1 et 2, sous la bonne porte ; menées par l'animation du glTF sur 13 images, elles suivent articulations.py sans glissement (0,07 in au plus entre deux clés). Outil : outils/export_bc.py. Au niveau 3 seules les portes bougent, la barre n'y est plus une pièce à part.
- L'alerte « TIGE_G/D présente à 0 % » du contrôle de la chaîne est fausse (la tige est cherchée avant son quart de tour) ; signalé, DEMANDES.md point 13.

## Vu en images (matières finales 4096 de l'essai final1, 25/12 de 9 h 10 à 10 h)
- Six images du vrai avion (865d, 865g, 877, 874, 934, 854) et 846 porte à 65° : pied, tige, épingle, câble, rubans, liens, charnière, étiquettes, joint, crochet et palette avant tombent en place. Planche : images/avant_apres.jpg ; toutes les vues : images/apres/.
- Bouches des deux côtés à 30 cm, bâti des deux côtés, dedans des deux portes, onze images du mouvement de 0 à 1, porte fermée vue de dehors : ni trou, ni facette sur mes pièces, ni pièce restée en arrière.
- Teinte du dedans de la porte : rapportée à l'étiquette collée dessus, 0,053 chez nous et 0,053 sur le vrai (934 s).
- De loin, niveau 1 à 8, 10 et 13 m (outils/niveaux_vus.py, lancé par la chaîne) : moins de 0,3 pixel de jour sur 10 000.

## Reste faux ou estimé
1. **Au niveau 1 (8 à 13 m), la tôle perce les deux étiquettes de la porte gauche** : 18 % de « OILS », 62 % de « Oil system capacity », de 0,008 in au plus. La correction est d'une ligne dans exporter_moteur.py (pas à moi) : DEMANDES.md point 15. Non faite, non essayée.
2. Dedans des portes : 18 016 triangles avec la coupelle et les étiquettes, 16 de trop si l'on compte tout ensemble.
3. Épingle et câble : 0,03 in dans la paroi du tube aux images 92 à 95.
4. [E] : tout le côté droit, le loquet arrière et sa palette, le mouvement des palettes (images 0 à 8), l'agrafe et le patin de la barre rangée, le chemin exact de la barre.
5. Pas à moi : PLENUM_RACCORD passe à 0,08 in de l'axe du bras droit du bas (s 38,7 à 44,1) ; la peau extérieure des portes entre dans BANDE_CENTRALE_INT porte ouverte ; feuille fixe de la charnière (pieces_alentour.longeron).
6. Pas de gros plan refait, en matières finales, de la chape du haut, de la coupelle ni du crochet du milieu : vus seulement de plus loin (porte_g_dedans, plus/coupelle, plus/etiquettes). Plan prêt : outils/plan_chape.txt.
7. Rien n'a été vu dans le jeu.

## Fichiers et fonctions changés (T/refonte/avion/src)
- `pieces_bati.py` : tout le fichier (`_struts`, `crochet_noeud`, `_noeud`, `_raccord_tubes`, `cordon`, `bati_moteur`, `lien`, `_biais`, `_ruban`, `rubans_bati`).
- `pieces_capot.py` : `_tirant`, `tirant_porte`, `ferrures_tirant`, `dedans_porte`, `_tranche`, `raidisseurs`, `feuille_charniere`, `crochet_bas`, `ferrure_loquet`, `loquet` (rend à part le logement et les plaques), `loquets`, `palette`, `palettes`, `repere_palette`, `coupelle_event`, `cadre_joints`, et leurs aides `_table_peau`, `_sur_peau`, `_pas_courbe`, `_bosse`, `_rivet`, `_serti`. La forme extérieure du capot, de la prise d'air et des échappements n'a pas changé.
- `articulations.py` : mouvement de TIRANT_G/D et TIGE_G/D (plusieurs temps, quart de tour de la tige), et les quatre palettes (`PALETTE = (0, 8)`) ; `mouvement(d, i)` et `pose_etat(d, k)`, que l'export utilise déjà.
- `construire_moteur.py` : mes lignes seulement (PORTE_x_INT faites par `raidisseurs`, CROCHET_TIRANT_x retirées, deux lignes pour les palettes, densités de texture TIGE 2,2, TIRANT 1,6, FERRURE_TIRANT 1,4).
- Rien d'autre. Copies de départ : `refonte/barre_capot/avant/`.
