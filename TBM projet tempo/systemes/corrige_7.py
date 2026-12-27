import os
def r(p, L):
    s = open(p, encoding="utf-8", newline="").read()
    for a, b in L: assert s.count(a) == 1, (s.count(a), a[:110]); s = s.replace(a, b)
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
r(T + "systemes/source.py", [
 ("marche = A_FEU and A_N1 >= 57\n", "marche = A_FEU and A_N1C >= 57\n"),
 ("        if L_SYS_ITT_DEP and n1 >= 57:\n", "        if L_SYS_ITT_DEP and A_N1C >= 57:\n"),
 ("if L_FADEC_ETAT == 4 and A_FEU:\n    vol = 0", "if L_FADEC_ETAT == 4 and A_FEU and not L_SYS_HORS:\n    vol = 0"),
 ("a = 0.0062 * L_VIB_NIV\n", "a = 0.018 * L_VIB_NIV\n"),
])
r(T + "systemes/scenarios.py", [
 ("            if s.n1 < 57.5 and not actif:", "            if s.n1 < 57.5 * s.th() and not actif:"),
 ('but = m["A_NG_ORDRE"] if actif else 58.6; w, z', 'but = m["A_NG_ORDRE"] if actif else 58.6 * s.th(); w, z'),
 ("if s.feu and s.n1 > 57 and s.demar: s.demar = 0", "if s.feu and s.n1 > 57 * s.th() and s.demar: s.demar = 0"),
 ("    # arret puis second depart a chaud\n", """    for oat, attendu in ((-20, 54.9), (-38, 53.0), (40, 61.1)):
        b = Avion(oat=oat); lance(b); ok = b.jusqua(lambda s: s.m["L_FADEC_ETAT"] == 4); pic = max(h[4] for h in b.hist); b.va(40); n0 = b.n1; b.manette = 100; b.va(14); c = b.hist[-1][2]
        verifie("depart a %d C, puis plein couple" % oat, ok and abs(n0 - attendu) < .4 and [e for _, e in b.J][-1] == 4 and b.m["L_FADEC_CAUSE"] == 0 and abs(c - b.m["L_TRQ_DISPO"]) < 1.2, "etats %s ; pointe ITT %.0f ; ralenti Ng %.1f ; couple %.1f %%, disponible %.1f, Ng %.1f, ITT %.0f" % (etats(b), pic, n0, c, b.m["L_TRQ_DISPO"], b.n1, b.m["L_ITT_C"]))
    # arret puis second depart a chaud
"""),
])
print("ok")
