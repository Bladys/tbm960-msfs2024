# Groupe de parc « Raystudio GPU TBM SERIES » : cahier de la famille `gpu`

La demande, mot pour mot : « modélise le Ground power unit qui sera relié a l'avions (quand l'utilisateur le voudra le lié dans msfs 2024) ». C'est **le projet dessiné par la personne elle-même** (marque Raystudio) : le chariot doit être reconnaissable au premier coup d'œil à côté de ses planches, et crédible comme une vraie machine (soudures, vis, joints, charnières, câbles, intérieur).
Dans le simulateur : le chariot arrive près de l'avion à la demande, on ouvre la trappe de l'avion, le câble se déroule jusqu'à la prise, l'écran affiche 28 V, l'avion est alimenté.

## Références
- `$FD/references/A_chariot.png` : planche A, image réaliste (**la meilleure pour les volumes, les chanfreins, les matières**) ; `C_vues.png` : planche C, vues droites. Planches entières : `H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/groupe_de_parc/planche_A_photo.png`, `planche_B_blanche_2060.png`, `planche_C_sombre_2050.png`.
- Vues agrandies de la planche B : `H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/01_Vues_4K/01_Avant.png 02_Gauche.png 03_Droite.png 04_Arriere.png 05_Dessus.png` ; détails : `.../04_Details_4K/01_Panneau_commande.png 02_Connecteur.png 03_Anneau_levage.png 04_Grille.png 05_Roue.png 06_Logo_Raystudio.png`.
- **144 faits numérotés, avec toutes les mesures** : `H:/TBM 980/TBM 960/TBM projet tempo/ailes/faits/faits_groupe_de_parc.txt` (le fait N est à la ligne N + 2 ; lis au moins les faits de ta fiche, avec `sed -n '10,40p'`). A : échelles ; B : formes ; C : matières ; D : trappe et prise de l'avion ; E : prise, fiche et câble normalisés ; F : vrais chariots ; G : simulateur.
- Vrais matériels (pour le réalisme mécanique) : même dossier de recherche, `chariot_itw1400_*.{jpg,png}`, `chariot_jetgo900_*.jpg`, `chariot_powervamp_*.png`, `chariot_guinault_*.jpg`, `avion_TBM960_*prise*`, `prise_avion_MS3506C_p1.png`, `fiche_parc_MS25488F_p1.png`, `cable_*.png`, `fiche_ramptech_*.jpg`.

