# Pour chaque variable lue : la documentation la dit-elle ancienne, ou propose-t-elle une version EX ?
import re, pathlib
R = pathlib.Path("H:/TBM 980/TBM 960/TBM projet tempo")
src = "".join((R / "ecran/source" / f).read_text(encoding="utf-8") for f in ("1_base.js", "4_pages.js"))
noms = {m.split(":")[0] for m in re.findall(r'ajouter\("\w+", "([^"]+)"', src) + re.findall(r'GetSimVarValue\("([^"]+)"', src)}
lignes = {}
for d in (R / "ecran/travail/doc", R / "cockpit/recherche/msfs_technique/doc"):
    for p in d.glob("*variables.txt"):
        for l in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if l.count("|") >= 4: lignes.setdefault(l.split("|")[0].strip(), l)
for n in sorted(noms):
    l = lignes.get(n, "")
    ex = [k for k in lignes if re.fullmatch(re.escape(n) + r" EX\d", k)]
    if ex or re.search(r"legacy|deprecat|instead|should be using|only valid|only works|no longer", l, re.I):
        print("*", l[:420]); [print("     ", lignes[k][:360]) for k in ex]
