# Peau intérieure unique, porte pilote et cabine du TBM 960 (26/12/2026)

## Pourquoi on refait tout
L'utilisateur a vu la copie 5 dans le jeu : « il faut complètement refaire la cabine et la porte pilote », « et la cabine/fuselages est à refaire aussi ». Ses photos : `refonte/retours_copie5/16.webp` à `21.webp` (le nôtre), `22.webp` à `28.webp` (le TBM 930, écrit « TBM 930 » dessus) ; défauts décrits dans `DEMAIN_2612.md`. REGARDE-LES TOUTES avant de commencer.
Cause : autour de la porte, quatre pièces nées séparément, chacune avec son bord : garniture de porte (PORTE_PILOTE_MESH), cadre (PORTES_MESH), montant + plafond (COCKPIT_COQUE, faite dans `cockpit_d/zones/coque`), paroi de cabine (CABINE_MESH et FUSELAGE_MESH, matière TBM960_CABINE_PAROIS). D'où fentes, jour vers le sol, bords déchirés, bosses, grains différents.

## Principe obligatoire
UNE peau intérieure lisse, du pied de pare-brise au fond de cabine, gauche et droite, calée à l'intérieur de la peau extérieure existante (garder les ouvertures extérieures, le contour extérieur de la porte et la charnière : ils sont justes et le fuselage extérieur ne bouge pas ici). Cette peau est COUPÉE par des courbes communes ; deux pièces voisines ont la MÊME courbe, décalée du jeu voulu. Rien ne se raccorde « à peu près » par-dessus autre chose.

## Exigences mesurables
1. Porte fermée : garniture de porte et entourage affleurants à 1 mm près ; joint de 4 mm ± 0,5 tout autour, avec un joint noir continu visible à 3 mm de profondeur au plus. Mesuré tous les 10 mm.
2. Aucun jour : `refonte/porte6/jours.py` (lis son en-tête) sur les dix têtes. Il retrouve le jour de la photo 21 dans l'état actuel : planche `refonte/porte6/img/controle_avant.jpg`. Les hublots vus très de biais peuvent sortir en rouge : juger à l'image, ne pas excuser un vrai jour.
3. Surfaces : reflets réguliers en mode zèbre (`rendu.rend(..., mode="zebre")`), pas de bosse, pas de pli peint qui s'arrête net, pas de triangle parasite. Contours : écart de corde ≤ 0,1 mm, moins de 4° entre deux segments d'un arrondi.
4. Grain : le même sur porte, montant, plafond, paroi (même taille en mm à 5 %), fin et discret. Dans le jeu l'actuel est bien trop gros et trop creusé (photos 16, 18) ; les garnitures du vrai avion et du 930 paraissent presque lisses à la distance du pilote. Viser un motif d'environ 1 mm et une force au plus de moitié. Table : `refonte/avion/src/fuselage/jeux_fus.py` DETAILS, et `cockpit_d/socle/grains.py` (même table).
5. Ombres cuites douces : pas de halo sale autour des pastilles, pas de trait noir peint à la place d'un vrai pli.
6. Budget : porte pilote 56 000 triangles au niveau 0 ; PORTES 214 000 sommets toutes zones ; parois de cabine 30 000 triangles. Pièces cachées inutiles.
7. Noms de nœuds, animations, durées, zones de clic : inchangés (CONTRAT §4 ; PORTE_PILOTE 5,33 s ; mouvement `mouv_fus_porte_pilote.py`). À toute ouverture de 0 à 100 %, aucune pièce mobile ne traverse une fixe.
8. La tablette (`cockpit_d/integration/outils/tablette.py`), la buse d'air GAU_034, la plaque des limitations, les creux des masques à oxygène et les pare-soleil gardent leur place : lire leurs positions, ne pas les déplacer.

