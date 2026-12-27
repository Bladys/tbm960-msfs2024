import sys; sys.path.insert(0, __file__.rsplit("ed_cuire1", 1)[0]); from edite import edite
edite("cuire_train.py", [
('''fourreau est cuite seule ; le fourreau, lui, garde l'ombre de sa tige."""''', '''fourreau est cuite seule ; le fourreau, lui, garde l'ombre de sa tige.
Les etiquettes et les textes (ETIQUETTE_*, PHARE_MARQUAGE) recoivent l'ombre des pieces mais n'en font aucune : poses a un quart de millimetre, ils laissaient autour d'eux un cadre
de lignes claires sur la peinture."""'''),
('''def normales(me):''', '''def marque(o): return o.name.startswith("ETIQUETTE_") or o.name == "PHARE_MARQUAGE"


def normales(me):'''),
('''        if o["atlas"] in JEUX: G.setdefault((o["atlas"], o["os"]), []).append(o)''', '''        if o["atlas"] in JEUX: G.setdefault((o["atlas"], o["os"], marque(o)), []).append(o)'''),
('''    for (l, g), P in sorted(G.items()):''', '''    for (l, g, mq), P in sorted(G.items()):'''),
('''o = P[0]; o.name = "LOT_%s_%s" % (l, g); o["atlas"], o["os"] = at, os_;''', '''o = P[0]; o.name = "LOT_%s_%s%s" % (l, g, "_MARQUES" if mq else ""); o["atlas"], o["os"], o["sans_ombre"] = at, os_, int(mq);'''),
('''        lots.append(([o for o in objs if ensemble(o) == e], [o for o in TOUT if e in (ensemble(o), SEULS.get(ensemble(o))) and not o.name.startswith("PHARE_GLACE")]))''',
'''        ombres = [o for o in TOUT if e in (ensemble(o), SEULS.get(ensemble(o))) and not o.name.startswith("PHARE_GLACE") and not o.get("sans_ombre")]
        for mq in (0, 1): lots.append(([o for o in objs if ensemble(o) == e and o.get("sans_ombre", 0) == mq], ombres))'''),
('''    if objs:
        CU.jeu(''', '''    lots = [l for l in lots if l[0]]
    if objs:
        CU.jeu('''),
])
