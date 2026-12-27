import os
def ed(f, L):
    t = open(f, encoding="utf-8").read()
    for a, b in L: assert t.count(a) == 1, (f, t.count(a), a[:80]); t = t.replace(a, b)
    open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f)
t = open("LISEZMOI.md", encoding="utf-8").read(); a = t.index("- **En entier** : planche"); b = t.index("- **Coupées à la jonction**"); c = t.index("- **Inscriptions** :"); d = t.index("- **Gardées exprès**"); e = t.index("## Ce qui est prouvé hors du jeu")
t = t[:a] + "- **En entier** : planche, casquette, cadres et écrans, pylône, commandes, disjoncteurs, coffret de plafond, palonniers, trappe du train de secours, sièges des pilotes, harnais, masques, accoudoir droit, bras des pare-soleil, extincteur, vis, parois du poste, plafonniers du poste et de l'accès, tours intérieurs du pare-brise et de la vitre droite, aérateur de la vitre droite.\n" + t[b:c] + "- **Inscriptions** : celles de l'ancienne planche, du plafond et de la console. Celles de la peau restent.\n- **Gardées exprès** : la porte pilote entière et son cadre (garniture, levier, bouton, gâches, joues, seuil), le dégivrage du pare-brise, le marchepied replié au pied de la porte. La garniture `POR_013` du poste et ce qu'elle portait ne sont plus exportés. Avant le 25/12, c'était l'inverse : la porte vue dans le jeu avait des jours et des pièces dorées en l'air.\n\n" + t[e:]
t = t.replace("## Pièces retirées de l'ancien poste\n\nSeulement dans la copie du fuselage, aux cinq niveaux de détail.", "## Pièces retirées de l'ancien poste\n\nPar `outils/cabine.py`, seulement dans la copie, aux cinq niveaux de détail.")
t = t.replace("| `ECLAIRAGE = True` |", "| `PORTE_PILOTE = \"fuselage\"` | porte pilote et cadre de l'avion ; `\"poste\"` : ancien essai avec la garniture de la coque (0.7.0 seulement) |\n| `PRISES = True` | `False` : sans les zones de clic à part (`comportements/prises.json`) |\n| `ECLAIRAGE = True` |")
t = t.replace("## Interrupteurs (en haut", """## Intégration finale, sur la refonte

Le même outil part de `refonte/avion/projet`, fuselage en quatre modèles, et écrit tout dans `integration/final`. La copie d'essai n'est pas touchée. Sous bash, dans `cockpit_d/integration/` :

```
export TBM960_COPIE=final
PY integre.py sans_essai
PY outils/tablette.py ; PY outils/parite.py ; PY outils/restes.py
PY controle.py
```

- À lancer après l'étape 6 de `refonte/INTEGRATION.md` (étapes d'après export). L'export du poste est celui de `travail/jeu` : `bash outils/reprend.sh` le refait.
- Sans `sans_essai`, un paquet à compiler sous les noms d'essai est fait aussi dans `final/essai/paquet`.
- `TBM960_AVION=<dossier projet>` fait partir d'un autre avion. La coupe est reconnue toute seule (`outils/lieux.py`).
- Dans l'avion coupé, trois modules changent : `TBM960_Cabine` (intérieur, plafonniers, feux), `TBM960_Fuselage` (tours intérieurs du pare-brise et de la vitre droite) et le poste. `TBM960_Portes` et `TBM960_Empennage` restent tels quels. Les seuils d'affichage sont recalculés par `seuils.py` de la refonte.

## Interrupteurs (en haut""")
open("LISEZMOI.md.neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace("LISEZMOI.md.neuf", "LISEZMOI.md")
j = open("JOURNAL.md", encoding="utf-8").read(); i = j.index("## REPRISE (pause du 24/12"); k = j.index("---\n\nHeures lues")
j = j[:i] + """## OÙ EN EST-ON (25/12, 7 h 20)

- Copie d'essai refaite sur la 0.7.0 avec la **porte pilote et le cadre de l'avion**. Pas compilée.
- **Copie 3 bis** : il manque `comportements/prises.json` (zones de clic) et les cartes 4K de coque et de plafond. Dès qu'elles sont là : `bash outils/reprend.sh`, puis prévenir le coordinateur.
- **Intégration finale** répétée sur `refonte/avion/projet` (fuselage en quatre modèles), dans `final/`. Mode d'emploi dans LISEZMOI.
- Outils d'avant ces changements : `travail/avant_prises` et `travail/avant_decoupe`.

## Pause du 24/12 à 23 h 41 (levée le 25/12 à 6 h 23, gardée pour mémoire)
""" + j[j.index("\n", i) + 1:]
j = j.rstrip() + """

## 25/12, reprise

- 6 h 27 — Message de reprise. `essai/GELE` retiré, `travail/branche_prises.py` appliqué, contrôles des prises ajoutés à `controle.py` et `tablette.py`.
- 6 h 33 — Export et copie avec les cartes finales des volants. Contrôle complet à 6 h 40 : tout est conforme, 71 points.
- 6 h 30 — Documents de la refonte lus. Trois erreurs de mon retrait confirmées sur images : dégivrage du pare-brise retiré à tort, cadre et porte pilote d'origine meilleurs que la garniture `POR_013`, jours le long du cadre.
- 7 h 00 — `outils/lieux.py` : une seule table dit d'où part la copie et où elle va. `outils/cabine.py` réécrit : pièces reconnues par leur nom d'origine à tous les niveaux, matière par matière, sur un ou quatre modèles. Il vérifie lui-même que la cabine arrière, la peau, les vitres et la porte n'ont pas bougé, et que rien ne reste devant la jonction.
- 7 h 03 — Copie d'essai refaite : 4 938 triangles de plus qu'avant au niveau 0, exactement ceux du cadre et du dégivrage. Neuf nœuds de porte quittent le poste. Tablette remise à sa place d'origine : elle ne traverse rien (28 mesures).
- 7 h 06 — Répétition finale sur la refonte coupée en quatre : passe. Même retrait essayé sur `refonte/decoupe/projet_futur` (modules refaits) : passe.
- 7 h 08 — Lueur de la tablette (demande de `g3000`) et greffons `25.12 06:50 6c22` pris.
- 7 h 10 — Mot signé chez `coque` : pièces gardées, pièces retirées, trois raccords, pied du pare-brise, parois basses beiges.
- 7 h 14 — Cinq légendes relues : leur plaque lumineuse se cache éteinte, comme demandé par `planche_centre`. Parité : 77 fonctions, rien ne manque.
"""
open("JOURNAL.md.neuf", "w", encoding="utf-8", newline="\n").write(j); os.replace("JOURNAL.md.neuf", "JOURNAL.md")
