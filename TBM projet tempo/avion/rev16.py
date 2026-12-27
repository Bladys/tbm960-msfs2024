# -*- coding: utf-8 -*-
"""Corrections des exports du nez et du train (releves 5, 8, 9, 10 et 11.4 de la relecture des fichiers exportes). S'arrete sans rien ecrire si un texte attendu n'est pas trouve une seule fois."""
import sys
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
R = {
    "exporter_train.py": [
        ('NIV_JANTE = dict(NIV, petit=(0, .45, .8, 3.2, 8), surface=(0, .25, .9, 14, 60), arete=(0, .55, .80, 3.2, 4.0), mini=(1, .16, .035, .010, .003))',
         'NIV_JANTE = dict(NIV, petit=(0, .45, .8, 3.2, 6), surface=(0, .25, .9, 3, 12), arete=(0, .55, .80, 3.2, 4.0), mini=(1, .16, .035, .05, .02))')],
    "coque_lointaine.py": [
        ('                    m = np.cross(pts[2] - pts[0], pts[3] - pts[1]); milieu = np.mean(pts, 0)\n                    if m @ (milieu - [0, -6, milieu[2]]) < 0:\n                        q, pts = q[::-1], pts[::-1]\n',
         '                    m = np.cross(pts[2] - pts[0], pts[3] - pts[1]); milieu = np.mean(pts, 0); nm = [R.lit(p, R.vers(p, milieu))[4] for p in pts]\n                    if m @ np.sum(nm, 0) < 0:                              # sens donne par la vraie normale : le creux du menton regarde vers le bas, pas vers l\'exterieur de l\'axe\n                        q, pts, nm = q[::-1], pts[::-1], nm[::-1]\n'),
        ('                    N += [R.lit(p, R.vers(p, milieu))[4] for p in pts]\n', '                    N += nm\n')],
    "exporter_moteur.py": [
        ("simplifie(x, (90 if q == 3 else 34) / max(1, len(tris(x.data))))", "simplifie(x, (220 if q == 3 else 90) / max(1, len(tris(x.data))))"),
        ("DEGRES = ((0, NIV_M, NIV_P), (1, NIV_F, NIV_FP), (1, NIV_M, NIV_P), (2, NIV_M, NIV_P)", "DEGRES = ((0, NIV_M, NIV_P), (1, NIV_F, NIV_FP), (1, NIV_M, NIV_FP), (2, NIV_M, NIV_P)"),
        ('json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko", [a["name"] for a in g.get("animations", [])])',
         'json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p), [a["name"] for a in g.get("animations", [])])')],
    "exporter.py": [
        ('me0 = en_maillage(PP.pale(q).T(S_IN), "pale_q", vers_blender=False, souder=2e-7); me0.materials.clear(); me0.materials.append(mat)\n',
         'me0 = en_maillage(PP.pale(q).T(S_IN), "pale_q", vers_blender=False, souder=2e-7); me0.materials.clear(); me0.materials.append(mat)\n    if sum(p.center.dot(p.normal) * p.area for p in me0.polygons) < 0:\n        me0.flip_normals()                            # derniere pale, ouverte au bord de fuite : le recalcul des normales la retournait\n'),
        ('json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko")',
         'json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p))')],
    "exportation.py": [
        ('json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko", [a["name"] for a in g.get("animations", [])])',
         'json.dump(g, open(p, "w", encoding="utf-8"), indent=1); print(n, os.path.getsize(p[:-5] + ".bin") // 1024, "Ko, %d rotations remises en signe continu" % signes_continus(p), [a["name"] for a in g.get("animations", [])])')],
}
IMPORT = {"exporter_moteur.py": None, "exporter.py": None, "exportation.py": None}
sortie = {}; choix = [x for x in sys.argv[1:] if x.endswith('.py')]
for f, L in R.items():
    if choix and f not in choix: continue
    b = open(W + f, "rb").read().decode("utf-8"); crlf = "\r\n" in b; t = b.replace("\r\n", "\n")
    for a, n in L:
        c = t.count(a)
        if c != 1:
            sys.exit("%s : %d fois : %s" % (f, c, a[:120]))
        t = t.replace(a, n)
    if f in IMPORT:
        i = t.index("\nimport msfs") if "\nimport msfs" in t else None
        if i is None:
            sys.exit(f + " : ligne d'import introuvable")
        t = t[:i] + "\nfrom signes import signes_continus" + t[i:]
    sortie[f] = (t.replace("\n", "\r\n") if crlf else t).encode("utf-8")
if "essai" in sys.argv:
    print("essai seulement :", {f: len(v) for f, v in sortie.items()}); sys.exit()
for f, v in sortie.items():
    compile(v.decode("utf-8"), f, "exec"); open(W + f, "wb").write(v); print("ecrit", f)