## Références
Le VRAI TBM 960 passe avant tout : `fuselage/recherche/portes/` (ses photos ; `g980_pil.png` est un TBM 980, il ne l'emporte jamais), https://www.tbm.aero/medias_front/pages/tbm960/PILOT-DOOR.jpg. Les photos du 930 servent à comprendre la construction et le niveau de soin (affleurement, joint, tranche à découpes, vis, crochets, gâches). NE JAMAIS copier forme, cote, texture ou texte d'un autre avion simulé : les cotes viennent du vrai avion et de notre peau. Poignée de maintien : forme demandée par l'utilisateur, déjà bonne : reprendre sa silhouette depuis `pieces_fus_porte_pilote.py` (f_creux, qv).

## Où travailler
- Sources neuves dans `refonte/porte6/src/`. NE PAS modifier `refonte/avion/src/fuselage`, `cockpit_d`, ni les projets : le montage est fait par le coordinateur. Images dans `refonte/porte6/img/`. Journal court : `refonte/porte6/JOURNAL_<ta part>.md` (état, commandes, reste à faire), tenu à jour pour qu'un autre puisse reprendre.
- Géométrie de base et dimensions : `geo_fuselage.py`/`K.flanc` et les fichiers `pieces_fus_*` (lecture), `cockpit_d/zones/coque/A_LIRE.md` (contours des voisins : casquette, plafond, masques, planche), `cockpit_d/zones/coque/sortie/bord_porte.json`.
- Modèle monté actuel, pour rendre et comparer : `cockpit_d/integration/final/projet/model` ; `refonte/porte6/vue.py` (vues comme les photos), `refonte/porte6/pieces_vues.py` (quelle pièce est où).
- Repères : modèle en mètres, x > 0 à gauche, y en haut, z vers le nez. Repère H en pouces : x à gauche, y en haut, a vers le nez. Blender = (x, −z, y) mètres. Œil du pilote : modèle (0,32 ; 0,566 ; −3,62).
- Chaque commande commence par : `cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh`. Blender UNIQUEMENT par `bl <script> …` (file d'attente partagée), chemins complets, `LIMITE=1500` pour un travail long. Jamais `read_factory_settings`, `read_homefile`, `save_userpref`. Jamais le Blender ouvert de l'utilisateur ni l'outil MCP Blender. Ne pas lancer le jeu, ne pas compiler, ne rien télécharger sauf des photos de référence. Commandes d'environ une minute, découpées. Pas d'outil advisor. Aucun fichier sur C: ni /tmp.
- Économie : le quota est compté. Ne lis pas les gros fichiers en entier (grep, extraits), pas plus d'une image utile par étape, pas de sous-agents.
- Honnêteté : écrire ce qui n'est pas fait ou pas mesuré. « Fini » ne se dit qu'après essai dans le jeu, pas ici.

## Ajouts du 26/12, 10 h 55 (après l'examen de tout l'intérieur : EXAMEN_INTERIEUR.md)
- L'utilisateur : « le fuselage est bon, mais c'est l'intérieur qui me gêne, la cabine et le poste pilote ». L'extérieur ne bouge pas.
- **Équipe cabine : lampes de plafond (M4 de l'examen)** : deux plafonniers ronds à l'avant, anneaux lumineux autour des bouches d'air, un ruban lumineux de chaque côté du panneau central, d'après les photos du vrai 960 citées dans l'examen. Garder les nœuds de lumière existants (`LUM_CABINE_*`, `CABINE_PLAFONNIERS`), matière émissive de `TBM960_LAMPE_CABINE`, 150 à 300 cd/m².
- **Équipes porte et mécanisme** : une armature claire en échelle se voit en bas à gauche près des palonniers (`PORTE_PILOTE_MESH` / `PORTES_MESH`, x 0,52 à 0,59 ; z −3,06 à −3,21). À fermer ou habiller comme sur le vrai avion, porte fermée.
- **Piège** : dans `rendu.py`, un `choix=` qui vide une catégorie (décalcomanies, verres) fait tourner `rayons.exe` sans fin. Mettre `etiquettes=False, verres=False`.
- Deux autres modeleurs reprennent en parallèle les sièges, ceintures, moquettes, escalier (« mobilier ») et le poste (« poste ») : voir `JOURNAL_mobilier.md`, `JOURNAL_poste.md`.
- **Tranché par le coordinateur (REFERENCES §9 et §10)** : tablette latérale à la mesure N960MR (y 9,0 à 9,7 ; bord |x| 21,5). Teintes : haut LIGHT SAND #CDC1AD, bas BEIGE GRAY #A59786, jonc et tablettes carbone, moquette : cartes communes de l’équipe poste, teinte 62 56 52 d’après la photo 13a (la même au poste et en cabine) ; la même teinte haute partout, porte, montants, plafond et parois, sans rupture à la limite poste/cabine.
- **Prise de main du montant oblique, demandée de nouveau par l'utilisateur (26/12, 11 h 30) : « n'oublie pas la forme qui permet de mettre les mains, le Handle here ».** Bossage moulé à bords fondus et creux d'environ 120 × 35 mm, 18 à 25 mm de profondeur, comme sur ses photos `930_porte_4.webp` et `930_prise_de_main_*` ; plus une étiquette « HANDLE HERE » dessinée par nous (objet séparé `PP_ETIQUETTE_PRISE`), qui remplace l'interdiction de REFERENCES §12. **Le contrôleur doit vérifier les deux** : présents, lisibles depuis l'œil du pilote, creux mesuré.

## 12 h 35, CORRECTION DE L’UTILISATEUR : prise de main
Le creux est du côté de la VITRE, face cabine lisse. Lire DEMANDE_PRISE_DE_MAIN.md. Module à part src/pieces6_prise.py.
