import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
f = S / "essai/verifie_vol.js"; t = f.read_text(encoding="utf-8")
for a, b in [
 ("Math.sign(O.ventPiste(350, 12, 250, false).axe) || 0]);", "Math.sign(O.ventPiste(350, 12, F.ici.piste.cap, false).axe) || 0]);"),
 ("	F.etatPiste(-1); while (F.ici.piste.etat !== O.MOUILLEE) { F.etatPiste(-1); }\n", "	const MOUILLEE = 3; for (let i = 0; i < 3; i++) { F.etatPiste(1); } egal(\"piste mouillee choisie\", F.ici.piste.etat, MOUILLEE);\n"),
 ("\"Your choice, best for the wind\", O.MOUILLEE]);", "\"Your choice, best for the wind\", MOUILLEE]);"),
]:
    assert t.count(a) == 1, (t.count(a), a); t = t.replace(a, b)
n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f)
