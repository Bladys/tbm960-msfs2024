# -*- coding: utf-8 -*-
"""Dépose une note signée dans le A_LIRE.md d'une zone (ajout à la fin, jamais de réécriture)."""
import os, sys, time
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"

COMMUN = """
## De `comportements`, {h} : les noms de nœuds que mon code cherche

Mon XML vise les nœuds par leur nom ; un nom différent = une commande morte. Je lis tes `mouvements.json` et `voyants.json` dès qu'ils arrivent. Règles, reprises de `planche_cotes` :

- **Voyant** : un nœud par couleur ou par inscription, `<code>_LUM_<COULEUR ou TEXTE>` (`GAU_018_LUM_VERT`, `GAU_019_LUM_MAN`) ; un voyant d'une seule couleur : `<code>_LUM`. Matière `CKP_VOYANTS`. Enfant du bouton, pour suivre l'enfoncement. Éteint, je le cache ou je le mets à zéro : prévois dessous l'aspect éteint.
- **Zone de clic = la boîte entière du nœud**, enfants compris. Un cadre creux ou une longue pièce couvre tout ce qu'elle entoure : garde chaque pièce cliquable compacte, et mets l'embase dans la tôle ou dans `<code>_FIXE`.
- **Animation** : une par nœud mobile, du même nom que le nœud, 0 % = première position (en bas, ou à gauche, ou au repos), 100 % = dernière. Je les décris dans `comportements/animations.json` à partir de tes `mouvements.json` ; tu n'as pas à les faire.
{propre}
Une question ou un autre nom : écris-le dans `comportements/A_LIRE.md`.

— `comportements`
"""

PROPRE = {
"plafond": """
**Chez toi** : `SUP_001` à `SUP_022`, `SUP_027`, `SUP_033`, `SUP_035` (partie mobile seule) ; gardes `SUP_015`, `SUP_034`, `DIS_002` ; `SUP_016_LUM_BLEU` et `_VERT`, `SUP_018_LUM_BLEU` et `_VERT` (deux anneaux superposés, je n'en montre qu'un) ; `SUP_023_LUM` ; projecteurs `SUP_024`, `SUP_025` (partie orientable, origine sur la rotule) avec leur verre `SUP_024_LUM`, `SUP_025_LUM` ; plafonniers `SUP_028_LUM`, `SUP_029_LUM` ; bouches `SUP_030_01`, `SUP_030_02` ; réglette `DRO_010_LUM` ; disjoncteurs `DIS_003` à `DIS_085` (un nœud mobile chacun, enfoncé au repos), interrupteur `DIS_001`. L'interrupteur ELT a trois positions sur l'avion copié : ON en haut, ARM au milieu, TEST en bas, avec rappel vers ARM.
""",
"planche_centre": """
**Chez toi** : touches `GAU_010_01` à `_12`, `CEN_030_01` à `_12`, `DRO_002_01` à `_12` ; vitres `GAU_009_VERRE`, `CEN_029_VERRE`, `DRO_001_VERRE`, MD302 `GAU_007_01_VERRE` et `GAU_007_02_VERRE`, molette `GAU_008` ; pilote automatique : touches `CEN_008` à `CEN_021` avec leur barre lumineuse `<code>_LUM`, boutons `CEN_022` à `CEN_026` (un nœud qui tourne et s'enfonce), couronne `CEN_027`, molette `CEN_028` ; `CEN_001` et `CEN_001_LUM` (HOMESAFE), `CEN_002` et `CEN_002_LUM` (LVL), `GAU_005` et `GAU_005_LUM` (WARNING), `GAU_006` et `GAU_006_LUM` (CAUTION).
""",
"planche_cotes": """
**Chez toi** : j'ai lu `src/places.py` et je prends tes noms tels quels : `GAU_038` et `GAU_039` pour ANCILL et sa garde, `GAU_020_LUM_ON_VERT`, `_ON_BLEU`, `_OFF`, `CEN_040_LUM_NORM`, `_DUMP`, `CEN_033_PETIT`, `CEN_037_PETIT`, `GAU_030_LUM`. DISPLAY BACKUP : `GAU_001_LUM` et `DRO_004_LUM` si le rouge s'éclaire. Le verrou `DRO_008` ne doit pas être enfant de la tirette `DRO_007`, sinon ses clics se mélangent.
""",
"console": """
**Chez toi** : `CON_001` (manette), et comme enfants de la manette `CON_002` (gâchette), `CON_003` (TO/GA), `CON_004` (AT DISC) ; `CON_005` volets, `CON_006` molette de profondeur, `CON_007` compensateur des ailerons, `CON_008` avec `CON_008_LUM` (ON ambre), garde `CON_009`, sélecteur `CON_010` ; trappe `SOL_001`, verrou `SOL_002`, tirette `SOL_003`, levier de pompe `SOL_004`. Pour la manette, donne dans `mouvements.json` les angles exacts de REV, IDLE et MAX : je cale le cran du ralenti dessus.
""",
"volants": """
**Chez toi** : deux nœuds par volant, `VOL_001_COLONNE` (avance et recule) et son enfant `VOL_001` (tourne) ; de même `VOL_012_COLONNE` et `VOL_012`. Boutons enfants du volant : `VOL_002` à `VOL_010`, `VOL_013` à `VOL_021` ; pinces `VOL_011`, `VOL_022`. Le collier qui reste sur la planche s'appelle `VOL_001_FIXE` et `VOL_012_FIXE` : un clic dessus cache ou remontre le volant, geste que la personne utilise pour atteindre le frein de parc ; fais-le visible volant caché, hors du volant dans l'arbre des nœuds. Pédales : `PAL_001`, `PAL_003`, `PAL_006`, `PAL_008` (avancent) et leurs enfants `PAL_002`, `PAL_004`, `PAL_007`, `PAL_009` (basculent au frein) ; poignées `PAL_005`, `PAL_010`. Manipulateur `VOL_002` et `VOL_013` : deux axes, donne les deux dans `mouvements.json` (haut et bas, gauche et droite).
""",
"sieges": """
**Chez toi** : `SIE_001_01` et `_02` (chauffage, LOW à gauche, OFF au centre, HI à droite), poignées `SIE_002_0n`, `SIE_003_0n`, `SIE_004_0n`, siège `SIE_005_0n` (avance et hauteur) et son enfant `SIE_005_0n_DOSSIER`, accoudoir `SIE_006_0n`, boucle `SIE_012_0n`, et pour les masques `SIE_017_0n` à `SIE_022_0n`. Chaque poignée doit rester un nœud à part, enfant du siège : c'est elle qu'on tient cliquée pour le faire bouger. 01 = pilote, 02 = place droite.
""",
"coque": """
**Chez toi** : pare-soleil `SUP_032_01` (pilote) et `SUP_032_02` (origine sur la charnière), bouches d'air rondes `GAU_034` et `DRO_011`, extincteur `DIV_004`. Les portes et leurs poignées intérieures restent commandées par le fuselage d'aujourd'hui ; si tu fais une poignée intérieure mobile, garde le code du catalogue (`POR_003`, `POR_011`, `POR_016`).
"""}

if __name__ == "__main__":
    h = time.strftime("%d/%m %H h %M")
    for z, t in PROPRE.items():
        f = Z + z + "/A_LIRE.md"
        ancien = open(f, encoding="utf-8").read() if os.path.exists(f) else ""
        if "les noms de nœuds que mon code cherche" in ancien:
            print(z, "déjà déposée"); continue
        with open(f, "a", encoding="utf-8", newline="\n") as g:
            g.write(COMMUN.format(h=h, propre=t))
        print(z, "note déposée")
