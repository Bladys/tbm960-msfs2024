import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/3a_saisie.js", [
 ('Math.round(h / 2) - 31, k - 4, 28, titre)', 'Math.round(h / 2) - 32, k - 4, 28, titre)'),
 ('Math.round(h / 2) - 4, k - 4, 32)', 'Math.round(h / 2) - 7, k - 4, 32)'),
])
retouche("source/3b_vol.js", [
 ('const m = carte(r, 752, 76, 468, 508), X = [140, 224, 308, 388], L = [80, 80, 80, 64];', 'const m = carte(r, 752, 76, 468, 508), X = [134, 218, 302, 386], L = [80, 80, 80, 66];'),
 ('["New", "Limit", "C.G. %"].forEach((t, i) => etiquette(m, "t24 leg d", X[i + 1] - (i === 2 ? 16 : 0), 10, L[i + 1] + (i === 2 ? 16 : 0), 32, t));', '["New", "Limit", "C.G."].forEach((t, i) => etiquette(m, "t24 leg d", X[i + 1], 10, L[i + 1], 32, t));'),
 ('[["Taxi", g.roulage]', '[["taxi", g.roulage]'),
 ('["Heading", 660, 130, "d"]', '["HDG mag", 660, 130, "d"]'),
])
retouche("TBM960_Tablette.css", [('#Tablette .btn.ranger {', '#Tablette .btn.danger[etat="gris"] { background: #10151b; border-color: #2b323e; color: #8795a3; }\n#Tablette .btn.ranger {')])
