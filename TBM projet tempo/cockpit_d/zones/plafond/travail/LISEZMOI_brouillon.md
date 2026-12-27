# Zone `plafond` : panneau supérieur, plafond du poste, disjoncteurs

Déposé le @DATE@. Une seule matière à nous (`CKP_PLAFOND`, trois cartes 4096), plus les matières communes `CKP_GRAVURES`, `CKP_VOYANTS`, `CKP_VERRE`.

## Ce qui est fait

- **Panneau supérieur** (`SUP_001` à `SUP_023`, fonds noirs `SUP_FONDS` derrière les basculeurs et les poussoirs) : tôle bombée, six cadres et leurs titres, TEST, EXT LIGHTS, INT LIGHTS, ELECTRIC POWER avec la barre de coupure à bagues orange qui pivote, ENGINE / FUEL avec ENGINE MODE sous sa garde rouge, IGNITION, AUX BP, FUEL SEL, SHIFT, STARTER, AP / TRIMS, balise ELT.
- **Plafond du poste** : projecteurs de secours orientables (`SUP_024`, `SUP_025`), haut-parleur (`SUP_026`), molette PANEL EMER et son étiquette (`SUP_027`), plafonniers (`SUP_028`, `SUP_029`), bouches d'air orientables (`SUP_030_01`, `SUP_030_02`), PASSENGER OXYGEN sous sa garde (`SUP_033`, `SUP_034`), OXYGEN (`SUP_035`), deux ouvertures noires.
- **Disjoncteurs** (`DIS_001` à `DIS_085`) : 83 places, 78 têtes, ampérages, noms, barres de bus, filets, collerettes, ESS BUS TIE sous sa garde rouge, réglette lumineuse (`DRO_010`). Une seule tête, copiée.
- **Ciel commun** : les creux, la molette, les projecteurs et le haut-parleur portent la teinte (sRVB 205, 193, 173), la rugosité (0,58) et le grain (carreau CIEL de 64 mm, force 0,8) du plafond de la cabine, cuits dans mes cartes (`src/ciel.py`). `coque` peut prendre la même finition pour `COQ_PLAFOND`.
- Pas de compas : le TBM 960 n'en a pas (`faits_cotes.md`, `faits_commandes.md`).

## Pour brancher les commandes

- La forme livrée est l'avion au parc : la position du parc vaut 0 dans `mouvements.json`, les autres se comptent depuis elle.
- **Barre de coupure** : baissée, elle pousse SOURCE et GENERATOR sur OFF. Baisser la barre sans ramener les deux leviers les ferait se traverser.
- **ESS BUS TIE** sur EMER et **ENGINE MODE** : seulement garde ouverte. Les deux gardes ferment sur la position de vol.
- La garde de PASSENGER OXYGEN s'ouvre vers l'arrière, de 80°.
- Les anneaux des poussoirs `SUP_016` et `SUP_018` ont deux couleurs : montrer une seule des deux à la fois. `voyants.json` dit ce qui allume chaque lampe.

## Supposé, faute de photo lisible [E]

| Quoi | Valeur retenue |
|---|---|
| Ampérages illisibles | ESS BUS 1 : 10 ; LDG GEAR : 35 (25 possible) ; SATCOM HEATER : 3 ; RH LDG LIGHT : 3 ; PULSE SYST : 3 |
| Places STORM et ADF | bouchées : cercle gravé, pas de tête (`DIS_044`, `DIS_076`) |
| Places sans nom | `DIS_036`, `DIS_037`, `DIS_081` : tôle nue |
| Garde de PASSENGER OXYGEN | matière transparente, charnière, angle d'ouverture, forme dessous |
| Lampes des projecteurs de secours | la forme de la boule : aucune photo ne les montre de près |
| Deux ouvertures noires du plafond | leur rôle est inconnu |
| Points blancs d'ESS BUS TIE, seconde vis de la tôle du haut | le quatrième point et la vis cachée par symétrie |

## Écarts connus

- Places du panneau supérieur relevées sur trois photos : 2 à 3 mm près. Bande haute des disjoncteurs : 0,8 mm près. Garde d'ESS BUS TIE : 3 mm près, les deux photos ne s'accordent pas mieux.
- Les parois des creux sont 1 mm en retrait du trou de la garniture (0,6 mm pour la molette) : leur collerette cache le bord. Les trous à percer sont dans `ouvertures.json`.
- `DIS_001` à `DIS_008` (bande haute) sont cachés par la garniture à un copilote assis droit (calcul avec l'œil à x −11,4 ; y 25,2 ; a −135). Je n'ai pas de photo prise de cette place pour dire si c'est pareil sur le vrai avion.
- Le dos des creux du plafond n'est pas modelé : la garniture de `coque` le cache.
@ECARTS@

## Contrôles

@CONTROLES@
