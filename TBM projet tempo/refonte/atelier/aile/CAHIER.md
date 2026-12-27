# Ailes du TBM 960 : cahier de la famille `aile`

La demande, mot pour mot : « commence les ailes (détailler) avec les mécanisme et les train d'atterrissage cherche les ref sur internet avec les cote » ; « **pour les ailes fais aussi un focus sur le mécanisme de volet c'est super important !** ». L'avion sans ailes (nez, hélice, moteur, train avant, fuselage) est déjà livré : les ailes doivent être au même niveau, et s'y raccorder sans marche.
Dans le simulateur : volets 0 / 10 / 34° avec leurs rails, chariots, vérins à vis et bielles qui tournent ; ailerons, spoilers et compensateur ; train principal qui se replie avec ses portes ; amortisseurs ; roues ; feux de bout d'aile.

## Références
- `FAITS` = `H:/TBM 980/TBM 960/TBM projet tempo/ailes/faits/` : neuf fichiers `faits_*.txt`, une ligne par fait (`sed -n '10,30p' ... | cut -c1-1500`). Ta fiche donne les lignes à lire. En fin de fichier : images (`== visuals`, avec leur chemin local), mécanisme, ce qui n'a pas été trouvé.
- `REF` = `H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/` : photos et dessins rangés par sujet (`ailerons cotes equipements photos_videos train_jambe train_puits volets_documents volets_photos`). L'outil Read refuse les très grandes images : recadre ou réduis d'abord avec Pillow (`$PY`) dans ton dossier de travail.
- Quand une fiche de recherche et `cotes_aile.py` se contredisent, **`cotes_aile.py` gagne** : ses valeurs sont la synthèse, vérifiée sur une photo indépendante (volets à 34° : bord de fuite retrouvé à 1 pixel près, soit 3 mm). Attention à l'ordre des coordonnées des fiches de recherche (souvent a, x, y). Leurs hauteurs sont parfois 0,6 in trop basses : préfère toujours « tant sous la peau » avec `y_bas` / `y_haut`.
- Version : TBM 960. Les mêmes pièces existent sur 700C2, 850, 900, 910, 930, 940 (photos utilisables) ; propres au 960 : winglets, feux dans le bout, porte basse sur la fourche, jambe renforcée, un pitot par aile, sonde de température au bout.
- Modèle « TBM 930 » des captures d'écran : simple liste de contrôle, ne rien en copier.

## Repère et cotes
H = (x, y, a) en pouces, celui de tout l'avion : x > 0 = GAUCHE, y vers le haut, a vers le nez, 0 = axe d'hélice. **On ne décrit que l'aile GAUCHE** ; la droite est son miroir, avec les mêmes textures. Lis `$FD/cotes_aile.py` (= `G`) **en entier**, et l'en-tête de `$FD/surface_aile.py` (importé dedans).

- Peau : `G.peau(x, a, "h"|"b", d)` point de la peau d'extrados ou d'intrados, à la hauteur d dehors (d < 0 : dedans) ; `G.norm(x, a, face)` ; `G.y_haut(x, a)`, `G.y_bas(x, a)` ; carte à plat `G.PEAU` pour `tolerie.py`, points à plat `G.uv(x, a, face)`, `G.ligne([(x, a), ...], face)`, `G.bord_ligne(f, face, x0, x1)`, `G.bord_plan(nom, face, a0, a1)`. Winglet compris : même carte jusqu'au sommet.
- **Bouts du volet, de l'aileron et joint du winglet = plans perpendiculaires à l'axe du volet** (`G.PLANS`, `G.x_plan(nom, y, a)`, `G.x_bout(nom, a, face)`, `G.plan_bout(nom)`) : le volet y glisse sans rien toucher. Ne remplace jamais un de ces plans par un x constant.
- Rails : `G.RAIL_I/C/E.pt(s, h, t)` en MILLIMÈTRES depuis l'axe virtuel (s vers l'arrière, h vers le haut, t vers le bout d'aile) → H ; `.sht(P)` l'inverse ; `.mat()` pour poser une pièce dessinée à plat.
- Sections prêtes : `G.section_volet(x)`, `G.nez_volet(x)`, `G.logement_volet(x)`, `G.section_aileron(x)`, `G.ouverture_spoiler()`, `G.OUVERTURE_TRAIN`, `G.PORTE_JAMBE`, `G.PORTE_BASSE`.

Exemple de grande tôle percée sur la peau (essayé, conforme) :
```python
av = G.bord_ligne(lambda x: G.BOUDIN_B(x) + .25, "b", 29.62, 110.3); ar = G.bord_ligne(G.LEVRE_B, "b", 110.3, 29.62); C = np.concatenate([av, ar])
trous = [G.ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b")[:-1]] + [G.uv(np.full(40, x), np.full(40, a), "b") + d / 50.8 * cercle for x, a, d, n in G.TRAPPES_RONDES]
o = T.tole("AILE_INTRADOS", G.PEAU, C, trous, d0=-.05, maille=(6.0, 2.0), bord=(3.0, 1.0), dos=False)      # dos=False : dict(..., ouvert=1)
```

