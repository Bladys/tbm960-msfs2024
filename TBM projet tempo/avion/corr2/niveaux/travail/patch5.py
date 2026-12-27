# -*- coding: utf-8 -*-
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr2/niveaux/travail/patch1.py", encoding="utf-8").read().split("NEUF = '''")[0].replace("src/fuselage/", "src/"))
BLOC = '''# seuils : jamais sous le plancher que le simulateur tire du nombre de sommets (page LOD Selection System) ; il changerait de niveau plus tot que prevu
COURBE = np.array([(0, 0), (2500, 1), (5000, 2), (30000, 12), (60000, 24), (150000, 60), (250000, 100), (500000, 141), (1000000, 200)], float)


def releve_seuils(xml):
    """Reecrit les minSize du fichier xml : le plus grand du seuil voulu et du plancher de ses sommets, avec 2 % de marge ; le dernier niveau reste a 0."""
    tx = open(xml, encoding="utf-8").read(); L = re.findall(r'minSize="([\\d.]+)" ModelFile="([^"]+)"', tx)
    for i, (a, b) in enumerate(L):
        g = json.load(open(os.path.join(os.path.dirname(xml), b), encoding="utf-8")); n = sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g["meshes"] for p in m["primitives"]); w = float(np.interp(n, COURBE[:, 0], COURBE[:, 1])); v = float(a) if i == len(L) - 1 else max(float(a), float(np.ceil(w * 10.2) / 10))
        tx = re.sub(r'minSize="[\\d.]+" ModelFile="%s"' % re.escape(b), 'minSize="%g" ModelFile="%s"' % (v, b), tx); print("seuil %-26s %7d sommets, plancher %.1f %%, demande %s, ecrit %g" % (b, n, w, a, v))
    open(xml, "w", encoding="utf-8").write(tx)


'''
remplace("exporter_moteur.py", [
('''NIV_M = dict(seuils=(100, 70, 36, 13, 3.5, 0),''', '''NIV_M = dict(seuils=(160, 70, 36, 13, 3.5, 0),'''),
('''NIV_K = dict(seuils=(45, 18, 7, 2, 0),''', '''NIV_K = dict(seuils=(47.6, 18, 7, 2, 0),'''),
('''import comportements; comportements.inscrit(MODEL, ("TBM960_MOTEUR", "TBM960_CAPOT"))
''', '''import comportements; comportements.inscrit(MODEL, ("TBM960_MOTEUR", "TBM960_CAPOT"))
''' + BLOC + '''for m in ("MOTEUR", "CAPOT"): releve_seuils(os.path.join(MODEL, "TBM960_%s.xml" % m))
'''),
])
remplace("exporter_train.py", [
('''NIV = dict(seuils=(60, 28, 8, 2.5, 0),''', '''NIV = dict(seuils=(93, 28, 8, 2.5, 0),'''),
('''E.termine({"TBM960_TRAIN": NIV["seuils"]}, "TBM960_TRAIN_EXPORT.blend", MV.IMAGES)
''', '''E.termine({"TBM960_TRAIN": NIV["seuils"]}, "TBM960_TRAIN_EXPORT.blend", MV.IMAGES)
''' + BLOC + '''releve_seuils(os.path.join(PROJET, "model", "TBM960_TRAIN.xml"))
'''),
])
