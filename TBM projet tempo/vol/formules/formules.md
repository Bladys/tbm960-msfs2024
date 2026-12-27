# Comment MSFS 2024 calcule le vol et le roulage

Notes de réglage du TBM 960, écrites le 24/12/2026. Jeu installé : 1.9.37.0, SDK 1.8.1.
À lire avec `perf.py` (le calculateur), `comparaison.md` (deux PC-12) et `critique.md` (ce qu'il faut corriger chez nous).

**Marques**

| Marque | Sens |
|---|---|
| [D] | documentation de MSFS 2024 |
| [O] | officiel : réponse d'un employé d'Asobo sur le forum des développeurs, ou manuel de Daher |
| [F] | autre développeur sur ce forum : avis utile, non confirmé |
| [M] | mesuré (dans le jeu, sur un fichier, sur un plan) |
| [P] | presse et instructeurs |
| [E] | estimé ou calculé par moi |

Le code qui suit la marque renvoie au chapitre 18 : `[D FM]` = page flight_model.cfg, `[O 3881]` = fil 3881 du forum.
« Nous » = valeur actuelle de nos fichiers. Unités du simulateur : pied, livre, slug·pi², seconde.

**Les dix choses à retenir**

1. Les courbes du cfg fixent la portance et la traînée **totales**. La géométrie fixe les **moments**, les amortissements et le décrochage par tranche.
2. Les vieilles clés FSX (`pitch_moment_*`, `roll_moment_*`, `yaw_moment_*`, `side_force_*`) ne pilotent plus rien dans le modèle moderne, sauf le signe de `pitch_moment_delta_elevator`.
3. La profondeur et la direction font pivoter **tout** l'empennage. D'où `elevator_maxangle_scalar` et `rudder_maxangle_scalar` entre 0,5 et 0,75.
4. Rien ne dit que l'empennage voit le souffle descendant de l'aile. S'il ne le voit pas, l'avion est bien plus stable en tangage que le vrai.
5. La surface de dérive est comptée deux fois dans le simulateur. Il faut diviser par deux environ la pente de direction.
6. Les stabilités (`pitch_stability`, etc.) ne peuvent qu'**ajouter** de l'amortissement.
7. Le ressort du train est réglé tout seul à la masse maximale. Nous ne choisissons que l'écrasement, la course, l'exposant et l'amortissement.
8. `toe_brakes_scale` vaut presque le coefficient de frottement au freinage : 1,0 donne un freinage impossible.
9. L'origine du modèle doit être près du centre de gravité, sinon le virage au sol se dérègle.
10. Une hélice moderne ne rend pas son couple à la turbine tant que `prop_mod_use_absorbed_torque` vaut 0.

---

## 1. La chaîne de calcul

**Au chargement** [D PR]
- Le simulateur construit des surfaces simples à partir de `[AIRPLANE_GEOMETRY]`. Découpage : fuselage 40 × 3, chaque jambe de train 1 × 3, dérive et direction ensemble 20 × 3, plan fixe et profondeur ensemble 20 × 3, aile 80 × 5. La page annonce 640 éléments au total.
- Il calcule l'avion dans 20 configurations de volets et d'aérofreins et six états d'essai (incidence 0°, incidence 10°, vent de côté pur, rotations en tangage, roulis et lacet).
- Il corrige les surfaces jusqu'à retrouver les courbes du cfg : portance à incidence nulle, pente jusqu'à 80 % du décrochage, traînée à portance nulle. C'est la **normalisation**. Elle n'a lieu qu'une fois.

**En vol**, à chaque pas [D PR]
- Chaque élément reçoit sa propre vitesse d'air : vitesse de l'avion + rotation × bras de levier + vent + souffle.
- Il en tire son incidence, sa portance, sa traînée et son propre décrochage.
- Les forces et les moments s'ajoutent, puis l'avion avance : `u(n+1) = u(n) + ½ Δt [F(n) + F(n−1)]`. Six degrés de liberté, corps rigide.

**Conséquence pratique** : l'amortissement en roulis vient de l'aile, l'amortissement en tangage de l'empennage et de son bras, l'amortissement en lacet de la dérive et du fuselage. Pour les changer, il faut changer une surface, une pente ou une stabilité, pas un coefficient FSX.

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `modern_fm_only` | 1 : le modèle moderne est toujours utilisé, même si le joueur a choisi l'ancien | 1 | 1 | [D FM] |
| `normalizationmethod` | 0 : normalisation avec l'orientation des surfaces de MSFS 2020 ; −1 : aucune ; 1 : tient compte des objets physiques de MSFS 2024 | 0 | absent (0) | [D FM], [O 18633] |
| `clcd_normalization_aoa_deg_low`, `_high` | incidences entre lesquelles les courbes sont calées | 0 et 12,4° | absents | [D FM] |

---

## 2. Repères, masses et inerties

- Positions : longitudinal (vers l'avant), latéral (vers la droite), vertical (vers le haut), en pieds, depuis `reference_datum_position` [D FM].
- **Deux exceptions** : `aero_center_lift` et `compute_aero_center` se comptent depuis l'**origine du modèle** (0, 0, 0) [D FM]. `eyepoint` se compte depuis le centre du modèle [D CAM].
- `reference_datum_position` est la place du repère par rapport à l'origine du modèle.
- Le guide de physique place l'origine du modèle au quart avant de la corde d'emplanture. Il prévient qu'un modèle dont l'origine est au bout du nez risque de ne jamais pouvoir être réglé correctement [D PR].
- Le modèle ne garde que le couplage d'inertie roulis-lacet. Un chargement dissymétrique n'est pas entièrement pris en compte [D PR].

**Rayon de giration**, pour comparer deux avions : `k = √(I / m)`, puis `2k/L` en tangage (L = longueur), `2k/b` en roulis et en lacet (b = envergure). m = masse à vide en slugs (lb / 32,174).

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `reference_datum_position` | déplace tout le repère par rapport au modèle 3D | centre de gravité près de l'origine | 0, 0, 0 : 1,1 m devant l'hélice | [D FM], [O 6672] |
| `empty_weight_CG_position` | centrage à vide. Hors de 10 à 35 % de la corde, risqué | vers 20 % | −15,509 pi (≈ 22 %) | [D WB] |
| `max_gross_weight` | sert aussi de charge de référence aux ressorts du train | masse au parking | 7650 lb | [D FM+] |
| `empty_weight_pitch_MOI` | tangage. Trop faible : le nez réagit trop vite à la manette | 2k/L 0,38 à 0,58 sur trois monoturbines | 6700 (0,381) | [D FM], [O 17127] |
| `empty_weight_roll_MOI` | roulis | 2k/b 0,25 à 0,41 | 4100 (0,249) | [D FM] |
| `empty_weight_yaw_MOI` | lacet | 2k/b 0,36 à 0,53 | 8500 (0,359) | [D FM] |
| `empty_inertia_tensor` | six termes, prioritaires sur les trois lignes ci-dessus | absent | absent | [D FM] |
| `static_pitch`, `static_cg_height` | pose de l'avion quand la physique ne tourne pas, et contrôle « au sol » | valeurs mesurées en jeu | 0,31° et 4,457 pi | [D FM] |
| `wing_cg_refchord` | seulement l'affichage du centrage en % | corde moyenne officielle | 4,954 pi | [D FM] |

Le menu **Debug > Weight** affiche une inertie estimée par le simulateur : c'est le contrôle à faire [D TU-MB].

---

## 3. Portance

`L = ½ ρ V² S · CL` [D PR]

`CL(α) = table(α) × cruise_lift_scalar + CL des volets`, puis × effet de sol, × effet de Mach.

- La table `lift_coef_aoa_table` accepte 47 points. Elle n'est respectée qu'entre 0 et le décrochage [D FM].
- Vitesse de décrochage : `Vs (kt) = √(295,37 · W / (S · CLmax))`, avec W en livres et S en pieds carrés. Contrôle : 7394 lb, 193,7 pi², CLmax 1,70 donnent 81,4 kt. Le manuel dit 81 [O PIM].
- Les vitesses `flaps_up_stall_speed` et voisines ne servent **pas** au calcul du décrochage [O 3951]. Elles guident le pilote automatique [D FM].
- CLmax se trouve d'habitude entre 16 et 20° d'incidence [D TU-AE].

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `lift_coef_aoa_table` | incidence en radians : CL de l'avion lisse | pente 4,5 à 5,5 par radian, maxi 1,4 à 1,7 | pente 5, maxi 1,70 à 17,2° | [D FM] |
| `cruise_lift_scalar` | multiplie la table | 1 | absent (1) | [D FM] |
| `wing_area`, `wing_span`, `wing_root_chord` | S, b et la corde ; les seules dimensions qui changent la dynamique | mesures réelles | 193,7 ; 42,1 ; 5,60 | [D PR] |
| `wing_incidence` | simple point de départ avant normalisation | calage réel | 1,5° (officiel 2°) | [D FM] |
| `wing_camber` | change surtout le moment de tangage et le centre aérodynamique. 0 est remplacé par 1 | 1 à 2,5° | 1 | [D FM] |
| `wing_thickness_ratio` | épaisseur = corde × cette valeur | 0,02 à 0,05 selon le tutoriel ; 0,07 à 0,10 sur les deux PC-12 | 0,05 | [D TU-GE], [M] |
| `wing_twist` | écart d'incidence emplanture-saumon : retarde le décrochage des ailerons | 2 à 3° en valeur absolue | −3 | [D FM] |
| `wing_dihedral` | effet dièdre : le vent de côté fait pencher | angle réel | 6,2° (officiel 6,5°) | [D FM] |
| `wing_virtualdihedral` | s'ajoute au dièdre selon la hauteur de l'aile. **Aile basse : retire du dièdre** | 5 | absent (5) | [D FM] |
| `aero_center_lift` | place l'aile dans le sens longitudinal au chargement. Ensuite le centre bouge entre 20 et 30 % | 25 % de la corde | −15,648 pi | [D FM] |
| `compute_aero_center` | 1 : calcul automatique | 0 conseillé | 0 | [D FM] |

Le sens de `wing_twist` n'est pas clair : le texte parle d'écart emplanture-saumon, les exemples ont −3, un PC-12 a +2. À vérifier avec **Debug > Sim Forces** : le bout de l'aile doit avoir moins d'incidence que l'emplanture [E].

---

## 4. Volets

`ΔCL = lift_coef_flaps × lift_scalar × δ × coefficient du cran`, δ en radians. Pour que `lift_coef_flaps` soit le gain à pleins volets : `lift_scalar = 1 / δmax`. Même règle pour la traînée [D FM].

Une ligne `flaps-position.i` compte huit valeurs [D FM] :

| Rang | Rôle | Valeur usuelle | Nous (cran 1 / cran 2) |
|---|---|---|---|
| 0 | angle, en degrés | angle réel | 10 / 34 |
| 1 | vitesse limite, en nœuds | manuel | 178 / 122 |
| 2 | coefficient de traînée du cran | 0,5 à 1 | 1 / 1 |
| 3 | coefficient de portance du cran | 0,5 à 1 | 0,74 / 1 |
| 4 | surface ajoutée (1 = aucune) | 1 | 1 / 1 |
| 5 | cambrure ajoutée, en radians : moment à piquer | 0 à 0,1 | 0 / 0 |
| 6 | déplacement du centre de portance, en pieds : positif cabre, **négatif pique** | 0 à −3 | 0 / 0 |
| 7 | part de la portance ajoutée dès l'incidence nulle. 0,5 = moitié ; 1 = gain constant à toute incidence. Peut dépasser 1. Le gain est complet au décrochage dans tous les cas | 0,5 (par défaut) à 1 | 0,5 / 0,5 |

- Le rang 7 règle l'**assiette en finale**. Un volet à fente ajoute une portance presque constante, donc une part proche de 1 [E].
- `pitch_scalar` ne sert qu'à l'ancien modèle [D FM]. Le nez qui pique avec les volets se règle par les rangs 5 et 6 [F 5622].
- `span-outboard` est commun à toutes les sections et ramené entre 0,4 et 1 [D FM].
- `blowout-speed` : les volets cassent quand la pression dynamique double [D TU-TE].

---

## 5. Traînée

`CD = CD0 · parasite_drag_scalar + K (CL − CL0)² + CD volets + CD train + CD divers` [D FM]

`K = induced_drag_scalar / (π · A · e)`, avec `A = b² / S` l'allongement et `e` le coefficient d'Oswald.

- Volets rentrés : `induced_drag_scalar` et `CL0 = lift_coef_at_drag_zero`.
- Pleins volets : `flap_induced_drag_scalar` et `CL0 = lift_coef_at_drag_zero_flaps`.
- Entre les deux, le simulateur interpole.

**Contrôles à la main**
- Finesse maximale sans décalage (CL0 = 0) : `1 / (2 √(CD0 · K))`, au `CL = √(CD0 / K)`.
- Oswald effectif : `e / induced_drag_scalar`. Nous : 0,80 / 1,24 = 0,645.

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `drag_coef_zero_lift` | traînée parasite de l'avion lisse | 0,020 à 0,025 si la finesse dépasse 15 ; 0,03 à 0,04 vers 10 | 0,025 | [D TU-AE] |
| `parasite_drag_scalar` | multiplie la ligne ci-dessus | 1 | absent (1) | [D FM] |
| `oswald_efficiency_factor` | rendement de la portance | 0,7 à 0,8 | 0,80 | [D FM], [D TU-AE] |
| `induced_drag_scalar` | multiplie la traînée induite, **volets rentrés seulement** | 1 à 1,5 | 1,24 | [D FM], [D TU-AE] |
| `flap_induced_drag_scalar` | même rôle, pleins volets | 1 à 1,5 | absent (1) | [D FM] |
| `lift_coef_at_drag_zero`, `_flaps` | portance où la traînée induite est nulle | 0,1 et 0,4 | 0,1 et 0,4 | [D TU-AE] |
| `drag_coef_flaps` | traînée ajoutée à pleins volets | 0,05 à 0,10 | 0,06 | [M] deux PC-12 |
| `drag_coef_gear` | traînée du train, posée aux points de contact : elle crée aussi un moment à piquer. Nulle train rentré, à ne pas compter dans CD0 | 0,005 à 0,01 selon le tutoriel ; 0,02 à 0,045 sur les deux PC-12 | 0,01 | [D FM], [D TU-AE] |
| `drag_coef_zero_lift_mach_tab` | traînée de compressibilité, Mach : CD ajouté, 17 points. Le simulateur ne crée pas de mur de traînée tout seul | nulle aux Mach de croisière lente | présente | [D FM] |
| `wing_winglets_flag` | ajoute la traînée des winglets à la traînée visée | 0 ou 1 | 1 | [D FM] |
| `wing_mindragincidence`, `fuselage_mindragincidence` | incidence où la surface traîne le moins | 0, ou l'incidence de croisière | absents (0) | [D FM], [F 17325] |

**Traînée cachée** (`other_drag` dans Debug > Drag) : toute gouverne braquée ajoute une traînée que la polaire du cfg ne contient pas. La normalisation est faite avec la profondeur et le compensateur à zéro, au calage `htail_incidence`. L'avion doit donc voler en croisière profondeur et compensateur presque à zéro [D FM], [F 4402].

Une mise à jour (1.9.16) avait changé la traînée ; elle est corrigée depuis la 1.9.23. Une nouvelle normalisation, au choix du développeur, est annoncée pour la suivante [O 18609].

---

## 6. Effet de sol

`lift_coef_ground_effect_mach_table` donne l'effet **maximal** sur la portance, par nombre de Mach, sur 11 points. L'effet sur la traînée induite suit en proportion [D FM].

La loi selon la hauteur n'est pas publiée. Théorie à une hauteur d'aile de 12 % de l'envergure : 5 à 10 % de portance en plus [E].

| | Mach 0,05 | Mach 0,1 | Mach 0,2 |
|---|---|---|---|
| Nous | 1,25 | 1,16 | 1,10 |
| Deux PC-12 (arrondi) | 1,10 | 1,06 à 1,08 | 1,03 à 1,06 |

Trop fort : l'avion flotte au-dessus de la piste à l'arrondi et quitte le sol trop tôt.
L'écran **Debug > Ground Effect** le montre [D TU-TE].

---

## 7. Décrochage et avertisseur

Chaque tranche d'aile décroche à sa propre incidence, puis se comporte comme une plaque qui tombe. Un décrochage symétrique demande que l'emplanture décroche avant le bout [D PR], [O 3952].

| Clé | Effet réel | Par défaut | Nous | Source |
|---|---|---|---|---|
| `stallalpha`, `stallalpha_ff` | incidence de décrochage, lisse et pleins volets | mesurées par le simulateur au chargement | absents | [D FM] |
| `StallDef_StartRatio`, `StallDef_EndRatio` | début et fin de la perte de portance, en part de l'incidence de décrochage | 0,9 et 1,1 | absents | [D FM] |
| `StallDef_CurvePower` | exposant de la courbe de décollement entre début et fin ; au-dessus de 1, la perte vient plus tard [E] | 0,8 | absent | [D FM] |
| `StallDef_minTransition` | écart minimal entre début et fin, en radians | 0,025 | absent | [D FM] |
| `StallDef_airflowdetachspeed`, `StallDef_airflowattachspeed` | vitesse de décollement et de recollement de l'air | 1 par seconde | absents | [D FM] |
| `Stall_AileronAddIncidence` | degrés ajoutés à l'incidence de décrochage au droit des ailerons | 0° | absent | [D FM] |
| `Stall_TipAddIncidence`, `Stall_TipAddTwist`, `Stall_TipTwistScaleRatio` | retardent le décrochage en bout d'aile : degrés ajoutés, vrillage fictif et son échelle | 2° ; 2,5 ; 0,9 | absents | [D FM] |
| `presspt_fwd_Alpha0_pMAC`, `presspt_fwd_AlphaStall_pMAC`, `presspt_fwd_AlphaHiStall_pMAC` | décalage du centre de poussée de l'aile, en part de la corde, à incidence nulle, au décrochage et bien au-delà. Négatif = vers l'arrière, le nez tombe | 0 ; 0 ; −0,25 | absents | [D FM] |
| `stallpitchscalar` | réduit la capacité à décrocher ; à laisser à 1, sauf aile delta | 1 | absent | [D FM] |
| `buffetingscalar` | tremblement au décrochage ; 0 au minimum | 0,25 | absent | [D FM] |
| `stall_coef_at_min_weight` | sert seulement à prédire la vitesse de décrochage pour le pilote automatique, d'après `flaps_up_stall_speed` et la masse | 0,5 | absent | [D FM] |

`stallliftscalar` n'est pas utilisé [O 4430].

**Avertisseur** [O 3881]
- Par défaut, il sonne à **70 % de l'incidence de décrochage**. L'incidence de décrochage est celle de la plus grande portance entre 10 et 20,5° dans la table.
- Nous : 17,2° × 0,70 = 12,0°. Marge calculée au-dessus du décrochage : 11 à 12 kt lisse, 10 kt volets TO, 8 kt volets LDG [E].
- Le manuel exige **au moins 5 kt** d'avance dans toutes les configurations [O PIM 7.15.1]. La valeur par défaut convient.
- Section `[STALL PROTECTION]` : `stall_protection`, `on_limit` (degrés), `off_limit`, `off_yoke_limit`, `on_goal`, `timer_trigger`. Sans commandes électriques, ces valeurs ne changent que l'alarme. Le pousseur de manche demande une section `[CONTROL_SYSTEM]` avec les clés `SPS_*` [D FM].

---

## 8. Tangage : équilibre, profondeur, compensateur

**Équilibre** autour du centre de gravité (nez en haut positif) :

`0 = L_aile · (x_ca − x_cg) + M_profil + M_fuselage − L_empennage · l_h + T · z_T − M_train`

`L_empennage = q · S_h · a_h · (α + i_h + τ_e − ε)`

- `S_h = htail_area + elevator_area` ; `a_h = elevator_lift_coef × elevator_effectiveness` ; `i_h = htail_incidence`.
- `τ_e = δ_e × elevator_maxangle_scalar × élasticité(q)` : toute la surface pivote de cet angle.
- `ε` est la déflexion de l'air derrière l'aile, environ `2 CL / (π A)`, soit 40 à 50 % de l'incidence sur un vrai avion [E]. **La documentation n'en parle nulle part.** Je suppose que le simulateur l'ignore quand le calcul de fluide n'agit pas sur l'empennage [E].

**Marge statique** : `(x_np − x_cg) / c`. Sans déflexion, notre empennage repousse le point neutre très loin : 78 % de marge calculée, contre environ 22 % pour le vrai [E].

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `elevator_lift_coef` | pente de tout l'empennage : autorité **et** stabilité à la fois | 2 à 5 ; 3,3 à 4,25 pour un allongement de 3 à 5 | 4,2 | [D FM], [D TU-GE] |
| `elevator_effectiveness` | multiplie la ligne ci-dessus. Asobo conseille de le laisser à 1 et de régler la pente | 1 | absent (1) | [O 4389] |
| `elevator_maxangle_scalar` | réduit l'angle, parce que toute la surface pivote | 0,5 à 0,75 avec les vrais angles | 0,6 | [D FM] |
| `elevator_up_limit`, `elevator_down_limit` | butées. Le pourcentage affiché se rapporte à la plus grande | réelles | 30 et 10° | [O 3845] |
| `elevator_elasticity_table` | part de l'angle disponible selon la pression dynamique, 5 points au plus | 1 au décrochage, puis réglée sur le facteur de charge à VA et VNE | 1 → 0,35 à 240 lb/pi² | [D TU-AE] |
| `elevator_scaling_table` | courbe du manche : angle demandé (radians) : coefficient, 17 points | adoucie autour du neutre | linéaire | [D FM] |
| `htail_incidence` | calage de l'empennage à la normalisation : celui de la croisière sans compensateur | −2 à +1° | 0 (vrai : 0,5°) | [D FM] |
| `elevator_trim_limit` | butée du compensateur ; la butée à piquer ne peut pas dépasser celle à cabrer | 10 à 20° | 15° | [D FM] |
| `elevator_trim_neutral` | compensateur au départ et repère vert ; positif = nez en haut [E, d'après un PC-12] | valeur de décollage | 0 | [D FM] |
| `elevator_trim_effectiveness` | multiplie l'angle **et** la butée du compensateur | 0,5 à 1,4 | absent (1) | [D FM] |
| `elevator_trim_elasticity_table` | même rôle que l'élasticité, pour le compensateur seul | absente | absente | [D FM] |
| `pitch_moment_delta_elevator` | ancienne clé, mais son **signe** commande le sens de la profondeur. À garder entre −1 et −5 | −1 à −3 | −1,6 | [O 3566], [O 18329] |

- Changer `elevator_lift_coef` change aussi l'assiette en vol stabilisé : corriger ensuite `htail_incidence` [O 4447].
- Règle de compensateur au décollage : l'avion ne doit pas quitter le sol tout seul avant VR ; viser environ 1,3 VR [D TU-TE].
- La vitesse du compensateur électrique ne se règle pas dans le cfg, seulement dans le comportement XML [F 5624].
- Changement d'assiette avec la manette : il dépend de la hauteur de la ligne de poussée et de l'inertie en tangage [O 17127].

---

## 9. Lacet et roulis

**Dérive** : `L_dérive = q · S_v · a_v · (−β + τ_r)`, avec `S_v = vtail_area + rudder_area`, `a_v = rudder_lift_coef × rudder_effectiveness`.

**Défaut reconnu du simulateur** : cette surface est **comptée deux fois** en interne [F 18692, mesuré par un développeur], [O 18368 : connu, pas de correction prochaine]. L'effet de girouette et l'autorité doublent. Compensation : diviser par deux environ `rudder_lift_coef × rudder_effectiveness`.

**Ailerons** : l'autorité vient de `aileron_area`, de `aileron_span_outboard`, des butées, de `aileron_effectiveness` et de l'élasticité. Taux de roulis établi : moment des ailerons = amortissement de l'aile, donc `p ≈ 2V/b · Cl_δ δ / (−Cl_p)`.

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `rudder_lift_coef` | pente dérive + direction : autorité, girouette, lacet inverse, roulis induit | 1,5 à 3 pour un allongement de 1 à 2, **avant** correction du doublement | 2,2 | [D TU-GE] |
| `rudder_maxangle_scalar` | réduit l'angle, toute la dérive pivote | 0,5 à 0,75 | 0,6 | [D FM] |
| `rudder_limit` | une seule valeur pour les deux sens : la plus grande | 20 à 35° | 35 (vrai 26 / 35) | [D FM] |
| `aileron_effectiveness` | autorité en roulis. La page porte par erreur le texte de la profondeur | 0,7 à 1,3 [E] | absent (1) | [D FM] |
| `aileron_up_drag_coef`, `aileron_down_drag_coef` | traînée des ailerons, d'où le lacet inverse | 0,5 et 1 | absents | [D FM] |
| `aileron_to_rudder_scale` | si différent de 0, la direction suit l'axe des ailerons **à la place** du palonnier | 0 | 0 | [O 5401] |
| `fuselage_lateral_cx` | traînée du fuselage pris de côté : dérapage, stabilité en lacet et en tangage | 0,4 ; 0,2 à 0,8 | absent | [D FM], [D TU-GE] |
| `aileron_elasticity_table`, `rudder_elasticity_table` | comme en tangage | 1 au décrochage | 1 → 0,35 | [D FM] |

- Un développeur a dû diviser le dièdre par plus de deux : le roulis dû au dérapage serait exagéré [F 4529]. À essayer chez nous.
- À pleine direction et basse vitesse, un avion léger prend 10 à 20° de dérapage [D TU-TE] ; le vrai TBM, 10° environ [P Collins 2006].

---

## 10. Stabilités et amortissements

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `pitch_stability`, `roll_stability`, `yaw_stability` | amortissement aérodynamique **visé**. Le simulateur en ajoute s'il en manque, n'en retire jamais. Augmente la sensibilité aux turbulences. 0,01 = minimum, 0 interdit | 1 ; 0,9 à 2 sur les PC-12 ; jusqu'à 3 [E] | absents (1) | [D FM] |
| `pitch_gyro_stability`, `roll_gyro_stability`, `yaw_gyro_stability` | amortissement par rapport au monde, pas à l'air : calme les turbulences | 0 à 2 | absents (0) | [D FM], [O 3854] |

**Mouvements propres** (formules classiques, dans `perf.py`)
- Oscillation courte en tangage : `ω² = −(M_α + Z_α M_q)` ; `2ζω = −(M_q + Z_α)`. À viser : amortie en 1 s environ [D TU-TE].
- Lacet-roulis couplé (roulis hollandais) : `ω² ≈ N_β`. À viser : période de 3 à 15 s [D TU-TE] ; 2 à 5 s pour un biturbine léger [O CFR60].
- Longue oscillation de vitesse (phugoïde) : `T ≈ √2 π V / g`. À viser : 20 à 60 s [D TU-TE].
- Spirale : depuis 30° d'inclinaison, elle ne doit pas doubler en moins de 20 s [D TU-TE].

---

## 11. Souffle, couple, lacet de l'hélice, précession

**Ordres de grandeur, plein couple** : couple d'hélice = 2438 lb·pi. Il incline à gauche (hélice tournant à droite vue du poste).
Coefficient de roulis à contrer : 0,011 à 90 kt, 0,006 à 124 kt, 0,002 en croisière haute [E].

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `torque_on_roll` | part du couple moteur rendue à la cellule | 1, puis réglée pour ne pas pencher en croisière | absent (1) | [D FM], [D TU-EN] |
| `p_factor_on_yaw` | lacet dû à la pale descendante, sensible au cabrage | 0,25 à 1 | absent (1) | [D FM] |
| `engine_wash_on_roll` | souffle tournant sur les gouvernes, simplifié. Actif seulement si le calcul de fluide n'est pas réinjecté. Grand effet en lacet au sol. Le signe peut être inversé | 1 conseillé ; **0 par défaut** | absent (0) | [D FM], [D TU-EN], [O 4334] |
| `rudder_engine_wash_on_roll` | direction calée d'office, environ **0,45°**, pour compenser le souffle ; présente même moteur coupé | 1 | absent (1) | [D FM], [D TU-EN], [O 14997] |
| `wing_engine_wash` | souffle sur la portance de l'aile derrière l'hélice | 1 | absent (1) | [D FM] |
| `gyro_precession_on_pitch`, `gyro_precession_on_yaw` | précession, proportionnelle à `propeller_moi` et au régime | 0,2 à 1 | absents (1) | [D FM], [O 3854] |
| `prop_moment_transfer_on_roll` | réaction aux **changements** de régime seulement | 0 | absent (0) | [D FM] |
| `ThrustAnglesPitchHeading.0` (engines.cfg) | axe de poussée : premier angle négatif = vers le bas ; second positif = vers la droite | −2 à 0 et −1,5 à +3 | −1,0 et 3,0 | [D EN] |

- L'axe moteur dévié à droite sert, sur le vrai avion, à compenser le souffle et le couple. Dans le jeu, sans souffle simulé, il ne reste que la déviation : l'avion tire du **mauvais côté** [E].
- Un développeur constate que MSFS 2024 manque de lacet d'hélice en général [F 5385].

---

## 12. Turbopropulseur

**Chaîne** [D EN+]
1. La manette donne un régime demandé, `corrected_commanded_Ne_table` (altitude, Mach, manette). Hors des bornes de la table : ralenti.
2. Un régulateur PID ajuste le carburant pour amener N1 corrigé à cette valeur.
3. `N1 = N1 corrigé × √θ`, `θ = T/288,15 · (1 + 0,2 M²)`. Le Ng affiché varie donc avec l'altitude [O 18165].
4. `Couple = min(torque_automatic_limit, maximum_torque × n1_to_shaft_torque(N1 corrigé) × density_on_torque(σ) × RPM_on_TP_torque(régime))`.
5. Le couple fait tourner l'ensemble hélice : `I · dω/dt = Couple turbine − Couple absorbé`.
6. Lissage de chaque grandeur : `valeur += (cible × réglage − valeur) × dt × tc`.

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `maximum_torque`, `torque_automatic_limit` | couple maximal, puis plafond | couple certifié | 2442 lb·pi, les deux | [D EN] |
| `n1_to_shaft_torque_table` | couple selon le N1 corrigé, 10 points | croissante | 10 points | [D EN] |
| `density_on_torque_table` | baisse avec l'altitude ; fixe l'altitude où le plein couple cesse | 1 jusqu'à cette altitude | présente | [D EN] |
| `RPM_on_TP_torque_table` | couple selon le régime d'hélice | douce, 1 au régime nominal | très forte à bas régime, calée sur des films | [D EN] |
| `corrected_commanded_Ne_table` | régime demandé | bornes larges | 58,6 → 96,9, inversion 87 | [O 18165] |
| `uncorrected_commanded_Ne_table` | manette seule ; prioritaire ; garde un Ng affiché constant | au choix | absente | [O 18165] |
| `idle_fuel_flow`, `low_idle_n1`, `high_idle_n1` | ralentis | 60 à 78 % sur les PC-12 | 57 et 58,5 % | [M] manuel et films |
| `fuel_flow_controller_p`, `_i`, `_d` | vivacité du régulateur | 0,05 à 0,15 ; 0,01 à 0,05 ; 0,01 à 0,1 | 0,05 ; 0 ; 0 | [M] deux PC-12 |
| `min_throttle_limit` | butée d'inversion de la manette | −0,15 à −0,66 | −0,25 | [D EN], [M] |

Réponse réelle de 0 à 100 % : 3,0 à 3,9 s sur le PT6A-64 [O AAIB]. Le règlement demande 5 s au plus.
Température : `ITT = ITT corrigée × θ`, avec un terme de débit et un terme de refroidissement [D EN+].

---

## 13. Hélice

### Hélice moderne (`prop_mod_use_modern = 1`)

Le simulateur calcule une pale représentative : portance et traînée selon son incidence, avec un décrochage de pale. La formule exacte n'est pas publiée [D EN+].

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `prop_mod_version` | 2 corrige la variable de poussée | 2 | 2 | [D EN] |
| `prop_mod_use_absorbed_torque` | 0 : la turbine ne sent pas le couple de cette hélice. 1 : elle le sent | 0 par défaut, 1 pour un bon ralenti | 0 | [D EN], [F 4476] |
| `prop_mod_aspect_ratio` | allongement de pale : plus petit = plus de surface, de poussée et de couple | 4 à 6 | 3,6 | [D EN] |
| `prop_mod_lift_slope_cf` | pente de portance | 3 à 6 | 3,1 | [D EN] |
| `prop_mod_aoa_lift_delta_deg` | incidence de portance nulle de la pale : la poussée statique s'annule quand le calage vaut moins cette valeur | 6 | absent (6) | [D EN] |
| `prop_mod_aoa_twist_delta_deg` | vrillage | 6 | absent | [D EN] |
| `prop_mod_stall_aoa_scaler`, `_power` | décrochage de pale vers 15 à 25° | 1,69 et 2 | absents | [D EN] |
| `prop_mod_beta_def_at_ratio` | rayon où l'on mesure le calage | 0,75 | 0,659 | [D EN] |
| `propeller_blades` | 2, 3 ou 4 ; pas 5 | 4 | 4 (vrai 5) | [D EN] |
| `thrust_scalar` | multiplie la poussée tout à la fin | 1 | 1 | [D EN] |

### Calage, ralenti, inversion

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `beta_min`, `beta_max`, `beta_feather` | butées en vol et drapeau | mécanique réelle | 19,5 ; 65 ; 86,1 | [D EN] |
| `minimum_on_ground_beta` | calage au ralenti sol : règle la poussée de roulage | 3 à 15° | 8° | [D EN] |
| `minimum_reverse_beta` | calage en pleine inversion | −9 à −18° | −9,3° | [D EN] |
| `min_flight_beta_throttle_pos` | > 0 : la manette commande le calage entre cette position et 0 | 0 = sans | 0 | [D EN] |
| `prop_betathreshold` | sous cet angle (radians), puissance et poussée deviennent des constantes. 0,1 rad = 5,7° par défaut | très petit (1e-8) | absent (0,1) | [O 16799] |
| `prop_governor_p`, `_i`, `_d` | régulateur de régime | très variable | 10 ; 1 ; 10 | [D EN] |
| `prop_rpm_limiter_ff_governor_max_rpm`, `_pid`, `_active_below_throttle_pos` | coupe le carburant quand le régime dépasse la limite, utile en inversion | un peu sous le régime nominal | en commentaire | [D EN] |
| `propeller_moi` | inertie de tout ce qui tourne avec l'hélice : réponse du régime et précession | 13 à 35 ; un PC-12 a 76 | 13 | [D EN+], [M] |
| `prop_reverse_max_vel` | vitesse **vers l'arrière** (pi/s) où l'inversion tombe à zéro | 2 à 30 | 30 | [D EN] |

- Limiteur : `sortie = P × (régime prévu − limite)/100 + intégrale`, `régime prévu = régime + D · d(régime)/dt` ; sortie en lb/h de carburant [D EN], [D EN+].
- Le seuil de 5,7° a été signalé et corrigé pour les **tables classiques**. Je n'ai rien trouvé qui dise s'il agit aussi avec l'hélice moderne.
- L'emballement en inversion avec l'hélice moderne est signalé par plusieurs développeurs, autour de 6° et de −1° [F 4732].
- Avec l'hélice moderne, `prop_mod_use_absorbed_torque = 1` donne le bon régime de ralenti mais souvent trop de poussée (450 lb au lieu de 180 à 200) [F 4476] : c'est pourquoi le calage au sol doit baisser.

### Hélice classique (tables)

`Poussée = thrust_scalar × rendement(J, β) × puissance absorbée / vitesse` [D EN+]. Les deux PC-12 l'utilisent. Plus prévisible, mais il faut écrire deux tables complètes.

### Poussée idéale, pour contrôler

`P · rendement = T · (V + w)`, `T = 2 ρ A (V + w) w`. À l'arrêt : `T = (2 ρ A)^(1/3) · P^(2/3)`.
Pour 895 ch, 7,583 pi de diamètre et un rendement de 0,855, on tombe 1 à 4 % sous la poussée tirée du manuel, de 125 à 300 kt au niveau de la mer [E].

---

## 14. Ressorts et amortisseurs du train

Chaque ligne `point.i` donne 20 valeurs [D FM] :

| Rang | Rôle | Valeur usuelle | Nous (avant / principales) |
|---|---|---|---|
| 0 | type (1 roue, 2 frottement) | | 1 / 1 |
| 1 à 3 | position, **amortisseur détendu** | mesurée | −7,464 / −17,028 |
| 4 | vitesse d'impact qui casse, pi/min ; 0 = indestructible | 1000 à 2000 | 2000 / 2000 |
| 5 | frein (1 gauche, 2 droite) | | 0 / 1 et 2 |
| 6 | rayon de roue, pi | mesuré | 0,59 / 0,733 |
| 7 | braquage maxi, degrés ; 180 = roue folle | 20 à 60 | 20 / 0 |
| 8 | écrasement statique, pi, **à `max_gross_weight`** | 0,2 à 0,45 | 0,4167 / 0,4333 |
| 9 | course maxi / écrasement statique | 2 à 5 | **1,46 / 1,25** |
| 10 | amortissement (1 = critique) | 0,5 à 0,9 | 0,6 / 0,6 |
| 11, 12 | secondes de sortie et de rentrée | chronomètre | 5,4 et 5,6 / 10 et 10 |
| 14, 15 | vitesse limite de rentrée, vitesse de casse | manuel | 150 et 178 |
| 16 | exposant du ressort | 1 à 1,5 | **3 / 4** |

**Ressort** : W = charge du point à la masse maximale, calculée par le simulateur d'après les positions ; SC = rang 8 ; R = rang 9 ; n = rang 16 ; `k0 = W / SC` ; `xmax = R · SC` [D FM+]

- `spring_exponential_fix = 1` (le nôtre) : `F = k0 · x · [1/n + (r · x^(n−1) − 1/n) · x/xmax]`, avec `r = [R + (1 − R)/n] / SC^(n−1)`.
- `spring_exponential_fix = 0` : `F = k1 · x · [x̄ + (n−1) · x̄^n] / n`, avec `x̄ = x/xmax`, `k1 = k0 · n · R / (1 + (n−1)/R^(n−1))`.
- Dans les deux cas `F(SC) = W`. En butée (première formule) : `F(xmax) = W · R^n · [R + (1−R)/n]`.
- Au-delà de la butée, la force **n'augmente plus** [D PR] : un choc trop fort traverse le ressort.
- Un avion plus léger que `max_gross_weight` se tient donc plus haut.

**Contrôle dans le jeu** : notre avion au parking se tient 7 mm plus haut que ce calcul [M, session principale, sur photos]. La formule est la bonne.

**Règle usuelle** : écrasé de 30 à 50 % de la course à l'arrêt [D WC] ; 30 à 40 % marche le mieux d'après un développeur [F 4007]. Nous : 67 % et 80 %.

**Choc** : `V = xmax · √(k/m)` sans amortisseur sur un ressort linéaire. L'amortisseur retient en plus `c · V`, avec `c = 2 ζ √(k m)`.

**Animation** : 0 à 50 % = de rentré à sorti, 50 à 100 % = de détendu à butée [D, page animating-landing-gear]. Au sol, `GEAR ANIMATION POSITION = 50 + 50 × CONTACT POINT COMPRESSION` : vérifié à 0,00 près dans les relevés du jeu [M].

---

## 15. Pneus, freins, direction, vent de travers

**Frottement d'une roue** : `F = coefficient × charge de la roue`.

| Cas | Coefficient | Source |
|---|---|---|
| Roulement | 0,02 de base, varie avec la vitesse, la roue et l'eau | [O 3108] |
| Roulement relevé dans le jeu sur un PC-12, 3 à 28 kt | 0,017 à 0,019 au ralenti, 0,019 à 0,023 en poussant | [M] `essais/roulement_mesure.py` |
| Pneu sec, sans glisser | 1,0 à basse vitesse, 0,9 à grande | [D PR] |
| Pneu sec, en glissant | 0,8 et 0,7 | [D PR] |
| Pneu mouillé | 0,60 et 0,54 | [D PR] |

Ces valeurs ne se changent pas. L'herbe et la terre ne changent que les secousses, pas le frottement [D PR].

**Freins**
- Coefficient = position de la pédale × `toe_brakes_scale` × table, plafonné par le frottement sans glisser. Le plus grand du roulement et du freinage compte, pas la somme [O 3108].
- À très basse vitesse, le freinage est renforcé jusqu'à 2,2 fois, pour tenir l'avion arrêté [D PR].
- Relevés dans le jeu sur un PC-12 [M, `essais/freinage_mesure.py`], force de freinage divisée par le poids :

| Pédale | 0,20 | 0,27 | 0,46 | 0,54 | 0,66 | 1,00 |
|---|---|---|---|---|---|---|
| Au-dessus de 5 kt | 0,10 | 0,14 | 0,22 | 0,25 | 0,30 | 0,37 |
| Sous 3 kt | | | 0,36 à 0,39 | 0,37 à 0,38 | 0,39 | 0,37 à 0,39 |

- La force suit donc la pédale, le renfort commence vers 5 kt, il est complet à 3 kt, et le pneu plafonne : 0,65 à 0,8 fois la charge des roues freinées, état de la piste inconnu [E].
- Freins serrés à l'arrêt, la poussée charge la roue avant et soulage les roues freinées : `T = μ · W · part / (1 + μ · h / L)`, avec μ = 2,2 × `toe_brakes_scale`, part = charge des roues principales, h = hauteur de l'axe d'hélice, L = empattement [E].
- Donc `toe_brakes_scale ≈ coefficient de freinage voulu`. Un avion réel freine vers 0,40 au mieux sur sol sec, la moitié sur sol mouillé [F 3108].
- Les roues ne peuvent pas être bloquées par le joueur [O 18860].
- `toe_brakes_scale = 0` coupe aussi le frein de parc [F 5501].

| Clé | Effet réel | Valeur usuelle | Nous | Source |
|---|---|---|---|---|
| `toe_brakes_scale` (systems.cfg) | force de freinage | 0,2 à 0,5 [E] | **1,0** | [D SY] |
| `differential_braking_scale` | freinage par le palonnier | 0 par défaut | 1,0 | [D SY] |
| `parking_brake` | frein de parc présent | 1 | 1 | [D SY] |
| `max_speed_full_steering`, `max_speed_decreasing_steering` (pi/s) | braquage complet sous la première, minimal au-dessus de la seconde | 16 à 40 et 40 à 140 | 20 et 50 | [D FM], [M] |
| `min_available_steering_angle_pct` | part du braquage gardée à grande vitesse | 0 à 0,2 | 0,25 | [D FM], [M] |
| `allow_stopped_steering` | braquage à l'arrêt | 1 | 1 | [D FM] |
| `ground_crosswind_effect_zero_speed`, `_max_speed` | vent de travers annulé sous la première vitesse, complet au-dessus de la seconde ; −1 = toujours réel | 5 et 80 pi/s | absents | [D FM] |
| `ground_high_speed_steeringwheel_static_friction_scalar`, `ground_high_speed_otherwheel_static_friction_scalar` | tenue de côté des roues à grande vitesse, directrices puis autres ; plus petit = l'avion glisse | 1 ; 3 sur un PC-12 | absents | [D FM] |

**Virage au sol** : `rayon = empattement / tan(braquage)`. Notre empattement fait 2,915 m. Le manuel (demi-tour en 24,0 m) correspond à un braquage équivalent de **26°** [E]. C'est un minimum : le pneu avant glisse un peu. Le PC-12 relevé dans le jeu tourne 19 % plus large que sa géométrie à 2 ou 3 kt, et deux fois plus large à 14 kt [M, empattement supposé de 3,5 m].
Force de côté d'une roue : `C(glissement) × charge`, avec `glissement = braquage − atan(Vx/Vz)` [D PR].

**Origine du modèle** [O 6672, reproduit par Asobo] : quand la roue centrale se trouve **derrière** l'origine du modèle, le simulateur prend l'avion pour un avion à roulette de queue et inverse la direction. Même sans inversion, le centre de virage est faux et les roues principales glissent de côté. Conseil d'Asobo : garder l'origine du modèle, le repère et le centre de gravité proches. Chez nous la roue avant est 7,5 pi derrière l'origine.
`tailwheel_algo_detection` « Modern » doit éviter l'inversion [D WC] ; rien ne prouve qu'il corrige le centre de virage.

**Nouveau modèle de contact** (inactif chez nous : sans ses clés, l'ancien tourne) [D FM]

| Clé | Effet réel | Départ conseillé |
|---|---|---|
| `ground_new_contact_model_gear_flex` | souplesse du pneu, pi/lb | 1 / masse (≈ 0,00013) |
| `ground_new_contact_model_gear_flex_damping` | amortissement du pneu | 1 % de la masse (≈ 75) |
| `ground_new_contact_model_up_to_speed_lateral`, `ground_new_contact_model_up_to_speed_longitudinal` | vitesse (pi/s) jusqu'à laquelle le nouveau modèle agit ; au-delà, l'ancien reprend | 10000 = toujours |
| `ground_new_contact_model_up_to_speed_lateral_steering` | même chose pour les roues directrices | 0,1 par défaut |
| `ground_new_contact_model_rolling_stickyness` | réduit le frottement de côté d'une roue qui roule ; 1 = aucun effet | 0,5 puis ajuster |
| `enable_high_accuracy_integration` | tient compte des petites vibrations de l'avion au sol (moteur, vent) | 1 |

Limites signalées : glissade de côté frein de parc serré à pleine puissance [F 8800], trop d'autorité de direction [F 9757], frottement qui réapparaît en ralentissant [O 8214 : au programme]. À n'essayer qu'après le reste.

---

## 16. Calcul de fluide (CFD)

Éteint par défaut (`CFD_EnableSimulation = 0`). Il calcule l'air autour de l'avion sur une petite grille (20 cases de côté) et peut réinjecter le résultat sur le corps, la dérive, l'empennage et l'hélice (`CFD_ReinjectBody`, `CFD_ReinjectVTailX`, `CFD_ReinjectHTailY`, `CFD_ReinjectRotors`) [D FM].

- Pour : souffle et déflexion plus vrais sur l'empennage.
- Contre : la page de débogage prévient que cela peut casser un modèle déjà réglé et demande tout un nouveau réglage [D CFD].
- `CFD_ReinjectRotors` exige l'hélice moderne [D FM].

Conseil : le laisser éteint jusqu'à ce que l'avion vole bien. Un des deux PC-12 l'utilise (corps et dérive).

---

## 17. Limites, dégâts, outils de contrôle, points obscurs

**Dégâts** [D FM], [D TU-TE], [O 6762]
- Facteur de charge permis = limite × `load_safety_factor`. Au-delà pendant plus d'une seconde : casse. Les limites négatives s'écrivent avec le signe moins.
- Au-delà de VNE plus de 6 s : casse. Train sorti au-delà du rang 15 : dégâts.

**Outils du mode développeur**

| Écran | Ce qu'il vérifie |
|---|---|
| Debug > Weight | centrage, inerties, inertie estimée |
| Debug > Drag | polaire, traînée cachée |
| Debug > Stall | incidence de décrochage, avertisseur |
| Debug > Wheels, Ground | écrasement, charge, glissement, avion classique ou tricycle |
| Debug > Ground Effect | effet de sol réel selon la hauteur |
| Debug > Sim Forces | force de chaque tranche, vrillage, souffle |
| Aerodynamics Analysis | moments de l'ancien et du nouveau modèle, hélice exclue |
| Propeller RPM Limiter Analysis | réglage du limiteur de régime |
| Flight Performance | export des performances dans un fichier |

**Non publié, ou contradictoire**
1. Formule exacte de l'hélice moderne.
2. Loi de l'effet de sol selon la hauteur.
3. Déflexion de l'air sur l'empennage : jamais mentionnée.
4. Normalisation et anciennes clés : une page dit que les clés de moment sont ignorées, le guide de physique dit que la normalisation les prend pour cible.
5. Somme (guide de physique) ou maximum (Asobo, fil 3108) du roulement et du freinage.
6. Signe de `wing_twist`.
7. Traînée du train : 0,005 à 0,01 dans le tutoriel, 2 à 5 fois plus sur des avions réels à train fixe ou lourd, et 0,03 pour notre avion d'après son manuel [E].
8. La page « Propellers » du tutoriel répond « introuvable » (404) : je n'ai pas pu la lire.

---

## 18. Sources

**Documentation** — base `https://docs.flightsimulator.com/msfs2024/retail/`

| Code | Page |
|---|---|
| FM | `content-configuration/cfg-files/flight_model.cfg/` |
| FM+ | `content-configuration/cfg-files/flight-model/additional-flight-model-information/` |
| EN | `content-configuration/cfg-files/engines.cfg/` |
| EN+ | `content-configuration/cfg-files/engines/engines.cfg-additional-information/` |
| SY | `content-configuration/cfg-files/systems.cfg/` |
| CAM | `content-configuration/cfg-files/cameras.cfg/` |
| PR | `samples-tutorials/primers/flight-model-physics-primer/` |
| WB, WC | `samples-tutorials/tutorials/tuning-the-flight-model/weight-and-balance/` et `…/wheels-and-contact-points/` |
| TU-AE | `…/tuning-the-flight-model/basic-aerodynamics/` |
| TU-GE | `…/tuning-the-flight-model/geometry/` (aircraft, wing, tail, fuselage, other-surface) |
| TU-MB | `…/tuning-the-flight-model/tuning-the-flight-model/` |
| TU-TE | `…/tuning-the-flight-model/testing-the-aircraft/` et `…/fine-tuning/` |
| TU-EN | `…/tuning-the-flight-model/engines/` (tuning-engines, turbine-engines, engine-fine-tuning) |
| CFD | `devmode/editors/simobject-editor/debug/debug-aircraft-cfd/` |

**Forum des développeurs** — `https://devsupport.flightsimulator.com/t/<sujet>/<numéro>`. L'adresse complète de chaque fil est sur la première ligne de `forum/fil_<numéro>.txt` ; celle de chaque page sur la première ligne de `doc/*.txt`.

**Avion réel**

| Code | Document |
|---|---|
| PIM | Manuel TBM 960, édition 0 : https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf |
| AAIB | Rapport AAIB 5/2005 (TBM 700) : https://assets.publishing.service.gov.uk/media/5422ecdd40f0b6134200012d/N30LT_5-05.pdf |
| P Collins 2006 | Essai du TBM 850, Flight International : https://flightglobal.com/flight-test-eads-tbm850-propelled-to-success/68323.article |
| CFR60 | 14 CFR partie 60, annexe B : https://www.govinfo.gov/content/pkg/CFR-2014-title14-vol2/pdf/CFR-2014-title14-vol2-part60-appB.pdf |
