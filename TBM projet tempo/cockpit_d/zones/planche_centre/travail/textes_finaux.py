import os, re
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/"
def pose(f, t):
    open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f)
f = Z + "sortie/LISEZMOI.md"; t = open(f, encoding="utf-8").read(); n = 0
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:60]); t = t.replace(a, b)
r("Les coins hauts de la structure sont coupés 4 mm sous la casquette.", "Les coins hauts de la structure sont coupés 4 mm sous la casquette. Un repli noir (nœud `PLANCHE_DESSOUS_JOINTS`) et un fond noir derrière les deux coins ferment le jour entre le bandeau et la casquette ; il ne se voit que sur les images faites sans la casquette.")
r("étiquette HOMESAFE, plaque d'immatriculation, micro.", "étiquette HOMESAFE, plaque d'immatriculation en plexiglas transparent sur le gris de la tôle, micro.")
r("bourrelet, parois, fond avec sa fente,", "bourrelet, parois, plancher nervuré au pas de 6,2 mm, fond avec sa fente,")
r("Passage de 23 h 04 à 23 h 10, celui des fichiers livrés.", "Passage du 25/12, de 8 h 30 à 9 h 06, celui des fichiers livrés.")
r("28 213 triangles sur 45 000, 166 nœuds", "29 107 triangles sur 45 000, 167 nœuds")
r("467 faces fines", "465 faces fines")
r("densité médiane 8,6 px/mm", "densité médiane 8,3 px/mm")
t, k = re.subn(r"\| Vues de dos \(socle\) \|[^\n]*\n", "| Vues de dos (socle) | aucune |\n| Livraison (socle, `livraison.py`) | 0 défaut |\n| Vitres, relues dans le `.blend` livré | cinq quadrilatères plats ; écrans 261,00 × 164,00 mm, MD302 48,80 × 36,60 mm ; coordonnées de 0 à 1 (MD302 : 0 à 0,5 et 0,5 à 1), à l'endroit, face au pilote |\n| Noms de `noms_kit.json` et `voyants.json` | tous présents dans le `.blend` |\n| Facettes (socle) | 18,6 m d'arêtes signalées. Celles que j'ai relues sont des arrondis de 0,3 à 2 mm, où la lumière tourne vraiment ; rien vu sur les tôles des six images |\n", t); assert k == 1
t, k = re.subn(r"\| Casquette \|[^\n]*\n", "| Jour sous la casquette | contre la surface de `coque` du 25/12 à 8 h 54, faces vues de dos écartées : 0 à 4 mm de bord ouvert selon l'œil, fente de 0,2 mm (678 mm avant, depuis l'œil baissé) |\n| Voisins | aucun croisement avec `planche_cotes`, `volants`, `console`, `plafond` ; `PLANCHE_STRUCTURE` et `PLANCHE_DESSOUS_JOINTS` touchent la doublure de `coque` sur 1 à 3 mm, derrière le bord, sans rien de visible |\n", t); assert k == 1
r("Pas encore passés sur ces fichiers : le contrôle de livraison du socle et celui des facettes. Les vitres n'ont été relues que hors Blender : planes, 261 × 164 mm, coordonnées de 0 à 1, face au pilote.", "La tablette, les gravures, le jour et les voisins sont calculés hors Blender sur les mêmes sources. Les photos ont été superposées le 24/12 ; aucune des pièces mesurées n'a bougé depuis.")
t, k = re.subn(r"- \*\*Corrigé dans les sources, pas encore dans ces fichiers\*\*[^\n]*\n", "", t); assert k == 1
t, k = re.subn(r"- MASTER WARNING est caché à 79 %[^\n]*\n", "- MASTER WARNING n'est plus masqué par la casquette depuis l'œil du pilote, d'après `coque` (25/12, 7 h 15).\n- Alarmes grises une fois éteintes (vu en jeu avec la copie 2) : `comportements` cache maintenant la face lumineuse éteinte et `socle` a passé sa rugosité à 0,6. Pas encore revu en jeu.\n", t); assert k == 1
r("- Rien n'a encore été vu dans le simulateur : petits voyants et lisibilité des gravures de nuit sont à vérifier en jeu.", "- Cette version n'a pas encore été vue dans le simulateur. À regarder : alarmes éteintes, petits voyants, et les petits textes (PUSH SYNC, PUSH DIR), car le jeu réduit les images de moitié au réglage du joueur.")
r("`controle.json`, `images/`.", "`controle.json`, `images/` (vues, et paires `avant_apres_*` : 24/12 en haut, 25/12 en bas ; `alarmes`, `lvl` et `touches` datent du 24/12, ces pièces n'ont pas changé).")
pose(f, t)
f = Z + "JOURNAL.md"; t = open(f, encoding="utf-8").read(); i = t.index("- 20 h 09 :")
t = """## ÉTAT (25/12, 9 h 12)

Zone livrée : `sortie/` complète, passage du 25/12 de 8 h 30 à 9 h 06. Rien ne tourne, rien n'attend dans la file. Pour tout refaire : `travail/final.sh` par `outils/tour.sh`. Ne pas toucher : le bord x = ±19,30 et y = 9,11, `sortie/contours.json`, les noms de nœuds. Livraison précédente : `travail/livraison_2325/`. À décider par l'utilisateur : l'immatriculation (N530VX par défaut).

---

""" + t[i:].rstrip("\n") + """
- 8 h 30 : le passage a eu sa place. Il calculait déjà quand la file est passée par ordre d'arrivée : non relancé.
- 8 h 56 : bord revérifié contre la coque de 8 h 54 : 0 à 4 mm de bord ouvert selon l'œil, fente de 0,2 mm.
- 9 h 06 : passage fini. 29 107 triangles, 0 défaut, 0 collision, cuisson 4K en 470 s sans pixel perdu, vitres et noms relus dans le fichier livré. Six images regardées : plexiglas, anneau HOMESAFE, coins ronds et nervures sont bien là.
- 9 h 12 : images avant et après, LISEZMOI et image montrée. Voyants éteints : corrigés par `comportements` (7 h 13) et `socle`.
"""
pose(f, t)
