import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/3b_vol.js", [("couper(x.taf, 950)", "couper(x.taf, 820)")])
retouche("source/3c_perfs.js", [('this.montee[1].mettre(vz === null ? "no table" : milliers(10 * Math.round(vz / 10)) + " ft/min", vz === null ? "ambre" : "blanc");', 'this.montee[1].mettre(!mt ? RIEN : vz === null ? "no table" : milliers(10 * Math.round(vz / 10)) + " ft/min", mt && vz === null ? "ambre" : "blanc");')])
