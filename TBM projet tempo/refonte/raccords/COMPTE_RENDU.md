# Raccords d'assemblage : compte rendu (25/12/2026)

Rien n'a été compilé ni installé. `T/avion`, le jeu et le Blender ouvert n'ont pas été touchés. Les originaux des fichiers modifiés sont dans `raccords/avant/`.

## 1. État en une minute
- L'assemblage se lance avec `refonte/outils/assemblage.sh` (39 étapes, mode d'emploi dans `INTEGRATION.md`).
- Les étapes sans Blender marchent sur les modèles actuels.
- **Aucune étape Blender n'a pu être essayée** : mes exports ont attendu dans la file du PC de 7 h 39 à 9 h 42, puis l'étape 2.3 de 10 h 31 à 10 h 47, sans démarrer ; je les ai retirés.
- L'étape 4 (groupe de parc Guinault) refuse : il lui manque `atelier/gb23/assemble.sh`, à écrire par l'équipe du Guinault.

## 1 bis. Contrôle indépendant du 25/12, 10 h : six défauts, tous vrais, tous corrigés

| défaut trouvé | correction | essai |
|---|---|---|
| 1. Étiquettes du fuselage jamais dessinées | `dessiner_fus.py` lancé en 1.1 et en 1.5 ; 1.5 s'arrête si une étiquette construite n'a pas de dessin | 143 dessins faits. 13 modules réels : 120 étiquettes demandées, toutes placées. Planche vide du contrôleur, étiquette inconnue, ancien module de porte pilote : refusés |
| 2. Étiquettes du train avant jamais dessinées | `dessiner_train.py` lancé en tête de 2.3 | 6 dessins faits. Cuisson : voir « Non essayé » |
| 3. Version stable atteinte par un chemin relatif | le programme suit les liens et compare les dossiers eux-mêmes ; il refuse aussi tout ce qui est hors de `refonte`, un `base=` dans la version stable, et un projet dont un dossier est un lien. `pose_livraison.py` refuse aussi | six écritures du même dossier, `base=`, un dossier hors de `refonte`, un lien : refusés. Quatre chemins permis : acceptés |
| 4. Planches gardées à tort en 1.4 | sans `reprend`, tout est recuit. Avec, une planche n'est gardée que si la définition, `fus1.blend` et les scripts n'ont pas changé. Un dossier ne mélange plus deux définitions | essayé avec un faux Blender : relance simple, reprise, planche manquante, `fus1.blend` plus récent, erreur Python, code d'erreur. Le cas « autre définition avec `reprend` » passait encore à tort au premier essai ; corrigé et rejoué |
| 5. Comportement nouveau jeté à la pose | 2.7 et 2.9 prennent les comportements de la source, puis remettent les ressorts et les retouches ; un comportement changé arrête la preuve jusqu'à `admis=` | sources d'aujourd'hui : `.xml` identiques à l'octet près. Composant ajouté : il arrive. Composant changé : arrêt, puis accepté avec `admis=`. Voir aussi `retouches.py` ci-dessous |
| 6. Plafond resté à 1 070 Mo | 1 100, et « A VOIR » au-dessus de 1 065 | 5.3 : 811,8 Mo sur mon projet d'essai ; seuils vérifiés |

Cinq défauts de la même famille, trouvés en corrigeant :
- **`retouches.py` (hélice, capot, moteur)** jetait encore une amélioration de la source quand « fige » passait après elle, ce que fait l'étape 0.2 dans l'ordre normal. Reproduit, puis corrigé : « fige » garde la base du dernier export et annonce ce que la source apportera. Quatorze contrôles sur une copie du `.xml` de l'hélice, tous bons. La vraie garde n'attend aucun changement aujourd'hui.
- **Ventre provisoire du train avant.** `exporter_train.py` ne le retire que si `TBM960_FUSELAGE.blend` est à côté du train ; dans mon dossier de fabrication il n'y était pas. Le ventre aurait doublé la peau du fuselage, et la preuve ne l'aurait pas vu. Le vrai export d'essai de l'équipe (`essais/train_avant`, 8 h 48) a justement ce défaut aux cinq niveaux. L'étape 2.6 met maintenant ce fichier en place, et 2.6 comme 2.7 refusent un train qui garde ce ventre. La détection est essayée sur cet export et sur le modèle actuel ; l'export corrigé ne l'est pas.
- **2.1 (moteur)** gardait elle aussi des planches sans `reprend`. Elle passe maintenant `depuis=etiquettes`. Essayé sur la première étape seulement.
- **`reprend`** gardait les étapes suivantes après qu'une étape d'avant avait été refaite. Elles deviennent périmées (18 cas vérifiés).
- **Ailes et cales** : une étiquette sans dessin passait en silence en 3.2 et 3.6. L'étape s'arrête. Les dessins sont refaits d'abord ; je les ai comparés à ceux en service : identiques.

