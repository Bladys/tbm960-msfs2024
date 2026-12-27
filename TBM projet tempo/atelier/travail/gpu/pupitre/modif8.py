import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
rem('''loft([r(2.2, -.6), r(2.2, .4), r(1.5, 1.1), r(-.2, 1.1), r(-.9, .3),''', '''loft([r(3.2, -.6), r(3.2, .6), r(2.2, 1.9), r(.3, 2.1), r(-1.0, .8),''')
rem('''r = R_CABLE + 1.0; p = rv([(-17, r), (-17, r + 9.2), (.8, r + 9.2), (3.8, r + 5), (2.0, r)]''', '''r = R_CABLE + 2.0; p = rv([(-17, r), (-17, r + 8.4), (.8, r + 8.4), (3.8, r + 4.6), (2.0, r)]''')
# texture plus fine pour les petites pieces que l'on regarde de pres
for nom in ("PUPITRE_TOUCHES", "PUPITRE_ARRET_COLLERETTE", "PUPITRE_ARRET_CHAMPIGNON", "PUPITRE_MARCHE_CORPS", "PUPITRE_MARCHE_LENTILLE", "PUPITRE_ARRET_BP", "PUPITRE_SELECTEUR_BASE", "PUPITRE_SELECTEUR", "PUPITRE_PRISE_SECTEUR", "PUPITRE_PRISE_COMMANDE", "PUPITRE_SECTIONNEUR"):
    i = t.index('a("%s", ' % nom); j = t.index(";" if ";" in t[i:t.index("\n", i)] else "\n", i); assert "densite" not in t[i:j]; k = t[i:j].rstrip(); assert k.endswith(")"), k; t = t[:i] + k[:-1] + ", densite=1.3)" + t[j:]
open(f, "w", encoding="utf-8").write(t); print("ok", t.count("densite=1.3"))
