import os
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/source.py"; s = open(p, encoding="utf-8", newline="").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a); s = s.replace(a, b)
r('    "QDYN": ', '    "SEPAR": "(A:ENG ANTI ICE:1, Bool)",\n    "QDYN": ')
r("""dispo = min(100, max(20, 100 * (4.6815 + 1.9738 * th - 4.8939 * th * th) * pow(de, 1.2096) * sqrt(th) * (1 + 0.2915 * A_MACH) * dec * (1 - 0.0007 * L_U_COMPR - 0.0004 * L_U_CHAUD)))
""", """if A_SEPAR:
    ecart = A_OAT + 273.15 - 288.15 * pow(A_PAMB / 1013.25, 0.190263)
    dispo = 100 * (8.9556 - 10.3884 * th + 2.7937 * th * th) * pow(de, 1.2128) * sqrt(th) * (1 + 0.0281 * A_MACH) * (1 - 0.0015 * pow(max(0.001, ecart - 8), 1.45) * A_SOL)
else:
    dispo = 100 * (4.6815 + 1.9738 * th - 4.8939 * th * th) * pow(de, 1.2096) * sqrt(th) * (1 + 0.2915 * A_MACH) * dec
dispo = min(100, max(20, dispo * (1 - 0.0007 * L_U_COMPR - 0.0004 * L_U_CHAUD)))
""")
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
p = "H:/TBM 980/TBM 960/TBM projet tempo/systemes/scenarios.py"; s = open(p, encoding="utf-8", newline="").read()
r("    # colmatage du filtre", """    for alt, dev, attendu in ((0, 0, 100), (0, 30, 89), (0, 37, 68), (4000, 30, 80), (8000, 20, 86), (8000, 37, 61)):
        b = Avion(oat=15 - .0019812 * alt + dev, alt=alt); b.feu = b.vanne = 1; b.n1 = 80; b.np = 1925; b.manette = 100; b.vole = dict(SEPAR=1); b.va(25); d = b.m["L_TRQ_DISPO"]
        verifie("separateur, %d ft, ISA%+d" % (alt, dev), abs(d - attendu) < 6 and abs(b.hist[-1][2] - d) < 1.5, "disponible %.0f %%, manuel %d %%, couple %.1f %%" % (d, attendu, b.hist[-1][2]))
    # colmatage du filtre""")
open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print("ok")