## 2. Ce qui est fait

| sujet | fait | essai |
|---|---|---|
| Grain des matières | `paquet.py` appelle `grain_force.pose` après `plein_format`, avant `ressorts` et les modèles du jeu, puis vérifie les modèles et le paquet | 7 modèles dont la force avait été effacée : 20 matières remises, 0 au second passage. Avec les quatre modèles coupés : 8 remises, second passage sans effet |
| `vernis.py` | appelé nulle part ; l'étape 0.1 refuse s'il l'est un jour | recherche dans les sources |
| Fiches `.png.xml` | `fiches_textures.py` protège les exporteurs du train avant, du moteur, de l'hélice et de l'atelier, même si l'export s'arrête sur une erreur | faux exportateur qui réécrit tout : 107 fiches identiques après, avec et sans erreur. **Avec le vrai export : non essayé** |
| Tablette | règle `TABLETTE_ECRAN_LUEUR` après `TABLETTE_ECRAN_VISIBLE`, dans le `.xml` et dans la source | source et fichier identiques, second passage « déjà fait ». Non vu en jeu |
| `verifier_integration.py` | les 9 extraits sont repris de la version stable et complétés pour les quatre modules (`extraits_integration.py`) | va jusqu'au bout : « tout est conforme », copie de travail comprise |
| Cockpit | `raccords/POUR_LE_COCKPIT.md` | la fonction `regles()` de `lampes.py` jouée en mémoire : juste avec `TBM960_COPIE=final`, s'arrête sans |

Deux corrections en plus, dans la copie de travail :
- **`exporter.py` (hélice)** réécrivait tous les `.gltf` du dossier ; il ne touche plus que l'hélice.
- **`champ_peaux.py`** s'arrêtait sur le fuselage coupé en quatre quand les deux câbles de porte partagent la même liste de triangles. Sans cela, `paquet.py` échouait à l'assemblage.

## 3. Ce qui se perdait après un nouvel export

| programme | constat | ce qui le remet |
|---|---|---|
| retouches uniques des `.xml` | seule l'hélice perdait quelque chose : `HELICE_REGIME` et 9 composants `SYS_*` (écrits par `T/systemes/assemble.py`). Capot, moteur, ailes, cales : le générateur écrit déjà les mêmes comportements | `retouches.py` : garde, repose, refuse en cas de conflit ; `paquet.py` échoue s'il en manque |
| trains | `ressorts.py`, appelé par `paquet.py`, remet ses réglages à l'octet près | rien à faire |
| `allonger_trappes.py` | sans effet si la longueur est bonne ; la nouvelle source du train avant modèle déjà la pleine longueur (lu, non essayé sur un export) | 2.6 et 6.1 |
| `lisse_metal.py` | n'était appelé nulle part automatiquement | 3.4 et 6.1 |
| `T/allege` | n'agit pas dans `refonte` : aucun modèle allégé n'y est rangé. Les modèles actuels de l'hélice et du moteur sont les versions allégées ; un nouvel export de l'**ancien** maître serait plus lourd. Les nouvelles chaînes retirent elles-mêmes les faces cachées | la preuve affiche toute hausse de plus de 10 % des triangles. Non essayé sur un export |

La preuve porte sur les comportements **recalculés sans Blender** par les mêmes sources que l'export, puis comparés aux `.xml` en service. L'outil est `outils/preuve_sans_perte.py` : identifiant, composants, nœuds, animations, matières, images, triangles. Avec un `.xml` d'hélice volontairement effacé, il échoue comme prévu.

Limite de la preuve : au niveau 3 et au-delà, un nœud disparu est seulement signalé « A VOIR », car une petite pièce lointaine peut être fondue dans sa voisine.

