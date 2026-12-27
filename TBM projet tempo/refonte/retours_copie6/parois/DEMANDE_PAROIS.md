# Demande : bords des parois autour du pare-brise (27/12, 2 h)

Avion : Daher TBM 960 pour MSFS 2024. L'extérieur du fuselage est bon : NE PAS y toucher. Le vrai 960 l'emporte (`refonte/porte6/refs/video_n1253c/FICHE.md` et ses images).
La réunion neuve est faite : `refonte/porte6/montage/fus/fus1.blend` (1 h 55). Les ombres ne sont pas encore cuites : c'est le moment de corriger une forme. Après la cuisson, tout changement de forme de la planche C coûte 30 minutes de calcul.

## Les trois défauts
1. **Haut du montant central du pare-brise : bord déchiré, en dents de scie**, visible depuis l'œil du pilote (image `refonte/retours_copie6/lumiere/controle/z_montant.png`). C'est une forme : une bande claire de TBM960_CABINE_PAROIS et le noir de CABINE_FOND_TOLE (fabriqué par `cockpit_d/integration/outils/doublure.py`, à l'intégration) se traversent ou se découpent de travers. Trouver quelle pièce dépasse de laquelle (rendu par pièce, coupe), puis donner un bord net et continu, comme sur le vrai.
2. **Jonc et habillage du pare-brise qui s'arrêtent court vers a = -115,4** : en se penchant au-dessus de la planche on voit la tôle noire (CABINE_PAROIS puis CABINE_FOND_TOLE), des deux côtés. Les prolonger sous la casquette, ou les finir proprement contre elle. La casquette vient d'être refaite (COQ_CASQUETTE dans `cockpit_d/zones/coque/sortie/coque_bas.blend`) : ne pas la modifier, garder au moins 1 mm avec elle.
3. **Trait clair en pointillés en travers du sol, à la limite poste / cabine (a = -152)** : image `lumiere/controle/z_sol.png`. Dire si c'est la forme (jour, faces confondues) ou seulement le moteur de rendu ; corriger si c'est la forme.

## Où regarder
- Peau commune : `refonte/porte6/src/peau.py` (module K). Pare-brise : `PP6_PARE_BRISE` dans `refonte/porte6/src/pieces6_porte.py` (l. 482 à 490), `cadre_pb` / `montant_pb` dans `refonte/avion/src/fuselage/pieces_fus_vitrage.py` (l. 296-297). Plafond du poste, montant central compris : COQ_PLAFOND (zone coque ou plafond, voir `refonte/porte6/JOURNAL_poste.md` l. 43).
- `cockpit_d/integration/outils/cabine.py` l. 8 et 32 : l'intégration RETIRE VITRE_PB_CADRE_INT et VITRE_PB_MONTANT_INT, la coque du poste a les siens. Une bande visible dans fus1.blend peut donc ne pas exister dans l'avion, et l'inverse : juger sur un modèle assemblé.
- Repères : modèle en mètres, x > 0 à gauche, y vers le haut, z vers le nez. a (pouces) = z / 0,0254. Œil pilote (0,32 ; 0,566 ; -3,62). Blender = (x, -z, y).
- Rendus : `refonte/porte6/vue_ciel.py <projet/> <sortie> nom=o:t:champ`, `refonte/porte6/vue.py`, `coupes.py`, `carte.py`, `coin_pieces.py`, `jours.py`. Modèle assemblé de la copie 6 : `cockpit_d/integration/final/projet` (LECTURE SEULE : des dossiers d'essai y sont liés par liens physiques, donc ne jamais réécrire un fichier en place ; copier, puis essayer sur la copie).
- Mode d'emploi du calcul : `. refonte/env.sh` puis revenir au dossier ; `bl script args` pour Blender (file d'attente, chemins complets, `LIMITE=` secondes). Ne jamais nommer une variable O, P, B ou BOPT.

## Préférence
Si la correction peut se faire dans `doublure.py` ou dans une zone du poste SANS changer les pièces de la planche C de fus1.blend, la préférer. Sinon la faire quand même et dire exactement quoi reconstruire (`montage.sh <module>`, `reunion.sh`).

## Interdits
- Ne pas lancer `reunion.sh`, les cuissons, l'export, l'intégration, la compilation, l'installation, ni le jeu : c'est au coordinateur.
- Ne pas toucher : extérieur, casquette, porte pilote, prises de main, console, ni les fichiers de `refonte/retours_copie6/lumiere/` (une autre équipe y travaille encore), ni `ensemble.py`, `cuire_fus.py`.
- Sauvegarder tout fichier avant de le changer dans `refonte/porte6/avant_montage/retours6_parois/`.
- Pas de dossier voisin de l'utilisateur, pas de Blender ouvert de l'utilisateur, pas de `read_factory_settings`, `read_homefile`, `save_userpref`. Pas de suppression récursive sous `refonte/decoupe/projet`.
- Commandes : une minute environ chacune, découpées ; jamais de recherche récursive sur H:. Jeu ouvert = un seul calcul léger.

## À rendre, dans `refonte/retours_copie6/parois/`
`JOURNAL.md` (cause prouvée de chaque défaut, ce qui est changé, ce qui reste, commandes de la suite), `planche.png` (avant / après au même cadrage : œil pilote, œil copilote, penché au-dessus de la planche ; le vrai 960 à côté).
