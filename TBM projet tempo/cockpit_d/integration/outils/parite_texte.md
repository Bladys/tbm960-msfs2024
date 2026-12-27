# Parité : l'ancien poste (0.7.0) et le nouveau

Écrit par `outils/parite.py` le {{DATE}}, à partir des deux fichiers XML. Ne pas corriger ce fichier : corriger `outils/parite_texte.md` ou `outils/parite_relu.json`, puis relancer.

**Bilan : {{BILAN}}.**

« À l'identique » veut dire : même code, une fois mis à part les noms des nœuds, les sons, les bulles d'aide et les pourcentages d'animation. Tout est comparé hors du jeu ; aucun clic n'a été essayé dans le simulateur.

## 1. Les composants

{{TABLE}}

## 2. Les alarmes

{{ALARMES}} Chaque alarme est un nombre ajouté à `TBM960_ROUGES` ou à `TBM960_AMBRES`.

### Rouges, `TBM960_ROUGES`

| Valeur | Condition |
|---|---|
| 1 | décrochage en vol |
| 2 | vitesse supérieure à 268 kt |
| 4 | train non sorti sous 800 ft |
| 8 | frein de parc serré au sol, couple supérieur à 30 % |
| 16 | freins appuyés de plus de 15 % au sol, couple supérieur à 50 % et vitesse supérieure à 25 kt |
| 32 | moteur éteint en vol |
| 64 | couple supérieur à 118 %, ou plus de 20 s au-dessus de 103 % |
| 128, 256, 512 | ITT ; tours d'hélice ; pression d'huile |
| 1024 | train en mouvement depuis plus de 15 s |
| 2048 | porte ou issue ouverte |
| 4096 | sélecteur de carburant fermé |
| 8192 | frein de parc serré |
| 16384, 32768 | Ng ; température d'huile |
| 65536 | pression de carburant inférieure à 10 psi |
| 131072 | filtre à carburant |

### Ambres, `TBM960_AMBRES`

| Valeur | Condition |
|---|---|
| 1 | train non sorti à 800 ft ou plus |
| 2 | volets sortis trop vite (124 kt en LDG, 180 kt en TO) |
| 4 | volets mal réglés au décollage |
| 8 | un réservoir à 9 gallons ou moins |
| 16, 32 | génératrice ; batterie coupée |
| 64 | coffre avant ouvert |
| 128, 256 | pompe électrique en marche ; allumage en marche |
| 512, 1024, 2048, 4096 | protection du moteur ; limaille ; drapeau en désaccord ; dépassement |
| 8192, 16384, 32768, 65536, 131072 | ITT ; Ng ; hélice ; pression d'huile ; température d'huile |
| 262144 | barre principale sous 26 V |
| 524288 | plus de 15 gallons d'écart entre les réservoirs |
| 1048576 | couple supérieur à 103 % |
| 2097152 | train sorti au-dessus de 180 kt |
| 4194304 | FADEC dégradé, manette hors du ralenti |
| 8388608 | trappe de la prise de parc ouverte |
| 16777216 | compensateurs hors de la plage de décollage |
| 33554432 | filtre à carburant |
| 67108864 | démarreur ou batterie usés |

### Klaxon de train et boutons

- `TBM960_ALARME_TRAIN` : inchangé. Train non sorti, et soit sous 800 ft, soit l'ambre 1 pas encore acquitté. `sound.xml` le joue comme avant.
- Les deux boutons acquittent comme avant. Le rouge clignote, l'ambre est fixe.
- **Changement à connaître** : quand le G3000 répond, les deux voyants suivent **sa** liste d'alarmes. S'il ne répond plus depuis environ une seconde, ils reviennent au calcul ci-dessus.
- En plus de la 0.7.0 : 5 rouges et 14 ambres (`ALARMES_B`) pour la pressurisation, l'oxygène, le givrage, HOMESAFE et la pompe à vide.

## 3. Ce que l'ancien écran simple savait faire

| Fonction | Où elle est maintenant |
|---|---|
| Calage de l'altimètre : un cran, STD et retour | molettes `BARO_1` et `BARO_2` et G3000 |
| Liste de contrôle, avec clic pour le séparateur inertiel et le réchauffage pitot | liste de contrôle du G3000 (`TBM960_Checklist.xml`) ; les deux commandes sont de vrais boutons du poste (`AUTO_GIVRE`) |
| Moteur, carburant, alarmes | pages moteur et liste d'alarmes du G3000 |

## 4. Ce qui est ailleurs et ne change pas

| Fonction | Fichier | État dans la copie |
|---|---|---|
| Vues 29 à 35, dont la tablette | `common/config/cameras.cfg` | œil du pilote inchangé ; vues recadrées sur le nouveau volume ; 36 à 38 ajoutées après la tablette |
| Efforts dans les commandes, freins, tenue au sol | `TBM960_HELICE.xml` | identique |
| Usure, FADEC, réglages de la tablette | `TBM960_HELICE.xml`, tablette | identique ; variables vérifiées ci-dessous |
| Klaxon et sons du moteur | `sound.xml` | identique ; les sons du G3000 sont ajoutés entre repères |

Variables que l'ancien poste écrivait et que d'autres fichiers lisent :

| Variable | Lue par | Toujours écrite |
|---|---|---|
{{PARTAGEES}}

Variables que l'ancien poste écrivait et que le nouveau n'écrit plus : {{PERDUES}}.

## 5. Ce qui manque

{{MANQUE}}
