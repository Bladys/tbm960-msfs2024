# -*- coding: utf-8 -*-
"""Ecrit sortie/LISEZMOI.md a partir des derniers controles (controle.json, collisions_voisins.json, mouvements.json, gravures.json)."""
import json, os, time
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; S = Z + "sortie/"
lit = lambda n: json.load(open(S + n, encoding="utf-8")) if os.path.exists(S + n) else None
C, V, M, G = lit("controle.json"), lit("collisions_voisins.json"), lit("mouvements.json"), lit("gravures.json"); T = C["triangles_par_noeud"]; col = C.get("collisions", {})
n = lambda *a: sum(T.get(x, 0) for x in a); fr = lambda x: "{:,}".format(int(x)).replace(",", " ")
yo = [k for k in T if k.startswith("VOL_")]; pa = [k for k in T if k.startswith("PAL_")]; som = lambda d: sum(d.values()) if isinstance(d, dict) else d
import numpy as np
v = lambda x, n: (("%." + str(n) + "f") % x).replace(".", ",")
dens = float(np.median(list(C["densite_px_mm"].values()))); R = C["textures"]; note = open(Z + "travail/notes_lisezmoi.md", encoding="utf-8").read() if os.path.exists(Z + "travail/notes_lisezmoi.md") else ""
txt = f"""# Zone `volants` : les deux volants et les palonniers

Écrit le {time.strftime("%d/%m/%Y à %H h %M")}. Matière `CKP_VOLANTS`, plus les inscriptions dans `CKP_GRAVURES`.

## Ce qui est fait

- **Deux volants en miroir** : colonne, bague de guidage derrière la planche, collier, moyeu avec l'écusson TBM, deux cornes gainées de cuir à deux rangs de coutures. Les textes et l'écusson ne sont pas retournés à droite.
- **Commandes de chaque volant** : compensateurs électriques à quatre voies avec leur poussoir (`VOL_002`, `VOL_013`), AP / TRIM DISC rouge (`VOL_003`, `VOL_014`), CWS (`VOL_004`, `VOL_015`), alternat (`VOL_005`, `VOL_016`), COM 2 (`VOL_006`, `VOL_017`), CHECK (`VOL_007`, `VOL_018`), IDENT (`VOL_009`, `VOL_020`), TIMER (`VOL_010`, `VOL_021`), pince à cartes (`VOL_011`, `VOL_022`).
- **Palonniers des deux places** : quatre pédales striées, semelle haute qui bascule au frein, vérin et soufflet derrière, caisson central avec ses fentes à lèvres de caoutchouc, poignées de réglage dans les creux de la coque (`PAL_005`, `PAL_010`).

## Comptes

| | Triangles |
|---|---|
| Volants et leurs commandes | {fr(sum(T[k] for k in yo))} |
| Palonniers | {fr(sum(T[k] for k in pa))} |
| Total avec les inscriptions | **{fr(C["triangles"])}** (budget {fr(C["budget"])}) |

Forme haute : 1,9 million de triangles. Textures : trois cartes 4096 × 4096, {v(dens, 1)} px/mm en densité médiane, carte remplie à {100 * R["remplie"]:.0f} %.

## Contrôles passés

- Faces à plus de quatre côtés : {som(C["ngones"])} ; retournées : {som(C["sens_contraire"])} ; doubles : {som(C["doublons"])} ; nulles : {som(C["faces_nulles"])} ; fines (chanfreins longs et étroits) : {som(C["faces_fines"])}.
- Textures superposées : {v(100 * R["part"], 3)} % ; hors du carré : {len(R["hors_carre"])}.
- Mouvements : {len(M)}. Croisements entre les pièces de la zone pendant un mouvement : {len(col.get("en_mouvement", {}))}.
- Croisements avec les zones voisines (planche, console, coque, sièges au repos et tout en avant), butées combinées : {"non mesurés" if V is None else len({(e["piece"], e["avec"]) for e in V})}.
{note}
## Courses

| Mouvement | Course |
|---|---|
| Tangage | 132 mm tiré, 36 mm poussé (repos à 78,6 % de la course) |
| Roulis | 75° de chaque côté, libre partout dans la course du tangage |
| Palonniers | 16° en avant et en arrière |
| Frein au pied | 15° |

La poussée est de 36 mm et non 56 comme dans l'ancien poste : au-delà de 40 mm environ, volant tourné, le moyeu touche la commande de PARK BRAKE.

## Précision

- **Boutons des cornes** : placés d'après cinq photos des deux volants, à **1 mm près environ** (10 à 19 mm avant).
- **Têtes des cornes** : 0,5 mm d'écart en moyenne quadratique avec 1 047 points de contour relevés sur les photos.
- **Ouvertures dans la planche** : Ø 56 mm, centre (±12,55 ; 7,55 ; −114,25), mesuré sur trois photos.

## Choix faits faute de preuve [E]

- Angle de la pince à cartes (12°), débattement des compensateurs (±7°), mot PTT sur l'alternat, forme et angle (20°) de la poignée de réglage.
- L'arrière des pédales (vérin, soufflet, axe) ne se voit sur aucune photo : forme simple et plausible.
- Pas de repose-pieds : la photo du vrai avion montre la moquette nue.
- Pas construits : `VOL_008` et `VOL_019` (remplacés par CHECK sur cet avion), `VOL_023` (blocage des commandes, rangé en soute) et `VOL_024` (vibreur, caché : les volants tremblent, rien à voir).
- Les inscriptions des volants ne s'éclairent pas la nuit.

## Pour l'intégration

- `reperes_vr.json` : les six repères `HANDLING_Yoke_1_…`, `HANDLING_Yoke_2_…` et les deux enveloppes de collision pour la réalité virtuelle.
- `VOL_012` et les pédales jumelles sont de vraies mailles retournées qui reprennent les pixels de l'original (propriété `miroir`).
- `voyants.json` est vide : aucun voyant dans cette zone.
"""
open(S + "LISEZMOI.md.neuf", "w", encoding="utf-8", newline="\n").write(txt); os.replace(S + "LISEZMOI.md.neuf", S + "LISEZMOI.md"); print(txt)
