# Critique de flight_model.cfg et engines.cfg

Fichiers examinés : `paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/` (`flight_model.cfg` 22 088 octets, `engines.cfg` 15 833 octets, `systems.cfg` pour les freins), version du 23/12/2026. Modèle moderne (`modern_fm_only = 1`).

**Aucune correction de ce document n'a été essayée dans le jeu.** Les chiffres viennent de `perf.py` (31 contrôles à la main sur 31 bons) et du manuel officiel. Marques : [O] officiel (manuel de l'avion, enquêtes, réponses d'Asobo), [D] documentation MSFS, [F] autre développeur sur le forum, [P] presse et instructeurs, [M] mesuré, [E] calculé ou estimé. Un nombre après la marque est le numéro du fil du forum. Les liens sont au chapitre 18 de `formules.md` et au chapitre 24 de `vol/donnees/donnees_vol.md`.

## Résumé

| Point | Sujet | Gravité | Ce que le pilote verrait |
|---|---|---|---|
| 1 | Origine du modèle trop en avant | haute, à confirmer | direction inversée ou avion qui glisse en virage au sol |
| 2 | Ressorts du train presque en butée | haute | chocs secs, rebonds, nez qui tape |
| 3 | Freins trop forts | haute | arrêt en 600 pi au lieu de 1840 |
| 4 | Tire du mauvais côté au décollage | haute | pied gauche au lieu du pied droit |
| 5 | Hélice au ralenti sol et en inversion | haute | part tout seul au parking ; survitesse en inversion |
| 6 | Empennage trop raide | moyenne | nez lourd, arrondi difficile |
| 7 | Dérive comptée double | moyenne | girouette au sol, lacet trop vif |
| 8 | Volets | moyenne | nez trop haut en finale |
| 9 | Traînée du train | moyenne | remise de gaz trop facile (+18 %) |
| 10 | Effet de sol | moyenne | flotte à l'arrondi |
| 11 | [FLIGHT_TUNING] presque vide | moyenne | nez qui oscille, sensible aux turbulences |
| 12 | Compensateur de décollage à 0 | moyenne | manche lourd à la rotation |
| 13 | Inerties faibles | légère | réactions trop vives |
| 14 | Décrochage | légère | perte de portance brutale |
| 15 | Direction au sol | légère | virage trop large, zigzag à grande vitesse |
| 16 | Petits points | légère | |