## Repère et cotes
Origine : au SOL, au milieu, sous la face avant de la caisse. x = gauche du chariot, y = hauteur, a = vers l'avant (0 = face avant ; l'arrière de la caisse est à a = −81). Lis `$FD/cotes_gpu.py` (= G) **en entier** : `G.pt(s, h, lat)` convertit les millimètres des planches (s vers l'arrière, h hauteur lue sur la planche B, lat vers la gauche) en pouces H. Les dessins étant plus hauts que leurs cotes imprimées, `G.Y(h)` réduit les hauteurs au-dessus de 600 mm (toit à 1380 mm). Un rond reste rond : place son centre avec `Y`, ne l'écrase pas.

Groupes : `SOL` (racine, fixe au sol), `CHARIOT` (tout le chariot, parent SOL : il arrive de l'avant à reculons), `PORTE` (porte du flanc gauche, charnière en haut). Les autres groupes sont déclarés par leur module.
Commandes (toutes de 0 à 1, 0 au repos) : `approche` (0 = en place, 1 = 3 m devant), `porte`, `cable` (0 = câble rangé sur le chariot ; de 0,001 à 1 = câble déroulé, la fiche va du sol à la prise de l'avion), `arret` (coup de poing), `marche` (bouton vert), `selecteur`, `sectionneur`, `ventilo` (un tour).
Planches de texture : `P` caisse peinte (coque, porte, toit, grilles), `N` châssis (châssis, pare-chocs, roues, garde-boue, arceau), `U` pupitre (face avant, commandes, face arrière, intérieur, câbles, fiche). `V` glaces, `L` lumières.
Finitions propres au chariot : `gpu_blanc gpu_chassis gpu_arceau gpu_grille gpu_fond gpu_rouge gpu_jaune gpu_jante gpu_moyeu gpu_gaine gpu_traceur gpu_tole_int gpu_transfo gpu_bobinage gpu_isolant gpu_carte gpu_barre`, `glace_claire glace_rouge glace_ambre`, `lumiere_blanche lumiere_rouge lumiere_ambre lumiere_verte` ; plus toutes celles de `finitions.py` (`visserie`, `inox`, `inox_poli`, `caoutchouc_noir`, `pneu`, `pneu_use`, `plastique_noir`, `joint_caoutchouc`, `cadmium_jaune`, `cuivre`, `cable_blanc`, `gaine_noire`, `ecran`, `alu_brut`, `plaque_alu`…).
Genres de `FEUX` : `phare` (blancs avant), `arriere` (rouges), `gabarit` (ambre), `gyro` (dômes), `ecran`, `voyant`, `interieur`.

## Limites entre modules

| Zone | Qui fait quoi |
|---|---|
| Coque, porte, toit | `caisse` : tôles blanches (flancs, montants avant et arrière chanfreinés, toit, biseaux), porte gauche qui s'ouvre et panneau droit identique mais fixe, trappe carrée du flanc droit, verrou, charnière, joints, retours de tôle, encadrement de l'ouverture de porte ; grilles en L des deux flancs, bande claire, quart arrière noir ; bande noire du bas (h 598 à 681) avec la lampe ambre ; capot relevé du toit, bouchon rond, coins noirs, anneaux de levage, dômes |
| Face avant | `pupitre` : panneau noir entre les montants (|lat| ≤ 316, de h 598 au toit), poche et pupitre, écran, commandes, poignées, platine et boîte de sortie du câble ; **arceau** et ses brides |
| Face arrière | `pupitre` : panneau noir entre les montants arrière, grille arrière, verrou, renfoncement des deux connecteurs, sectionneur rouge, vis |
| Bas | `chassis` : plateau, jupes, longerons et traverses, dessous, pare-chocs avant et arrière avec leurs feux, catadioptres, garde-boue, essieux, suspension, roues, crochet, attelage, boucles d'arrimage |
| Dedans | `interieur` : tout ce qui est derrière la porte gauche et derrière les grilles : plancher et cloisons (tôle zinguée ou noire), transformateur, redresseurs, selfs, contacteur, barres, ventilateurs, cartes, faisceaux, vérin à gaz de la porte, éclairage ; fond noir derrière les grilles pour qu'on ne voie pas à travers |
| Câble | `cable` : câble enroulé (`CABLE_RANGE`) et ses crochets, câble déroulé jusqu'à l'avion (partie fixe `CABLE_FIXE`, partie souple `CABLE` à plusieurs os), fiche MS25488 (`FICHE`) |
| Marquages | `marquages` : tous les dessins (logo, textes, bandes, triangles, étiquettes du pupitre, pages d'écran, plaque) et leur pose (`DECORS`) sur les pièces des autres |

Noms imposés (le module `marquages` et l'export s'en servent) : `CAISSE_PORTE_G` et `CAISSE_PANNEAU_D` (grands panneaux des flancs), `CAISSE_FLANC_G` et `CAISSE_FLANC_D` (tôle fixe autour), `CAISSE_QUART_G` et `CAISSE_QUART_D` (quarts arrière noirs), `CAISSE_BANDE` (bande noire du bas), `PUPITRE_PANNEAU` (face plane des commandes), `PUPITRE_FACADE` (panneau noir avant), `PUPITRE_ECRAN` (dalle de l'écran, atlas L), `PUPITRE_ARRIERE` (panneau noir arrière), `SORTIE_CAPOT` (capot de la sortie du câble).
Jeu entre deux modules : la coque s'arrête à |lat| = 316 devant et derrière ; le panneau du voisin passe 1 mm derrière la tôle blanche, avec un recouvrement de 6 mm au moins. Le plateau (h 570 à 596) appartient au châssis ; la bande noire commence à h 598.
Budget (triangles, maximum) : caisse 22 000, chassis 30 000, pupitre 19 000, interieur 15 000, cable 11 000, marquages 1 500.
