# Contrôle indépendant de servos.md et modes.md (26/12/2026)

Rien n'a été lancé, compilé ni modifié. La copie 5 n'a jamais été enregistrée en vol : aucune cause ne peut être déclarée prouvée pour l'essai du 26/12.

## En bref

1. **Ce que les deux enquêtes n'ont pas relié : le roulis emporte le vertical.** Dans `v1` et `v2`, avec HDG et ALT actifs, l'inclinaison monte lentement à 56°, puis l'altitude s'effondre (-1 300 à -1 800 ft/min, `v1` 6 719 -> 6 366 ft). Un avion qui ne tient pas ses ailes ne tient ni route, ni montée, ni VNAV. C'est la seule cause mesurée qui explique les trois à la fois (anciens PID ; non vérifiée sur la copie 5).
2. **Second candidat unique, oublié par les deux essais : le mode est vert mais AP n'est pas engagé** (directeur de vol seul). La touche AP ne fait rien, sans message, si AP/TRIMS n'est pas sur ON (`TBM960_COCKPIT.xml`, `AFCS_AP`), et `AUTO_PILOTE` recoupe AP et YD dans ce cas. L'interrupteur n'est mis sur ON tout seul que si ENGINE MODE est encore à 0 alors que le moteur tourne ou que le démarreur est actif (l. 8042).
3. Le braquage de -0,29 « d'origine inconnue » de servos.md est le palonnier : `RUDDER PEDAL POSITION` = -0,293 dans `v4.csv`.
4. Ne pas changer `ai.cfg` maintenant : les valeurs « conseillées » ont été calculées à lacet neutre et baissent I en roulis (0,5 -> 0,2), donc la force qui contre un palonnier décalé.

## Causes

| Cause annoncée | Verdict | Preuve du contrôle |
|---|---|---|
| S1. `yaw_damper_rudder_gain = 1` braque contre le virage | **non vérifiable hors jeu** | Faits justes (doc : défaut 0, « scale the resulting rudder deflection command » ; HJet 0 ; 0.7.0 sans AP, CFD 0,76 ; copie 5 à 1 ; AP et LVL envoient `YAW_DAMPER_ON`). Ni unité ni signe documentés ; le fil 17844 ne les donne pas. Aucun enregistrement avec gain 1 |
| S2. Roulis automatique trop lent (3 et 1,8) | **tient en partie** | Doc : ce sont les défauts ; HJet 10 et 5. `v5` : 3,8°/s au plus sur 2 s, compatible. Les distances en NM viennent d'un modèle. N'explique pas un avion qui ne suit pas du tout |
| S3. Bornes de I et D hors de cause | **non vérifiable hors jeu** | Un seul rejeu, unité non documentée (doc `ai.cfg`). Les passer à 100 ne gêne pas |
| S4. Le tangage ne peut pas expliquer l'absence de montée ou de VNAV | **ne tient pas tel quel** | Vrai ailes à plat seulement. `v1`, `v2` : ALT actif et altitude perdue à cause de l'inclinaison |
| S5. Anciens PID trop faibles, corrigés en copie 5 | faiblesse **tient**, correction **non vérifiable** | `ai.cfg` installé = sources. Les nouveaux PID n'ont jamais volé |
| M1. Les boutons ne sont pas la cause générale | **tient en partie** | Ordres K: présents dans la copie installée ; modes vus actifs. Mais l'engagement réel de l'AP (AP/TRIMS) n'a pas été examiné. CWS : non vérifiable |
| M2. Ordre reçu, avion non obéissant (anciens PID) | **tient** | `v4`/`v5` relus. Réserve : `v4` mêle palonnier braqué et PID faibles |
| M3. Palonnier au repos à -29 % | mesure **tient**, présence le 26/12 **non vérifiable** | `visite_utilisateur2.csv` : -6,48 ; butée de la 0.7.0 = 22°, soit 29,4 % ; `v4` : -0,293. Les vols du 25/12 après 16 h montrent environ 0, mais nos outils d'essai tiennent le palonnier (`AXIS_RUDDER_SET`) : ils ne prouvent rien. Ne touche pas le tangage, sauf par le roulis (point 1) |
| M4. Source restée sur NAV1 en vol commencé en l'air | mécanisme **tient**, application **non vérifiable** | `WTG3000MfdInstrument.tsx` ne remet FMS qu'après une vraie mise sous tension ; `90_commun.js` l. 36 : au sol seulement |
| M5. ALT SEL jamais choisie : FLC ignoré | **tient** (code) | `GarminAutopilot.ts` : `verticalPressed`, `manageAltitudeCapture` |
| M6. VNV seul ne fait pas monter | **non revérifié** | `GarminVNavComputer.ts` non relu |
| M7. Autre version sans AP | **tient**, incomplet | 0.7.0 et Nez : `autopilot_available = 0`. Oubli : « Rays Daher TBM 960 CFD » a l'AP **sans** `ai.cfg` à lui (PID par défaut). Ne pas essayer avec |

