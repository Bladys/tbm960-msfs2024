exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
R("gravures.py",[
("dens0=25.0):","dens0=18.0):"),
("    I = {q: case(e, dens) for q, e in cases.items()}; base =", '''
    def dessine_tout(dens):
        """Toutes les cases a cette definition ; celles deja dessinees sont reprises de cases_<definition>.pkl (l'atlas entier demande plusieurs minutes quand la machine est chargee)."""
        import pickle, zlib
        f = os.path.join(sortie, "cases_%.2f_v8.pkl" % dens)
        try: K = pickle.loads(zlib.decompress(open(f, "rb").read()))
        except Exception: K = {}
        I = {q: K[q] if q in K else case(e, dens) for q, e in cases.items()}
        if set(I) - set(K): os.makedirs(sortie, exist_ok=True); g = f + ".%d.neuf" % os.getpid(); open(g, "wb").write(zlib.compress(pickle.dumps(I, 4), 1)); os.replace(g, f)
        return I
    I = dessine_tout(dens); base ='''),
("I = {q: case(e, dens) for q, e in cases.items()}; place = tient(","I = dessine_tout(dens); place = tient("),
])
