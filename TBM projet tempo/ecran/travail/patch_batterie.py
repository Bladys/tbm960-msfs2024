import pathlib
R = pathlib.Path("H:/TBM 980/TBM 960/TBM projet tempo/ecran")
def remplacer(f, paires):
    p = R / f; s = p.read_text(encoding="utf-8")
    for a, b in paires:
        assert s.count(a) == 1, (f, s.count(a), a)
        s = s.replace(a, b)
    p.write_text(s, encoding="utf-8", newline="\n")
remplacer("source/2_logique.js", [
    ("\t\t\tthis.ecartCarburant = 0;\n\t\t}", "\t\t\tthis.ecartCarburant = 0;\n\t\t\tthis.battV = 0;\n\t\t}"),
    ("\t\t\tthis.ecartCarburant = Math.abs(V.gauche - V.droite);\n", "\t\t\tthis.ecartCarburant = Math.abs(V.gauche - V.droite);\n\t\t\t/* le simulateur donne 0 V des que la batterie n'alimente plus rien [D] : elle est alors a la tension de la barre */\n\t\t\tthis.battV = V.battV > 1 ? V.battV : V.battOk > 0.5 ? V.busV : 0;\n"),
    ("ok: V => V.parcOk > 0.5 || V.battV >= 24.5", "ok: (V, S) => V.parcOk > 0.5 || S.battV >= 24.5"),
])
remplacer("source/4_pages.js", [
    ("\t\tmaj(V) {\n\t\t\tthis.batterie.v.mettre(fixe(V.battV, 1), V.battOk < 0.5 || V.battV < 22 ? \"ambre\" : \"blanc\");", "\t\tmaj(V, S) {\n\t\t\tthis.batterie.v.mettre(fixe(S.battV, 1), V.battOk < 0.5 || S.battV < 22 ? \"ambre\" : \"blanc\");"),
    ("this.batterie.mettre(fixe(V.battV, 1) + \" V   \"", "this.batterie.mettre(fixe(S.battV, 1) + \" V   \""),
])
remplacer("essai/vol.js", [
    ("\te.battV = e.battOk ? (e.demarreur ? 21.4 : e.geneOk ? 28.1 : 24.8) : 24.8;\n\te.battA = e.battOk ? (e.demarreur ? 380 : e.geneOk ? -40 * Math.exp(-(t - 67) / 40) : 14) : 0;\n\te.busV = e.geneOk ? 28.1 : e.battOk ? e.battV : 0;\n",
     "\t/* circuit moderne : tension et courant a 0 quand la batterie n'alimente pas (documentation des variables electriques) */\n\te.battV = e.battOk && !e.geneOk ? (e.demarreur ? 21.4 : 24.8) : 0;\n\te.battA = e.battOk && !e.geneOk ? (e.demarreur ? 380 : 14) : 0;\n\te.busV = e.geneOk ? 28.1 : e.battV;\n"),
])
