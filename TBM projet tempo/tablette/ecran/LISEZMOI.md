# Écran de la tablette Raystudio (TBM 960)

Trois fichiers à copier dans le paquet, et rien d'autre : `TBM960_Tablette.html`, `TBM960_Tablette.css`, `TBM960_Tablette.js`,
vers `html_ui/Pages/VCockpit/Instruments/Rays/TBM960/Tablette/`. Les polices sont celles du dossier voisin `Ecran` (SourceSansPro-SemiBold.ttf et -Bold.ttf).

panel.cfg : `size_mm = 1464,984`, `pixel_size = 1464,984`, `texture = <nom de la vitre>`,
`htmlgauge00 = Rays/TBM960/Tablette/TBM960_Tablette.html, 0, 0, 1464, 984`

## Réassembler
`TBM960_Tablette.js` est fabriqué : modifier `source/1_base.js` à `source/4_instrument.js`, puis, depuis ce dossier :
`"../../venv/Scripts/python.exe" -X utf8 outils/construire.py`
Le HTML et le CSS s'écrivent à la main, sans accent ni règle CSS récente.
`outils/extrait_manuel.py` relit les tableaux du manuel, `outils/vue_dessus.py` refait la silhouette depuis le modèle 3D.

## Essayer hors du jeu
`"../../../venv/Scripts/python.exe" -X utf8 serveur.py 8964` depuis `essai/`, puis http://127.0.0.1:8964/?page=1&cas=parking
- `page` 1 à 8 ; `cas` parking, neuf, ouvert, demarrage, vol, roulage, attente, panne ; `unites` 0 à 7 ; `avance` secondes ; `fige=1` ; `appui=nom,nom`.
- Dans la console : `CONTROLE.tout()` (textes et contrastes), `await CONTROLE.messages()`, `CONTROLE.comparer("parking", "tout")` (écritures attendues).
- `node essai/verifie_perfs.js` compare les performances aux tableaux du manuel.
- `essai/profil_edge` ne sert qu'aux captures ; à ne pas copier dans le paquet.

## Variables écrites
Préfixe `L:1:TBM960_`, unité `number` : `TAB_VISIBLE` 0 · `TAB_ALLUMEE` 0/1 · `TAB_LUM` 10 à 100 · `TAB_PAGE` 1 à 8 · `TAB_UNITES` 0 à 7 · `U_ACTIF` 0/1 · `U_VITESSE` 1, 5, 20, 100 ·
`ENTRETIEN_ORDRE` 1 à 13 ou 99 (0 si aucune réponse en 5 s) · `ENTRETIEN_REPONSE` 0 · `GPU_DEMANDE` et `GPU_BRANCHER` 0/1 · `CAPOT_GAUCHE_OUVERT` `CAPOT_DROIT_OUVERT` `TRAPPE_OXYGENE_OUVERTE` 0/1.
Simulateur : `INTERACTIVE POINT GOAL:0` cabine, `:1` pilote, `:2` coffre avant, `:3` issue (`percent`, 0/100) · `COVER ON:0` (`bool`) · `PAYLOAD STATION WEIGHT:1` à `:8` (`pounds`).

Départ à prévoir dans `[LocalVars_EX1]` : `TAB_VISIBLE` 1, `TAB_ALLUMEE` 1, `TAB_LUM` 70. Sans cela l'écran reste noir jusqu'au premier appui.
Cales : le modèle 3D envoie en plus `K:2:COVER_SET`, qui d'après la documentation n'agit que pendant la visite avant vol ; la tablette n'écrit que `COVER ON:0`.

`TAB_UNITES` n'est pas au contrat : somme de 1 (kg), 2 (litres), 4 (mètres). À garder d'un vol à l'autre, défaut 0.

## Variables lues
Les 86 du contrat (sections A à G), plus `TAB_UNITES`, et dans le modèle : `HORS_DRAPEAU`, `GPU_DEMANDE` `GPU_APPROCHE` `GPU_CABLE` `GPU_SORTIE`, `CAPOT_GAUCHE_OUVERT` `CAPOT_DROIT_OUVERT` `CAPOT_GAUCHE_POSITION` `CAPOT_DROIT_POSITION`,
`TRAPPE_OXYGENE_OUVERTE` `TRAPPE_OXYGENE_POSITION`, `L:1:Anim_Oil_Cap_Position_Progression`.
Simulateur : `SIM ON GROUND`, `GROUND VELOCITY`, `GENERAL ENG COMBUSTION:1`, `PROP RPM:1`, `E:ZULU TIME`, `FUELSYSTEM TANK QUANTITY:1` et `:2`, `ENG FUEL FLOW GPH:1`, `TOTAL WEIGHT`, `PAYLOAD STATION WEIGHT:1` à `:8`,
`INTERACTIVE POINT OPEN EX1:0` à `:4`, `INTERACTIVE POINT GOAL:0` à `:3`, `COVER ON:0`, `EXTERNAL POWER ON:1`, `BRAKE PARKING POSITION`, `FLAPS HANDLE INDEX`, `TRAILING EDGE FLAPS LEFT ANGLE`,
`GEAR CENTER POSITION` `GEAR LEFT POSITION` `GEAR RIGHT POSITION`, `PRESSURE ALTITUDE`, `AMBIENT TEMPERATURE`, `AMBIENT WIND VELOCITY`, `AMBIENT WIND DIRECTION`, `PLANE HEADING DEGREES TRUE`, `ENG ANTI ICE:1`.