Autre oubli, sans preuve : une molette de compensateur matérielle affectée dans les commandes écraserait le compensateur de l'AP (montée et descente seulement).

## Corrections

| Correction | Verdict | Remarque |
|---|---|---|
| Palonnier à 0 (réglage du joueur) | **tient**, en premier | Bouger les palonniers à fond puis lâcher avant de regarder : un axe n'envoie sa valeur que lorsqu'il bouge |
| `aileron_effectiveness` vers `[FLIGHT_TUNING]` (sources) | **tient** | La doc le range là (l. 623 et 654 de la copie locale) ; la copie installée aussi. Ne change rien par rapport à ce qui est installé. Journal de compilation non retrouvé |
| `max_bank_velocity = 6, 6`, `max_bank_acceleration = 4` | **sans risque**, effet non vérifiable | N'agit que sur l'AP |
| `use_no_default_*` = 1, `default_*_mode` = 0 | **sans risque**, ne répare rien | Valeurs conformes à la doc (0 = aucun mode) |
| `yaw_damper_rudder_gain = 0` | **acceptable, avec une réserve non dite** | Le gain multiplie l'ordre : à 0 l'amortisseur est sans doute **inerte** (`COMPTE_RENDU.md` l. 60). C'est l'état d'avant la copie 5, donc pas de ressenti nouveau, mais YD devient décoratif. À dire à l'utilisateur. Le même effet s'essaie en vol en coupant YD |
| `ai.cfg` conseillé | **ne tient pas en l'état** (prématuré) | Fichier complet, seules les 2 lignes PID changent. N'agit pas sur le pilotage à la main. Voir ci-dessous |
| Secours calme | **ne tient pas** tant que le palonnier n'est pas vérifié | I roulis 0,1 |
| Secours vif | **non vérifiable** | |
| `90_commun.js`, FMS aussi en vol | **tient avec réserve** | Demande de reconstruire les greffons. Change aussi un vol sauvegardé sur VOR/ILS sans NAV/APR engagé. Seulement si l'essai montre NAV1 |
| ALT SEL arrondie à 100 ft | **tient**, confort | RPN correct ; passer par `comportements/genere.py` |

**Les deux enquêtes se contredisent sur un point.** Pour contrer le palonnier, `v4` demande environ 0,143 d'aileron (modes.md). La doc donne `roll_pid_max_I_accumulation = 1` par défaut. **Si** cette limite borne la somme intégrée, la part I vaut au plus 0,5 avec la copie 5, 0,2 avec le conseillé et 0,1 avec le secours calme (insuffisant). Unité non documentée : hypothèse, mais raison de garder I = 0,5 en roulis tant que rien n'est enregistré. Les bornes à 100, elles, sont sans effet contraire.

Signes et unités : aucune correction n'inverse de signe. Aucune ne touche gouvernes, inerties, élasticités ou compensateur : le pilotage à la main reste celui de la copie 5 (sauf YD, ci-dessus).

## Ordre d'application

