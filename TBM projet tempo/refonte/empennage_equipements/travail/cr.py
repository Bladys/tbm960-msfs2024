import re
s = open("COMPTE_RENDU.md", encoding="utf-8").read()
def bloc(n, t):
    global s; m = re.search(r"## %d\. .*?(?=\n## %d\. |\Z)" % (n, n + 1), s, re.S); assert m, n; s = s[:m.start()] + t.strip() + "\n" + s[m.end():]
bloc(1, """
## 1. Les 12 défauts du juge (images « après » `images/j1_*.png`, planche `avant_apres_juge.jpg`)
| | défaut | état |
|---|---|---|
| 1 | Emplanture sur le cône (bloquant) | **Corrigé** : cordon noir en creux, continu du congé au bout, .17 à .27 po, bouts qui s'éteignent. Vis : sur le congé seulement, pas de rangée ajoutée le long du cône. |
| 2 | Congés près du joint du cône | **Corrigé** : lignes refaites, plus d'étoile de reflets. |
| 3 | Bandes qui plongent | **Corrigé** à l'œil ; points enfouis H 210/8 622 → 67/11 286, N 64/2 250 → 95/3 960 (bouts sous le tablier et les quilles, voulus). |
| 4 | Fentes trop noires et larges | **Corrigé** : fonds couleur de peau, jeu du nez .25 → .17. Rainure gauche du tab gardée à .33 (débattement). |
| 5 | Encoches de charnière | **Corrigé** : tôle peinte derrière l'axe, fond peint. |
| 6 | Saumons et cornes | Boudin de corne fondu, cavité peinte : **corrigé**. « Double calotte » et noir sous le saumon : **réfuté**, N14NX a les deux (`images/preuve_saumon.jpg`). |
| 7 | Mèches | **Corrigé** : corps collé à la tôle. Embase de la mèche de direction « absente » : **réfuté**, elle est à droite (`images/preuve_meche.jpg`). |
| 8 | Vis en pastilles | **Corrigé** : relief seul, couleur de peau. Vis dorées gardées sur boudins, direction, arête. |
| 9 | Feu de queue | **Corrigé** : bague ronde, carte ronde, 4 diodes au centre, 2 rangées. |
| 10 | Guignols, GPS, COM | **Corrigé** : contours arrondis, vis en creux peintes. Petites pointes aux coins de la bouche du carénage : laissées. |
| 11 | Prises statiques | **Corrigé** : rondes (64 pans), bord poli. Texte KEEP CLEAN : non vérifié, exige le module peau. |
| 12 | Quilles | **Corrigé** : raccord et bord sans fente. |
""")
m = re.search(r"Tous installés dans SF.*?\n- `pieces_fus_empennage.py`.*?\n", s, re.S); s = s[:m.start()] + """Installés dans SF, identiques à ma copie ZONE/src/fuselage. Changés après le juge : seulement les deux premiers ; version d'avant dans `avant_juge/`.
- `pieces_fus_empennage.py` : coin, collet, joint_cone, colle, toles, derive, saumon, direction, plan_fixe, profondeur, poches, ferrures, tablette, perditance, boudin(_corne), vis_*, plaque, antenne_nav, feu, guignol, quille. `pieces_fus_equipements.py` : semis, prise, contour_gps, vis.
""" + s[m.end():]
bloc(3, """
## 3. Triangles
| | départ | avant le juge | maintenant | visé |
|---|---|---|---|---|
| Queue | 69 370 | 45 384 | 48 294 (Q 44 072, H 2 420, N 440, coutures 652, le reste vis et feu) | 50 000 + bandes 6 000 |
| Équipements | 58 786 | 13 356 | 15 316 (16 056 avec décors) | 15 000 : dépassé de 316 |

Queue, pièces changées (avant le juge → maintenant) : CHARNIERES 1 904 → 2 336, FEU 562 → 1 448, FEU_VERRE 308 → 680, FEU_DIODES 52 → 30, JOINTS 900 → 1 252, TOLE 958 → 1 254, TOLE_NOIRE 250 → 440, GUIGNOL ×2 664 → 840, PLAN ×2 1 556 → 1 604, NAV 1 412 → 1 460, CONGE ×2 984 → 936, PERDITANCE G et D 346 → 260, TOLE_PROFONDEUR ×2 216 → 312, TOLE_DIRECTION 180 → 232, VIS_VENTRE 60 → 148, VIS_PLAN ×2 280 → 212, VIS_DERIVE 188 → 164.
Inchangées : DIRECTION 4 140, PROFONDEUR ×2 3 652, CONE 2 852, BOUDIN_DERIVE 1 946, ARETE 1 546, OUIES 1 356, BOUDIN_PLAN ×2 1 244, DERIVE 1 084, SAUMON 1 002, TAB ×2 790, QUILLE ×2 686.
Équipements : GRILLE 1 793, STATIQUE ×2 278 → 910, COM1 et COM2 900, TAS ×2 672, COM3 672, ELT 584, GPS ×2 352 → 532, IRIDIUM 372 → 468, XPDR ×3 et DME 398. Tout le détail : `travail/v5.npz`, `w5.npz`.
""")
bloc(4, """
## 4. Planche Q (TBM960_EMPENNAGE, 4096)
@Q@
""")
bloc(5, """
## 5. Contrôles
@C@
- Films d'immatriculation (calcul sans Blender) : au-dessus de la tôle partout ; dérive .008 po au moins, gouverne .001 po au moins.
- Diodes : l'exporteur trie feu de position et éclats par hauteur. Deux diodes de position tombaient du mauvais côté après la refonte du feu : corrigé, marge .025 po (8 faces de position, 22 d'éclats, recalculé avec sa règle ; export non lancé).
- Aucun os ni pivot changé.
""")
s = s.replace("`images/t6_*.png`, `images/t7_*.png`, planche `avant_apres.jpg` (images t6 et t7)", "planche `avant_apres.jpg` (départ / maintenant / vrai avion)")
s = s.replace("**Livrées : les UV de Q changent, repeindre toute la planche**", "**Livrées : les UV de Q ont encore changé, repeindre toute la planche**").replace("vis_peinte, et sur Q", "vis_peinte (les vis du congé, du cône, des antennes et de la grille sont maintenant sur H), et sur Q")
s = re.sub(r"- Bandes : 210 points.*?\n", "- Joint noir du cône contre le congé : deux petites coupures visibles à 25 cm sous le bout du tablier (`images/j1_g20b.png`). Cordon de mastic du dessous un peu irrégulier (`j1_g03.png`). Bord de fuite de COM2 ondulé près du pied (`j1_g22.png`), déjà là avant.\n", s)
open("COMPTE_RENDU.md", "w", encoding="utf-8", newline="\n").write(s); print(len(s.splitlines()))
