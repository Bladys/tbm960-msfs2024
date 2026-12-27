import pathlib, os, sys
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/3b_vol.js", [
 ('X = [134, 218, 302, 386], L = [80, 80, 80, 66];', 'X = [124, 208, 290, 376], L = [80, 80, 80, 76];'),
 ('["New", "Limit", "C.G."].forEach', '["New", "Limit", "C.G. %"].forEach'),
])