1. Aucun fichier : essai ci-dessous sur la copie 5 telle quelle, palonnier compris.
2. À la prochaine compilation (sur le « go » de l'utilisateur) : `aileron_effectiveness`.
3. Avec elle, sans risque : roulis 6 et 4, lignes `use_no_default`.
4. `yaw_damper_rudder_gain = 0` si l'essai accuse YD, ou si l'utilisateur accepte un YD sans effet.
5. `ai.cfg` : seulement après un enregistrement, palonnier à 0, avec un mode actif mais mal suivi. Changer un axe à la fois.
6. `90_commun.js` si la source était NAV1. ALT SEL à volonté.

Si l'essai montre « AP absent », aucune des corrections ci-dessus n'est la bonne : revoir la touche AP et l'interrupteur AP/TRIMS.

## Essai en jeu (10 minutes)

Appareil « Rays TBM 960 Cockpit Sons 930 ». Vol libre, 8 000 ft, 160 kt, plan de vol chargé. Une photo du haut du PFD à chaque étape. Si l'enregistreur `EnregistreurVol.exe` tourne, il note palonnier, direction, roulis, tangage et compensateur (pas les modes).

1. **1 min.** Bouger les palonniers à fond, lâcher. Vue extérieure : la direction est-elle droite ? La bille est-elle au centre ? Sinon le noter, recalibrer, continuer.
2. **1 min.** AP/TRIMS sur ON. À la main, ailes à plat, lâcher le manche 20 s : l'avion part-il seul d'un côté ?
3. **1 min.** AP. Vérifier **AP** et **YD** en vert au milieu du bandeau du PFD. Pas d'AP : arrêter là, noter la position d'AP/TRIMS.
4. **2 min.** HDG, cap à 90° à droite. Noter : HDG vert ? Les barres du directeur de vol penchent-elles à droite ? L'avion les suit-il en 10 s ?
5. **1 min.** Seulement s'il ne suit pas : couper **YD** seul, 30 s. Regarder la direction et la bille.
6. **2 min.** Ailes à plat. Tourner ALT SEL 2 000 ft plus haut, VS +1 000 : VS vert, barres qui montent, avion à +1 000 en 15 s ? Puis FLC.
7. **2 min.** CDI sur FMS (magenta), NAV : mode vert ou blanc ? Puis ALT SEL plus bas, VNV : noter ce qui s'arme (une descente complète ne tient pas dans les 10 minutes).

| Ce qu'on voit | Conclusion |
|---|---|
| Pas de mode vert, ou barres immobiles | **Mode pas actif** : G3000, touches, source, ALT SEL |
| Mode vert, pas de « AP » | **AP pas engagé** : AP/TRIMS, circuit, `AUTO_PILOTE` |
| AP et mode verts, barres qui commandent, avion ailleurs | **L'avion n'obéit pas** : palonnier, YD (étape 5), puis PID |
| Route bonne ailes à plat, vertical perdu seulement en virage fort | Le roulis emportait le vertical |

## Incertain

- L'essai du 26/12 : mode vert ou non, AP ou non, position du palonnier, version volée, départ au sol ou en l'air.
- Unité et signe de l'ordre d'amortisseur ; unités des bornes et de la limite d'intégrale.
- Effet réel de `max_bank_velocity` sur l'ordre donné par le G3000.
- Code public lu : branche `main`, peut différer du jeu.

## Sources

- https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/systems.cfg/
- https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/ai.cfg/
- https://microsoft.github.io/msfs-avionics-mirror/2024/docs/avionics/g3000/features/autopilot
- https://raw.githubusercontent.com/microsoft/msfs-avionics-mirror/main/src/sdk/autopilot/AutopilotDriver.ts
- https://raw.githubusercontent.com/microsoft/msfs-avionics-mirror/main/src/garminsdk/autopilot/GarminAutopilot.ts
- https://raw.githubusercontent.com/microsoft/msfs-avionics-mirror/main/src/workingtitle-instruments-g3000/html_ui/MFD/WTG3000MfdInstrument.tsx
- https://devsupport.flightsimulator.com/t/17844