## État de repos, groupes et commandes
Repos : volets rentrés, gouvernes au neutre, **train SORTI, amortisseur DÉTENDU**, bouchon fermé. Les portes du train se dessinent FERMÉES sur la peau puis se ramènent au repos : `piece.T(G.de_ferme("porte_jambe"))` ou `"porte_basse"`.

Groupes communs (déjà animés par `cotes_aile.py`, n'y touche pas) : `AILE` (racine, fixe) ; `VOLET` ; `VERIN_VOLET_I`, `VIS_I`, `ECROU_I`, `VERIN_VOLET_E`, `VIS_E`, `ECROU_E` ; `AILERON`, `TAB`, `SPOILER` ; `JAMBE`, `COULISSE`, `ROUE`, `COMPAS_H`, `COMPAS_B`, `PORTE_JAMBE`, `BIELLE_PORTE`, `VERIN_CORPS`, `VERIN_TIGE`. Les petits groupes propres à un module (galets, bielles tournantes, tambours, renvois, biellettes, flexible) se déclarent dans `mouv_aile_<module>.py`.

| Commande | Sens |
|---|---|
| `volet` | 0 = rentré, 0,294 = décollage 10°, 1 = atterrissage 34° ; tours de l'arbre : `G.tours(34 * e["volet"])` |
| `aileron` | −20 à +15 degrés, + = bord de fuite vers le HAUT ; le spoiler suit par `G.loi_spoiler` |
| `tab` | −14 à +14 degrés, compensateur, aile GAUCHE seulement |
| `train` | 0 = sorti verrouillé (repos), 1 = rentré ; angle : `G.angle_jambe(e)` |
| `amorti` | 0 = détendu (repos), 0,8 = avion posé, 1 = fond de course ; enfoncement `G.COURSE_AMORTI * e["amorti"]` |
| `roue` | 0 à 1 = un tour |

**Pièces d'un seul côté** : `cote="g"` (gauche seulement) ou `cote="d"` (droite seulement, mais **décrite elle aussi à la place de l'aile gauche**). Gauche : radar, compensateur et sa commande, marche antidérapante, sonde de température, boudin coupé par le radar. Droite : palette de décrochage, bande pliée de l'aileron, boudin entaillé pour la palette. Tout le reste est commun. `voir.py ... cote=d` montre l'aile droite (à la place de la gauche) ; par défaut `cote=g`.