**Ce qui est juste, à ne pas toucher**
- Vitesses de décrochage : +0,8 % d'écart moyen, 2,4 % au pire, sur 12 lignes du manuel.
- Montée lisse −0,6 % (1,7 % d'écart absolu moyen), croisière maximale +0,1 % (0,7 %), finesse planée −1,6 %.
- Avertisseur de décrochage : la valeur par défaut du simulateur respecte le manuel (point 14).
- Hauteur et assiette au sol : l'avion se tient à 7 mm du calcul dans le jeu [M, session principale].
- `tailwheel_algo_detection` « Modern », `spring_exponential_fix`, formule des volets, signe des facteurs de charge, signe de l'axe de poussée, clés FSX conservées.
- Tables de Ng et de couple. Autorité en roulis à basse vitesse : 29 à 36 °/s à 85 kt, le vrai fait 60° en 3 s environ [O BEA].

---

## 1. Origine du modèle : 4,7 m devant le centre de gravité

**Constat.** `reference_datum_position = 0, 0, 0`. L'origine du modèle 3D est 1,1 m devant l'hélice. La roue avant se trouve 7,5 pi derrière elle, les roues principales 17,0 pi, le centre de gravité 15,5 pi.

**Risque.**
- Asobo a reproduit le défaut : roue centrale derrière l'origine du modèle = direction inversée, et centre de virage faux [O 6672].
- Même sans inversion, le développeur du PC-12 SWS voyait ses roues principales glisser de côté. Il a depuis reculé son origine de 10 pi [M].
- Le guide de physique déconseille l'origine au bout du nez [D].
- `tailwheel_algo_detection` « Modern » devrait éviter l'inversion. Rien ne prouve qu'il corrige le centre de virage.

**À faire d'abord : un essai.** 5 kt, pédale à droite à fond. L'avion doit tourner à droite, sans que les roues principales dérapent, et faire demi-tour en 24 m entre bouts d'ailes (29 m avec le braquage actuel de 20°).

**Correction, seulement si l'essai est mauvais.** Reculer l'origine de 15,648 pi (4,7695 m), au quart de la corde :

| Où | Avant | Après |
|---|---|---|
| `reference_datum_position` | 0, 0, 0 | 15.648, 0, 0 |
| `aero_center_lift` (se compte depuis l'origine) | −15.648 | 0 |
| `eyepoint` de `cameras.cfg`, première valeur | −15.484 (copie de travail) | +0.164 |
| nœud `TBM960_AXE_HELICE` du modèle commun | −1,10 m | +3,6695 m |

- Toutes les autres positions du cfg se comptent depuis le repère : elles ne changent pas. Les `attach_offset` sans nœud non plus [D].
- `perf.py` donne le même équilibre avant et après.
- À vérifier un par un : vues fixes, lumières, effets, sons, véhicules de parc.

---

## 2. Ressorts du train presque en butée

**Constat à 7394 lb** [E, formule confirmée à 7 mm près]

| | Avant | Principales |
|---|---|---|
| Écrasement à l'arrêt | 4,87 po sur 7,30 (67 %) | 5,17 po sur 6,50 (80 %) |
| Course restante | 2,4 po | 1,3 po |

- Règle usuelle : 30 à 50 % [D]. Deux PC-12 : 20 à 33 % [M].
- La butée est atteinte à 510 pi/min avec les amortisseurs, 242 sans. Un atterrissage ferme fait 600.
- Au-delà de la butée la force n'augmente plus [D] : choc, puis rebond à 200 pi/min.
- Amortissement réel du pompage : 0,29, donc plusieurs oscillations.

**Correction** : même écrasement statique, donc **même hauteur au sol**, mais plus de course, exposant 2, amortissement 0,8.

```
point.0 = Name:RoueAvant #Properties: 1, -7.464, 0, -4.917, 2000, 0, 0.59, 26, 0.4167, 2.0, 0.8, 5.4, 5.6, 0, 150, 178, 2, 1
point.1 = Name:RoueGauche #Properties: 1, -17.028, -6.355, -4.882, 2000, 1, 0.733, 0, 0.4333, 1.7, 0.8, 10, 10, 2, 150, 178, 2, 1
point.2 = Name:RoueDroite #Properties: 1, -17.028, 6.355, -4.882, 2000, 2, 0.733, 0, 0.4333, 1.7, 0.8, 10, 10, 3, 150, 178, 2, 1
```

Résultat calculé : 48 % et 58 %, butée à 881 pi/min avec amortisseurs, amortissement 0,55, assiette 0,38° (0,36° avant). `static_pitch` et `static_cg_height` restent bons.

**À faire EN MÊME TEMPS : les animations.** La course du simulateur devient plus longue que celle du modèle 3D. Sans correction, la jambe se comprimerait trop peu à l'image et la roue entrerait dans le sol.

1. Trains principaux, ligne 32 de `TBM960_TRAIN_GAUCHE.xml` et de `TBM960_TRAIN_DROIT.xml` : remplacer `50 - 2 * 0 max 100 min` par `50 - 2.72 * 0 max 100 min` (1,7 / 1,25 = 1,36).
2. Train avant, composant `TRAIN_AVANT_RELEVAGE` de `TBM960_TRAIN.xml` : ajouter ce paramètre à côté de `ANIM_NAME`. Le gabarit du SDK le déclare « Default », il peut donc être remplacé [D, `Landing_ParametersFn.xml`].

```xml
<ANIM_CODE>(A:GEAR ANIMATION POSITION:0, percent) sp0 l0 50 &gt; if{ l0 50 - 1.37 * 50 + 100 min } els{ l0 }</ANIM_CODE>
```

3. Braquage visuel, ligne 24 de `TBM960_TRAIN.xml` : multiplier l'angle par 20/26, à cause du point 15.

Aucun modèle n'est à réexporter. Au-delà de la course du modèle, la roue entre dans le sol de 2,3 po au plus, dans un choc très dur seulement.

**Contrôle** : à l'arrêt, `CONTACT POINT COMPRESSION` doit lire environ 0,48 à l'avant et 0,58 aux principales (0,67 et 0,80 aujourd'hui), si cette variable vaut bien écrasement / course [E].
**Repli** si l'avion reste dur : rapports 2,0 / 2,0, amortissement 0,9 (48 %, 49 %, butée à 1169 pi/min).

---

## 3. Freins trop forts

**Constat.** `toe_brakes_scale = 1.0` dans `systems.cfg`. Freinage = pédale × cette clé × charge des roues freinées [O 3108]. Des relevés faits dans le jeu sur un PC-12 confirment que la force suit la pédale, puis plafonne [M, `essais/freinage_mesure.py`].

| Atterrissage, volets LDG | Manuel | Aujourd'hui | 0,28, pédales à fond | 0,28, pédales à 80 % |
|---|---|---|---|---|
| 7110 lb, niveau de la mer | 1840 pi | 606 pi | 1554 pi | 1800 pi |
| Écart moyen, 4 lignes | | −67,5 % | −16 % | −2 % |
| Décélération moyenne | 0,14 à 0,16 g | 0,44 g | 0,17 g | 0,15 g |

**Risque.** Nez qui plonge, avion qui bascule sur la roue avant, atterrissages irréels.

**Correction** : `toe_brakes_scale = 0.28`. C'est un compromis entre deux demandes du manuel :
- Le roulage de ses tableaux, freinage maximum : 0,19 à 0,23.
- Au décollage court, plein couple **avant** de lâcher les freins [O 4.4.46] : 0,28 au moins à 7394 lb.

| Poussée retenue à l'arrêt, freins serrés [E] | 5512 lb | 6579 lb | 7394 lb |
|---|---|---|---|
| 0,22 | 1860 lb | 2230 lb | 2520 lb |
| **0,28** | 2250 lb | 2700 lb | 3050 lb |
| 0,32 | 2490 lb | 2990 lb | 3370 lb |

La poussée à plein couple vaut 2630 à 2990 lb selon le modèle d'hélice [E]. Le calcul compte le renfort de 220 % à l'arrêt [D], visible dans le jeu sous 5 kt [M], et le poids que la poussée reporte sur la roue avant.

**Contrôle** : à 7394 lb, freins serrés, monter à plein couple. L'avion ne doit pas avancer. S'il glisse, essayer 0,32. Vers 5500 lb il glissera sans doute quand même, parce que le pneu plafonne.

---

## 4. L'avion tirera du mauvais côté au décollage

**Constat.**
- `ThrustAnglesPitchHeading.0 = -1.0, 3.0` : l'axe est dévié de 3° à droite. C'est juste, mesuré sur cinq photos (± 0,4°).
- Sur le vrai avion, cette déviation compense le souffle tournant. Chez nous `engine_wash_on_roll` est absent, donc à 0, et le calcul de fluide est éteint : **le souffle n'existe pas, sa compensation si**.
- Le simulateur ajoute en plus 0,45° de direction calée d'office [D].

| | 60 kt | 90 kt | 124 kt | Croisière haute |
|---|---|---|---|---|
| Lacet à droite dû à l'axe (lb·pi) | 1460 | 1211 | 1059 | 455 |
| Direction à gauche pour le tenir | 4,6° | 1,7° | 0,8° | 0,1° |

**Risque.** Le vrai avion part à **gauche**, demande environ 5 kg de pied droit au début du roulage, et presque rien à 90 kt [P Collins 2006]. Le manuel dit la même chose pour la remise de gaz [O]. Le nôtre partira à droite.

**Correction**
1. Ajouter `engine_wash_on_roll = 1` et `rudder_engine_wash_on_roll = 1` (valeurs conseillées [D]).
2. Si l'avion part encore à droite : ramener le second angle de 3,0 à 1,0, puis 0.
3. Ne pas inverser le signe de `engine_wash_on_roll`.

**Contrôle** : plein couple, sans vent, pieds au plancher. L'avion doit partir doucement à gauche.

---

## 5. Hélice : ralenti sol et inversion

**Constat, ralenti sol.** À 8° de calage l'hélice pousse 240 à 500 lb entre 900 et 1300 tr/min. Le frottement de roulement n'est que de 148 lb. **L'avion partira tout seul.** Le manuel dit que le ralenti sol ne suffit pas pour rouler [O 4.4.38].

**Constat, inversion.** À −9,3° et 1900 tr/min l'hélice absorbe 122 lb·pi quand la turbine en donne 734 : **rien ne retient le régime**. L'emballement est signalé par d'autres développeurs avec l'hélice moderne [F 4732].

**Constat, couple absorbé.** `prop_mod_use_absorbed_torque = 0` : la turbine ne sent pas le couple de l'hélice moderne [D]. Le régime de ralenti est alors faux [F 4476].

**Constat, seuil.** Sous 5,7° de calage, le simulateur remplace le calcul par des constantes (`prop_betathreshold`). C'est documenté pour les tables classiques [O 16799] ; pour l'hélice moderne je n'ai pas trouvé de réponse. L'inversion tombe en plein dedans.

**Correction, à essayer à part** (`variante_helice.json`), section `[PROPELLER]` :

```
prop_mod_use_absorbed_torque = 1
prop_mod_aoa_lift_delta_deg = 4
minimum_on_ground_beta = 2
prop_betathreshold = 0.00000001
prop_rpm_limiter_ff_governor_max_rpm = 1900
prop_rpm_limiter_ff_governor_pid = 200, 50, 0.2
prop_rpm_limiter_ff_governor_active_below_throttle_pos = -0.02
```

Résultat calculé au ralenti : 1141 tr/min, 112 lb, 2,5 % de couple. Les films du vrai avion donnent 1117 tr/min et 3 % [M]. En vol, la poussée ne change pas et les angles montent de 2°.

Le frottement de roulement relevé dans le jeu est de 0,017 à 0,019 fois le poids [M, sur un PC-12], soit 110 à 124 lb à 6500 lb. L'avion devrait donc tenir, mais de peu. S'il rampe, descendre à 1° (88 lb, 1161 tr/min).

**Contrôle**
- Au parking, freins lâchés : l'avion ne doit pas bouger.
- Inversion à l'arrêt puis à 60 kt : le régime ne doit pas dépasser 1900 à 1950 tr/min. **Couper l'inversion au premier signe d'emballement.**
- Fenêtre Propeller RPM Limiter Analysis pour ajuster les trois gains.
- Relire `PROP THRUST` à plein couple : un développeur signale une perte de poussée quand le couple absorbé passe à 1 [F 4476].

**Poussée en vol.** La formule du jeu n'est pas publiée. Mon calcul par pale donne 2 à 4 % de plus que celui qui a servi à caler la traînée. Il faut donc lire `PROP THRUST` à 100 % de couple et la diviser par la poussée d'une hélice idéale :

| Vitesse corrigée, altitude | Hélice idéale | Attendu si la polaire actuelle est bonne |
|---|---|---|
| 124 kt, niveau de la mer | 1991 lb | 1690 lb |
| 170 kt, niveau de la mer | 1582 lb | 1350 lb |
| 170 kt, 10 000 pi | 1377 lb | 1180 lb |
| 207 kt, 28 000 pi | 866 lb | 740 lb |

| Rapport trouvé à 170 kt | `drag_coef_zero_lift` | `induced_drag_scalar` |
|---|---|---|
| 0,84 | 0,0247 | 1,05 |
| 0,855 (cas supposé) | 0,0250 | 1,24 (fichier actuel) |
| 0,87 | 0,0255 | 1,40 |
| 0,89 | 0,0260 | 1,62 |

Plus simple, avec le même résultat en montée et en croisière : garder la polaire et mettre `thrust_scalar = 0,855 / rapport trouvé`.

---

## 6. Empennage trop raide

**Constat.** `elevator_lift_coef = 4.2` est juste pour la forme de l'empennage. Mais un vrai empennage vole dans l'air dévié par l'aile et ne « sent » qu'une bonne moitié de l'incidence. La documentation ne parle nulle part de cette déviation : je suppose que le simulateur l'ignore [E].

| À 124 kt | Vrai avion | Aujourd'hui | Variante |
|---|---|---|---|
| Marge statique, sans déviation | environ 22 % | 78 % | 56 % |
| Angle d'empennage pour décrocher volets LDG, centrage avant | | 20,9° demandés, **18,0° disponibles** | 24,4° demandés, 25,5° disponibles |

**Risque.** Nez lourd, gros braquages en virage serré, arrondi impossible avec un centrage avant.

**Correction**

```
elevator_lift_coef = 3.0
elevator_maxangle_scalar = 0.85
elevator_elasticity_table = 0:1, 85:1, 130:0.55, 180:0.40, 240:0.30
```

- 0,85 dépasse la fourchette conseillée de 0,5 à 0,75 : il faut ce surplus parce que la pente baisse.
- La table est durcie à grande vitesse pour garder le facteur de charge sous la rupture : 4,8 g manche au ventre à 207 kt, 5,3 g à 266 kt [E].
- Changer la pente peut déplacer l'assiette de croisière [O 4447] : reprendre ensuite `htail_incidence`.

**Contrôle** : virer à 30° puis à 60° d'inclinaison et sentir le manche. Décrocher volets LDG avec un pilote seul à bord. L'avion doit arriver au décrochage avant la butée.

---

## 7. Dérive comptée deux fois

**Constat.** Le simulateur double en interne la surface de dérive [F 18692 ; O 18368, connu, pas de correction prochaine]. Notre pente de 2,2 agit comme 4,4. De plus toute la dérive pivote : 35° × 0,6 = 21°, soit 16 à 21° de dérapage à fond de pédale. Le vrai fait 10° environ [P].

**Risque.** Forte girouette par vent de travers, nez qui claque, dérapages énormes.

**Correction** : `rudder_lift_coef = 1.4` (essayer 1,1 à 1,7) et `rudder_maxangle_scalar = 0.5` (descendre à 0,4 si le dérapage dépasse 14°).

**Contrôle** : 100 kt, palier, pédale à fond, ailes tenues : 10° de dérapage, environ 10° d'inclinaison contraire. `INCIDENCE BETA` le donne.

---

## 8. Volets : nez trop haut en finale

**Constat.** La huitième valeur de `flaps-position` vaut 0,5 : la moitié seulement du gain est présente à incidence nulle. Un volet à fente donne un gain presque constant.

| Assiette sur une pente de 3°, train et volets LDG | Aujourd'hui | Variante |
|---|---|---|
| 5512 lb, 80 kt | +2,0° | −1,4° |
| 6579 lb, 85 kt | +2,7° | −0,6° |
| 7110 lb, 85 kt | +3,6° | +0,7° |

Les pilotes décrivent une finale **nez bas**, avec une tendance à arrondir trop haut [P]. L'assiette de toucher idéale est de 4 à 7° [P SimCom] : 6 à 8° avec la variante, 8,5 à 10° aujourd'hui.

**Correction**

```
flaps-position.1 = 10, 178, 0.6, 0.74, 1, 0, -0.5, 0.9
flaps-position.2 = 34, 122, 1, 1, 1, 0, -0.5, 0.95
```

- Le −0,5 recule la portance d'un demi-pied : le nez descend un peu quand on sort les volets.
- Le 0,6 du premier cran allège la traînée des volets TO, trop forte aujourd'hui (montée TO −3,3 %).
- Les vitesses de décrochage ne changent pas.

---

## 9. Traînée du train

**Constat.** `drag_coef_gear = 0.01`. Le manuel dit que le train sorti réduit la montée de **moitié** [O 3A.7.6]. Calcul à 6579 lb :

| `drag_coef_gear` | 0,01 | 0,02 | 0,03 | 0,045 |
|---|---|---|---|---|
| Montée à 124 kt | −8 % | −16 % | −25 % | −37 % |
| Montée à 150 kt | −15 % | −30 % | −45 % | −67 % |

Montée volets LDG et train sorti : +18,1 % d'écart au manuel aujourd'hui, +0,7 % avec la variante. Une remise de gaz serait trop facile, et la descente train sorti trop plate.

**Correction** : `drag_coef_gear = 0.03` et `flap_induced_drag_scalar = 1.24`. `drag_coef_flaps` reste à 0,06.

---

## 10. Effet de sol trop fort

**Constat.** La table vient d'un exemple ancien et donne +15 à +25 % de portance près du sol. La théorie dit 5 à 10 %, deux PC-12 ont 10 % au plus. Le vrai TBM ne flotte pas à 90 kt ou moins [P].

**Correction** : `lift_coef_ground_effect_mach_table = 0:1.10, 0.1:1.08, 0.2:1.06, 0.3:1.05, 0.5:1.03, 1:1`

**Contrôle** : à 80 kt sur l'axe, manette au ralenti à 20 pi, l'avion doit se poser sans attendre.

---

## 11. [FLIGHT_TUNING] presque vide

**Constat.** Quatre clés seulement. Toutes les autres prennent leur valeur par défaut, dont deux qui gênent : `engine_wash_on_roll` à 0 (point 4) et les stabilités gyroscopiques à 0.

Mouvements propres calculés à 124 kt [E] :

| | Aujourd'hui | Variante | À viser |
|---|---|---|---|
| Oscillation en tangage | 1,2 s, amorti 0,31 | 1,5 s, amorti 0,28 | amorti 0,6 |
| Roulis hollandais | 2,7 s, amorti 0,10 | 3,8 s, amorti 0,07 | éteint en 2 à 3 cycles (0,16) |
| Longue oscillation | 29 s | 29 s | 20 à 60 s |

Ces chiffres **ne comptent pas** les amortissements ajoutés par les clés ci-dessous.

**Correction** : écrire toutes les clés, même à leur valeur par défaut, pour savoir ce qu'on règle.

```
pitch_stability = 1.5
roll_stability = 1.0
yaw_stability = 2.0
pitch_gyro_stability = 0.5
roll_gyro_stability = 0.5
yaw_gyro_stability = 0.5
torque_on_roll = 1.0
p_factor_on_yaw = 1.0
gyro_precession_on_pitch = 1.0
gyro_precession_on_yaw = 1.0
engine_wash_on_roll = 1.0
rudder_engine_wash_on_roll = 1.0
```

**Comment régler ensuite, dans l'ordre**
1. Tangage : petit coup de manche à 150 kt. Le nez doit revenir en une oscillation. Sinon monter `pitch_stability` de 0,5, jusqu'à 3.
2. Lacet : petit coup de palonnier. Deux ou trois balancements au plus. Sinon monter `yaw_stability` de 0,5, jusqu'à 3.
3. Avion trop secoué par les turbulences : baisser les stabilités, monter les stabilités gyroscopiques (0 à 2).
4. Avion qui penche en croisière : ajuster `torque_on_roll` (0,8, puis 0,6).
5. Le pilote trouve l'hélice trop présente : `p_factor_on_yaw` 0,7 et `torque_on_roll` 0,8, comme dans les retouches faites sur le PC-12 SWS de ce PC le 10/11/2026.

---

## 12. Compensateur de décollage

**Constat.** `elevator_trim_neutral = 0`. Pour que l'avion décolle de lui-même vers 1,3 VR, il faut 0,2 à 6,7° à cabrer à 7394 lb, selon le centrage et selon que l'empennage voit ou non l'air dévié par l'aile [E]. Avec une efficacité de 1, notre compensateur va jusqu'à 15°, tout près de l'angle qui fait décrocher l'avion lisse (17°) : oublié à fond, il cabrerait fort.

**Correction** : `elevator_trim_neutral = 3` et `elevator_trim_effectiveness = 0.7` (butée réelle 10,5°).

**Contrôle** : au décollage à 7394 lb, manche presque libre, l'avion ne doit **pas** quitter le sol avant 90 kt. En croisière à 207 kt, le compensateur doit être près de 0 ; sinon régler `htail_incidence` (calage officiel : 0,5° bord d'attaque haut).

Attention : MSFS 2024 prend aussi le compensateur du fichier de situation au départ [O 10836].

---

## 13. Inerties

| (slug·pi²) | Actuel | Mon calcul par pièces | Autre lot | Conseil |
|---|---|---|---|---|
| Tangage | 6700 | 9064 (7700 à 10550) | 7510 | **8300** |
| Lacet | 8500 | 12623 (10700 à 14700) | 10550 | **11500** |
| Roulis | 4100 | 4345 (3740 à 5000) | 3720 | 4100 |

Trop faible, l'inertie en tangage fait danser le nez à chaque coup de manette [O 17127].
**Contrôle** : lire l'inertie estimée dans Debug > Weight. Si elle diffère de plus de 20 %, la suivre.

---

## 14. Décrochage

- **Avertisseur : ne rien ajouter.** Le simulateur sonne à 70 % de l'incidence de décrochage, soit 12,0°. Le manuel exige au moins 5 kt d'avance [O 7.15.1]. Marges calculées : 11 à 12 kt lisse, 9 à 10 kt volets TO, 5,4 à 8 kt volets LDG. Une section `[STALL PROTECTION]` réglée à 13,5° tomberait sous 5 kt volets LDG.
- **Perte de portance** : tout est par défaut, donc brutal. Pour adoucir : `StallDef_EndRatio = 1.2`, `StallDef_airflowdetachspeed = 0.4`. À essayer en dernier [E].
- **Tremblement** : le vrai avion n'en a pas avant le décrochage [O AAIB]. `buffetingscalar` à 0,1 plutôt que 0,25.
- **Vrillage** : `wing_twist = -3`. Vérifier dans Debug > Sim Forces que le bout de l'aile a moins d'incidence que l'emplanture. Sinon, mettre +3 : avec le mauvais signe, l'aile décrocherait par le bout et l'avion basculerait.
- Le vrai part doucement à gauche. Le simulateur n'a pas de réglage pour un décrochage dissymétrique ; le couple moteur en donnera une part.

---

## 15. Direction au sol

| | Manuel | Aujourd'hui | Variante |
|---|---|---|---|
| Demi-tour entre bouts d'ailes | 24,0 m | 28,9 m | 24,8 m |

- Le manuel annonce 20° aux pédales, mais son cercle de virage correspond à **26°** équivalents : la roue réelle pivote plus, aidée par le frein [E].
- Au-dessus de 50 pi/s (30 kt), il reste 25 % du braquage, soit 5° : l'avion zigzague au décollage.
- 24,8 m est un calcul de géométrie. Dans le jeu, le PC-12 relevé tourne environ 19 % plus large que sa géométrie [M, empattement supposé]. Si notre demi-tour dépasse 26 m, monter à 28 ou 30°, et adapter le rapport 20/26 de l'animation.

**Correction**

```
point.0, huitième valeur = 26
max_speed_full_steering = 20
max_speed_decreasing_steering = 80
min_available_steering_angle_pct = 0.05
```

**Nouveau modèle de contact** : absent chez nous, donc l'ancien tourne. Le laisser ainsi. N'y passer que si l'avion rampe ou vibre à l'arrêt : `ground_new_contact_model_gear_flex = 0.000135`, `ground_new_contact_model_gear_flex_damping = 74`, vitesses à 10000, `ground_new_contact_model_rolling_stickyness = 0.5`, `enable_high_accuracy_integration = 1`. Risque connu : glissade de côté frein serré à pleine puissance [F 8800].

---

## 16. Petits points

| Sujet | Constat | Conseil |
|---|---|---|
| `aileron_elasticity_table` | roulis un peu faible à 230 et 266 kt (37 à 54 °/s) | `0:1, 85:1, 130:0.75, 180:0.60, 240:0.45` |
| `*_scaling_table` | commandes linéaires ; deux PC-12 adoucissent le centre | seulement si le pilote trouve l'avion nerveux : 0,7 au neutre |
| Roulis dû au dérapage | jugé exagéré par un développeur [F 4529] | essayer ; si oui, dièdre 6,2 → 4 |
| Commentaire de `aileron_to_rudder_scale` | dit « aucune liaison ailerons-direction » : le vrai a une liaison à ressort | garder 0 (la clé remplacerait le palonnier), corriger le commentaire |
| Géométrie officielle (POH TBM 700/850) | calage d'aile 2° (nous 1,5), dièdre 6,5° (6,2), profondeur 21,76 pi² (15,6), direction 11,87 pi² (8,9) | sans effet notable : seules les sommes comptent |
| `negative_g_limit_flaps_down` | −1,5 ; officiel 0 | 0 casserait l'avion au premier cahot ; −0,5 est un bon milieu |
| `rudder_limit` | une seule valeur, 35° ; le vrai a 26° à gauche, 35° à droite | rien à faire dans le cfg |
| Assiette au sol | 0,4° ; le manuel affiche 2° à cabrer, la presse de 1° à piquer à 1,7° à cabrer selon l'avion | ne pas changer le train ; décalage possible dans l'affichage de l'horizon |
| Réponse du moteur | 0 à 100 % en 3,0 à 3,9 s sur un vrai PT6A-64 [O] | chronométrer en jeu, régler `fuel_flow_controller_p` |
| Réservoirs | position latérale ± 9 pi estimée | revoir si l'avion penche en brûlant un seul côté |
| `prop_reverse_max_vel` | 30 | correct : n'agit qu'en marche arrière |

---

## Bloc à coller

Valeurs de `variante_conseillee.json`. À appliquer par étapes (voir plus bas), pas d'un coup.

**flight_model.cfg**
```
[WEIGHT_AND_BALANCE]
empty_weight_pitch_MOI = 8300
empty_weight_yaw_MOI = 11500

[CONTACT_POINTS]
max_speed_full_steering = 20
max_speed_decreasing_steering = 80
min_available_steering_angle_pct = 0.05
point.0 = Name:RoueAvant #Properties: 1, -7.464, 0, -4.917, 2000, 0, 0.59, 26, 0.4167, 2.0, 0.8, 5.4, 5.6, 0, 150, 178, 2, 1
point.1 = Name:RoueGauche #Properties: 1, -17.028, -6.355, -4.882, 2000, 1, 0.733, 0, 0.4333, 1.7, 0.8, 10, 10, 2, 150, 178, 2, 1
point.2 = Name:RoueDroite #Properties: 1, -17.028, 6.355, -4.882, 2000, 2, 0.733, 0, 0.4333, 1.7, 0.8, 10, 10, 3, 150, 178, 2, 1

[AIRPLANE_GEOMETRY]
elevator_trim_neutral = 3
elevator_elasticity_table = 0:1, 85:1, 130:0.55, 180:0.40, 240:0.30
aileron_elasticity_table = 0:1, 85:1, 130:0.75, 180:0.60, 240:0.45

[AERODYNAMICS]
drag_coef_gear = 0.03
elevator_lift_coef = 3.0
rudder_lift_coef = 1.4
lift_coef_ground_effect_mach_table = 0:1.10, 0.1:1.08, 0.2:1.06, 0.3:1.05, 0.5:1.03, 1:1

[FLIGHT_TUNING]
elevator_maxangle_scalar = 0.85
rudder_maxangle_scalar = 0.5
flap_induced_drag_scalar = 1.24
elevator_trim_effectiveness = 0.7
pitch_stability = 1.5
roll_stability = 1
yaw_stability = 2
pitch_gyro_stability = 0.5
roll_gyro_stability = 0.5
yaw_gyro_stability = 0.5
torque_on_roll = 1
p_factor_on_yaw = 1
gyro_precession_on_pitch = 1
gyro_precession_on_yaw = 1
engine_wash_on_roll = 1
rudder_engine_wash_on_roll = 1

[FLAPS.0]
flaps-position.1 = 10, 178, 0.6, 0.74, 1, 0, -0.5, 0.9
flaps-position.2 = 34, 122, 1, 1, 1, 0, -0.5, 0.95
```

**systems.cfg**
```
[BRAKES]
toe_brakes_scale = 0.28
```

`modern_fm_only = 1` et `induced_drag_scalar = 1.24` restent en place.

## Ordre d'essai

1. **Fichiers actuels, au parking** : relever l'écrasement des trois roues, la poussée au ralenti, le sens et le rayon du virage à 5 kt (points 1, 2, 5, 15).
2. **Sol** : ressorts, animations, freins, braquage. Rouler, freiner, tourner.
3. **Vol, polaire** : décrochages, puis `PROP THRUST` à 124 et 170 kt, puis croisière. Corriger la poussée ou la polaire (point 5).
4. **Train, volets, effet de sol** : montée train sorti, finale à 85 kt, arrondi.
5. **Empennage, dérive, compensateur, inerties**.
6. **[FLIGHT_TUNING]** : tangage, lacet, puis couple et souffle.
7. **Variante d'hélice** : ralenti et inversion.

Un seul groupe à la fois. Garder une copie du cfg précédent.

## Feuille d'essai

Valeurs calculées par `perf.py` [E], atmosphère standard, sans vent. Les 25 points de contrôle complets, avec tolérances et sources officielles, sont à la fin de `vol/donnees/donnees_vol.md`.

| Essai | Fichiers actuels | Variante |
|---|---|---|
| Écrasement avant / principales, 7394 lb | 67 / 80 % | 48 / 58 % |
| Assiette au sol | +0,36° | +0,38° |
| Demi-tour, pédale à fond | 28,9 m | 24,8 m |
| Poussée à l'arrêt, plein couple | 2630 à 2990 lb selon le modèle d'hélice | la même |
| Décollage 7394 lb, TO : roulage, puis 50 pi | 1730 / 2490 pi | 1750 / 2550 pi |
| Montée lisse 124 kt, 7394 lb | 2050 pi/min, 14,7° | la même |
| Montée lisse 170 kt | 1780 pi/min, 7,5° | la même |
| Montée TO 115 kt | 1850 pi/min, 14,2° | 1930 pi/min, 13,9° |
| Montée LDG, train sorti, 95 kt | 1490 pi/min, 13,1° | 1270 pi/min, 8,3° |
| Croisière 7100 lb, niveau de la mer | 244 kt vrais | la même |
| Croisière 7100 lb, 28 000 pi | 324 kt vrais, 211 corrigés | la même |
| Décrochage lisse / TO / LDG, 7394 lb | 81 / 77 / 65 kt | les mêmes |
| Avertisseur | 93 / 87 / 73 kt | 93 / 87 / 71 kt |
| Palier 85 kt, LDG, train, 7110 lb | 28 % de couple | 35 % |
| Finale 85 kt, pente 3°, 7110 lb | +3,6°, 12 % | +0,7°, 18 % |
| Atterrissage 7110 lb, freins à fond | 606 pi en 8 s | 1554 pi en 22 s |
| Poussée retenue, freins serrés, 7394 lb | 4330 lb | 3050 lb |
| Plané, hélice en drapeau, 120 kt, 10 000 pi | 1040 pi/min, finesse 13,5 | la même |

À faible puissance, `perf.py` annonce 2 à 5 points de couple de moins que le manuel : c'est la limite de son modèle d'hélice, pas une erreur du cfg.

## Ce que je n'ai pas pu vérifier

- Aucune valeur n'a été essayée dans le jeu.
- Formule de l'hélice moderne, loi de l'effet de sol selon la hauteur : non publiées.
- Absence de déviation de l'air sur l'empennage : supposée. Si elle existe, la pente de 4,2 redevient bonne. **Test** avec les fichiers actuels : 6579 lb, centrage 24 %, lisse, peu de moteur ; compenser à 150 kt puis à 90 kt et noter `ELEVATOR TRIM POSITION`. Écart proche de 9° : pas de déviation. Écart proche de 6° : déviation présente. Entre les deux, garder une pente intermédiaire [E, `essais/controles_critique.py`].
- Effet du seuil `prop_betathreshold` sur l'hélice moderne : inconnu.
- Tenue des freins à plein couple : le plafond du pneu relevé sur le PC-12 est de 0,65 à 0,8, sans connaître l'état de la piste. Au-delà de 0,30, monter `toe_brakes_scale` ne servira peut-être plus à rien.
- Défaut d'origine du modèle : prouvé sur un autre avion, pas sur le nôtre.
- Inerties, amortissements, taux de roulis : calculés, à recaler.
- Nouveau code d'animation du train : relu dans le gabarit du SDK, jamais exécuté.
