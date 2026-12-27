import re
p = "neuf/nouveau_b.py"; t = open(p, encoding="utf-8").read()
i = t.index("    g = g + annelee([V(16.9, -7.7, 37.6)"); j = t.index(" if False else g + annelee(", i); t = t[:i] + "    g = g + annelee(" + t[j + len(" if False else g + annelee("):]
t = t.replace("V(13.9, -3.0, 38.7), V(14.45, -.85, 41.9)", "V(14.1, -3.0, 38.7), V(14.6, -.85, 41.9)")
open(p, "w", encoding="utf-8").write(t)
p = "neuf/nouveau_a.py"; t = open(p, encoding="utf-8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:60]); t = t.replace(a, b)
r("S_COURROIES = (61.58, 62.06)", "S_COURROIES = (61.85, 62.60)")
i = t.index("CLOISON_TUBES = ("); j = t.index("# traversees de la cloison (x, y, rayon)", i)
t = t[:i] + """CLOISON_TUBES = ((15.0, 6.45, 1.05), (15.6, 13.6, .62), (17.6, 12.2, .82), (17.0, 13.6, .42), (9.4, 13.4, .68), (13.3, 12.9, .62), (16.2, 5.0, .45), (17.2, 9.3, .40), (-17.6, 9.2, .40), (-3.9, 12.7, .76), (2.3, 13.3, .76),
                 (-6.2, -8.6, .65), (10.7, -7.6, .40), (-13.5, 6.0, .5), (-9.6, 7.2, .6), (19.3, -11.9, .68), (18.0, -12.4, .62))                      """ + t[j:]
r("""        for n_, r0 in (("haut", R_BRAS), ("bas", R_BRAS), ("sol", .55)):                                                       # manchons coniques soudes sur l'arceau""",
  """        q, u = _au(T["bas"], 39.7); p = p + revolution([(-.06, .60), (0, .80), (.16, .80), (.22, .74), (1.35, .66), (1.42, .60)], 24, BLANC, seuil=35).T(repere(q, u))      # manchon a collerette du bras inferieur
        for n_, r0 in (("haut", R_BRAS), ("bas", R_BRAS), ("sol", .55)):                                                       # manchons coniques soudes sur l'arceau""")
open(p, "w", encoding="utf-8").write(t)