## Planches de texture et finitions
`W` AILE : peaux, boudins, winglet, cloison (≈ 25 pixels par pouce, donc aucun petit détail peint : modélise-le) · `Y` VOILURE : volets, ailerons, spoilers, carénages, faces extérieures des portes · `J` TRAIN_PRINCIPAL : jambe, roue, puits, faces intérieures des portes · `X` MECANISME_AILE : mécanisme des volets, timonerie, logements, longerons, petits équipements · `V` transparents, `L` lumineux.
Les pièces peintes à la couleur de l'avion portent la finition `fuselage_ext` (la livrée est peinte plus tard, à partir de la position : ne découpe pas tes pièces selon la livrée). Boudins `degivreur`, marche `antiderapant`, radôme `antenne_noire`, joints `joint_noir`, mastic `mastic_noir`.
Finitions propres à la famille (`$FD/famille.py`) : `nid_blanc aile_int_blanc primaire_jaune rail_creme rail_nu graisse verin_volet_noir vis_noire bielle_alu verin_gris verin_bronze frein_gris disque_acier garniture_frein pion_raye meche_noire pcb_noir led_jaune lentille_phare lumiere_phare lumiere_roulage lumiere_nav_rouge lumiere_nav_verte lumiere_eclat lumiere_reconnaissance` ; plus celles de `finitions.py` (`train_blanc`, `chrome`, `cadmium_jaune`, `or_verin`, `bronze`, `jante_argent`, `pneu`, `pneu_use`, `vis_peinte`, `visserie`, `inox`, `inox_poli`, `primaire_vert`, `composite_blanc`, `alu_brosse`, `plaque_alu`, `flexible_noir`, `silicone_bleu`, `nylon_bleu`, `verre_feu`…).
Genres de `FEUX` : `atterrissage`, `roulage`, `nav`, `eclat`, `reconnaissance`.
**Peau lisse** : sur aucune photo des 900 et 960 (jusqu'à 6 000 pixels) on ne voit de rivet ni de joint d'extrados, sauf le joint de tôle à x 110,3 : tout est mastiqué et peint. Pas de rangées de rivets, donc. Les vis visibles sont listées dans les fiches.

## Limites entre modules

| Zone | Qui fait quoi |
|---|---|
| Peaux | `peau` (`AILE_`) : extrados et intrados de l'emplanture (x 29,6) à `G.LIMITE_SAUMON`, trous compris (spoiler, bouchon, puits du train, découpes des rails, plaques rondes avec leurs plaques et leurs vis) ; boudins et leurs vis ; cloison de décrochage ; marche ; talon fixe d'emplanture ; **logements** : panneau blanc du volet, âmes des longerons, parois et nervures de bout, dos des peaux là où l'intérieur se voit |
| Bout d'aile | `saumon` (`SAUMON_`) : tout au-delà de `G.LIMITE_SAUMON` : pièce peinte du bord d'attaque, glace et cadre, compartiment et blocs de feux, winglet, ses mèches, sa nervure de fermeture (qui ferme aussi la baie de l'aileron), fond noir du joint |
| Volet | `volet` (`VOLET_`) : le corps du volet, son nez, ses bouts et échancrures, ses fixations de chariots (inserts), points de drainage, languettes, mèche |
| Mécanisme de volet | `mecavolet` (`MVOLET_`) : rails, chariots et galets, vérins, vis, écrous, supports, bielles, paliers et ferrures du logement, sortie du fuselage, moteur ; **les six demi-carénages** et leurs vis ; lanières et joints près des rails |
| Gauchissement | `gauchissement` (`AILERON_`, `TAB_`, `SPOILER_`, `COMMANDE_`) : aileron, compensateur, spoiler, charnières, commande complète (câbles, tambours, renvois, biellettes), garniture de la baie d'aileron (raidisseur, pattes, attaches), mèche |
| Jambe | `jambe` (`JAMBE_`) : fût forgé, tourillons, tube chromé, tête et demi-fourche, essieu, compas, vérin complet, flexibles, contacteur, plaques et valves |
| Roue | `roue_princ` (`ROUEP_`) : pneu, demi-jantes, roulements et bouchon, disque, étrier de frein et son coude bleu |
| Puits et portes | `puits` : `PUITS_` = poche ronde, tranchée, plafond, nervures, étoile de l'œil du vérin, paliers des rotules, tuyaux (restent dans le modèle de l'aile) ; `PORTE_` = porte de jambe, cols de cygne, bielle, porte basse et ses attaches (partent avec le modèle du train) |
| Équipements | `equipement` (`EQ_`) : radar, pitot, palette, sonde de température, bouchon et son embase, plaque de masse, mise à l'air libre, purges, amarrage et vérinage, tous les marquages de la peau |

Jeux et recouvrements : une peau a 1,3 mm visibles à la tranche (`d0=-.05`) et 3 mm aux lèvres (`G.EP_LEVRE`). Le puits passe derrière la peau : recouvrement ≥ .06 in sous le bord du trou, jamais de jour. `peau` et `saumon` s'arrêtent chacun à .03 in de `G.LIMITE_SAUMON`. Trou du bouchon : rayon `G.BOUCHON["trou"]`, l'embase de `equipement` déborde dessous. Rien ne doit laisser voir le vide à travers l'aile : là où l'intérieur se voit (logement du volet, du spoiler, de l'aileron, puits), il y a une paroi au fond.
Noms imposés (peinture, étiquettes et export s'en servent) : `AILE_EXTRADOS`, `AILE_INTRADOS`, `AILE_BOUDIN_1` à `_3` (suffixe `G` ou `D` si le côté compte), `SAUMON_WINGLET`, `SAUMON_GLACE`, `VOLET_CORPS`, `MVOLET_RAIL_I/C/E`, `MVOLET_CARENAGE_FIXE_I/C/E`, `MVOLET_CARENAGE_MOBILE_I/C/E`, `AILERON_CORPS_G/D`, `TAB_CORPS`, `SPOILER_PLAQUE`, `PORTE_JAMBE_PANNEAU`, `PORTE_BASSE_PANNEAU`, `PUITS_POCHE`, `PUITS_TRANCHEE`, `JAMBE_FUT`, `JAMBE_FOURCHE`, `ROUEP_PNEU`, `EQ_RADOME`, `EQ_RADAR_CORPS`.
Budget (triangles d'UN côté, maximum) : peau 34 000, saumon 17 000, volet 14 000, mecavolet 60 000, gauchissement 34 000, jambe 38 000, roue_princ 26 000, puits 27 000, equipement 14 000.

## Vues utiles
Vues types de `famille.py` : DESSUS DESSOUS AV AR COTE PHOTO PHOTO_AR PHOTO_BAS PHOTO_AVB BOUT FEUX VOLET VOLET_HAUT RAIL_I RAIL_C RAIL_E AILERON AILERON_BAS TRAIN TRAIN_INT TRAIN_AR TRAIN_AV PUITS PUITS_AR. Contexte du fuselage (karman compris) : `avec="$FD/references/avion.blend"`. États : `etat=volet:1` ; `etat=volet:.294,aileron:-20` ; `etat=train:.5` ; `etat=amorti:.8`.
Tant qu'un voisin n'a pas encore écrit son module, construis seul ou avec un fond simple à toi (dans ton dossier d'essais) ; refais les passages avec lui dès que son fichier existe (`modules=volet,mecavolet`).
