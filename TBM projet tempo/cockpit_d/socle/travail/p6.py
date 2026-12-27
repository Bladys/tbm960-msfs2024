exec(open("travail/pose_grains.py",encoding="utf-8").read().split('R("jeu.py"')[0])
t=open("gravures.py",encoding="utf-8").read(); i=t.index("    dens = dens0\n    while True:"); j=t.index("    if not ok: raise SystemExit(\"gravures trop nombreuses")
new='''    dens = dens0

    def tient(tailles):
        """Rangement par lignes : {case: (x, y)}, ou None si cela deborde."""
        O = sorted(tailles, key=lambda q: (-tailles[q][0], -tailles[q][1], q)); x = 0; y = 80 * len(traits) // 4 + 90; h = 0; r = {}
        for q in O:
            hh, ww = tailles[q]
            if ww > taille: return None
            if x + ww > taille: x = 0; y += h; h = 0
            if y + hh > taille: return None
            r[q] = (x, y); x += ww; h = max(h, hh)
        return r
    I = {q: case(e, dens) for q, e in cases.items()}; base = {q: v[1].shape for q, v in I.items()}; d1 = dens
    while True:                                          # la plus grande definition qui tient : tailles deduites du premier dessin, puis un seul autre dessin
        place = tient({q: tuple(int(math.ceil((n - 2 * pad) * dens / d1)) + 2 * pad + (dens != d1) for n in s) for q, s in base.items()}) if dens != d1 else tient(base); ok = place is not None
        if ok and dens != d1: I = {q: case(e, dens) for q, e in cases.items()}; place = tient({q: v[1].shape for q, v in I.items()}); ok = place is not None
        if ok or dens < 3: break
        dens *= .95
'''
t=t[:i]+new+t[j:]; compile(t,"g","exec"); open("gravures.py.neuf","w",encoding="utf-8",newline="\n").write(t); os.replace("gravures.py.neuf","gravures.py")
