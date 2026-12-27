p="reprise/forme_corps.py"; s=open(p,encoding="utf-8").read()
i=s.index("    nl = 12;"); j=s.index("    def resout(lg):")
s=s[:i]+'''    nl = NL; jd = np.flatnonzero((v > 4.2) & (v < 9.0)); x = np.arange(1, nl + 1) / iN; Yd = w0[jd][None] + (LE[0](s9 + (1 - s9) * x) - LE[0](np.array([s9])))[:, None]; wd = .15 * s_(np.arange(1, nl + 1), nl + 1, 0) ** 2; eq([f_(J[3:nl + 3][:, jd])], [1], np.repeat(wd, len(jd)), Yd.reshape(-1, 3))      # le rouleau de la levre suit l'arete et se fond peu a peu
'''+s[j:]
a="(np.asarray(x) - .12) / .88, 0, 1) ** 1.8"; assert a in s; s=s.replace(a,"(np.asarray(x) - .22) / .78, 0, 1) ** 1.7").replace("GLISSE = lambda","NL = 24\nGLISSE = lambda")
open(p,"w",encoding="utf-8").write(s)
