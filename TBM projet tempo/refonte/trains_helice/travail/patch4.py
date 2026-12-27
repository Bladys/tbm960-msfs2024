p = "bilan_vus.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r('Z = [np.load(MOI + "travail/vus_%s_%s.npz" % (quoi, e.replace(" ", "_"))) for e in etats]', 'Z = [dict(np.load(MOI + "travail/vus_%s_%s.npz" % (quoi, e.replace(" ", "_")))) for e in etats]')
r('''    for q in np.argsort(z["dos"]): ou[z["num"][q]] = z["ou"][q] if z["dos"][q] > 0 else ou[z["num"][q]]
''', '''    q = np.nonzero(z["dos"] > 0)[0]; q = q[np.argsort(z["dos"][q])]; ou[z["num"][q]] = z["ou"][q]
''')
open(p, "w", encoding="utf-8").write(s)