## 4. Essai de `assemblage.sh`
Deux copies complètes du projet : `raccords/essai/projet` (modèles actuels) et `raccords/essai/projet_pose` (on y pose des livraisons fabriquées à partir de modèles existants).

| étapes | résultat |
|---|---|
| 0.1, 0.2 | réussies |
| 1.9 pose des quatre modèles coupés (`decoupe/projet_futur`) | réussie : 0 échec, 29 points à voir (l'ancienne matière `CABINE` remplacée, plus de triangles) |
| 2.2, 2.7, 2.9, 3.3, 3.7 poses moteur, train avant, hélice, ailes, cales | réussies ; second passage sans perte. Contenu : les modèles existants, pas les modules finaux |
| 3.4, 3.5 | réussies |
| 4.1 | refuse, comme prévu |
| 5.1, 5.3 | réussies ; 797,8 Mo avec la livrée actuelle, sans les nouvelles planches ni le cockpit |
| 5.2 livrée | réussie en 78 minutes sur le PC chargé : 14 fichiers posés, second passage sans effet. Modèles actuels, donc sans la planche `FUSELAGE_MI`. Images non regardées une à une |
| programme corrigé, rejoué de 10 h 34 à 11 h : 0.1, 1.9, 2.2, 2.7, 2.9, 3.3, 3.4, 3.5, 3.7, 5.1, 5.3, 6.1 à 6.6, 6.8 | réussies, 0 échec. 3.4 a d'abord refusé, avec raison : ma livraison d'essai des ailes portait des comportements du 23/12 ; je l'ai refaite d'après la source d'aujourd'hui |
| 6.1 à 6.8, modèles actuels | réussies ; second passage de `paquet.py` sans aucun fichier changé |
| 6, fuselage coupé | réussies sauf 6.7, qui refuse avec raison : les planches de ce fuselage n'existent pas encore, j'avais mis des images d'essai à la place |
| arrêt au premier échec, `reprend`, `essai`, refus de la version stable (seul le chemin complet l'était au premier passage ; voir 1 bis), refus d'un moteur sans bilan vert | constatés |

**Non essayé** : 1.1 à 1.8, 2.1, 2.3 à 2.6, 2.8, 3.1, 3.2, 3.6 (tout ce qui lance Blender ou une cuisson). L'étape 2.3 a dessiné ses étiquettes, puis attendu Blender sans démarrer : sa cuisson, le chargement des étiquettes, la finition 1.6 et l'export du train sans son ventre provisoire restent non essayés. Les `paquet.py` et `assemblage.sh` modifiés n'ont pas été lancés sur `refonte/avion/projet`, seulement sur mes copies. `blf`, la fonction qui lance Blender dans ce programme, n'a tourné qu'avec un faux Blender : attente, erreurs et codes sont justes ; rien n'a été vu dans le jeu.

## 5. À savoir avant l'assemblage
1. Lancer `assemblage.sh 0` avant toute pose : c'est la copie de sûreté et la référence de la preuve.
2. `raccords/outils/exports_essai.sh train aile cales moteur helice` exporte les modèles actuels dans `raccords/essai/projet` : c'est l'essai qui manque. Comparer ensuite les fiches à `raccords/essai/fiches_avant.json` et les modèles à `raccords/essai/reference_model` avec `outils/preuve_sans_perte.py`. À défaut, commencer par la chaîne la plus courte qui lance Blender (3.6, les cales) pour vérifier `blf` et la protection des fiches avant les longues cuissons.
3. Zones sans compte rendu à 10 h 38 : porte_cabine, porte_pilote, escalier_coffre, train_avant, train_principal, helice_cales_tablette, sieges, cabine_parois (8 sur 16).
4. Le contrôle des étiquettes de 1.5 compte tout ce que les modules déclarent. Il peut refuser une étiquette sans pièce porteuse, que la finition aurait ignorée : la retirer alors du module.
5. Si une équipe a retiré exprès un nœud ou une animation, ou changé exprès un comportement, le donner dans `admis=`, à la pose et à l'étape 6.8.
6. Un export du train avant fait à la main doit avoir `TBM960_FUSELAGE.blend` à côté de `TBM960_TRAIN.blend`.
7. Dossiers d'essai, environ 5,5 Go en tout, à effacer par la personne ou le coordinateur quand tout est fini : `raccords/essai`. Ce sont de vraies copies, sans jonction.
