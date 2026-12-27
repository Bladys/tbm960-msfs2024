import pathlib, os, sys
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/3c_perfs.js", [
 ('mot = "Runway OK, margin " + milliers(nLongueur(R.marge)) + " " + uniteLongueur() + " (" + Math.floor(R.margePourcent) + "%)";', 'mot = "Runway OK, margin " + milliers(Math.floor(nLongueur(R.marge))) + " " + uniteLongueur() + " (+" + Math.floor(R.margePourcent) + "%)";'),
 ('bon && R.marge !== null ? u + ", " + Math.floor(R.margePourcent) + "%" : u,', 'bon && R.marge !== null ? u + ", " + (R.marge < 0 ? "" : "+") + Math.floor(R.margePourcent) + "%" : u,'),
 ('if (b.etat === 0 && !b.etatMain) {', 'if (b.etat === 0 && !b.etatMain && connu(b.longueur)) {'),
])
retouche("source/3a_saisie.js", [('["789", "456", "123"].forEach', '["123", "456", "789"].forEach')])
retouche("essai/etats.js", [
 ("		if (T.vol.annuler) { T.vol.annuler(); }\n", "		if (T.vol.annuler) { T.vol.annuler(); }\n		HORLOGE.decal += 20000;      /* plus rien n'est attendu, et cinq secondes au moins separent deux demandes a SimBrief */\n"),
 ("		HORLOGE.decal += 6000;      /* cinq secondes au moins entre deux demandes a SimBrief */\n", ""),
])
