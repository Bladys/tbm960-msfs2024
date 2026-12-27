# Chaque variable lue par l'ecran doit exister dans la documentation, avec l'unite annoncee ou une unite convertible.
import re, pathlib, sys
R = pathlib.Path("H:/TBM 980/TBM 960/TBM projet tempo")
src = (R / "ecran/source/4_pages.js").read_text(encoding="utf-8") + (R / "ecran/source/1_base.js").read_text(encoding="utf-8")
noms = set(re.findall(r'ajouter\("\w+", "([^"]+)", "([^"]+)"', src)) | set(re.findall(r'GetSimVarValue\("([^"]+)", "([^"]+)"', src))
docs = []
for d in (R / "ecran/travail/doc", R / "cockpit/recherche/msfs_technique/doc", R / "refs/sdkdoc"):
    docs += [(p.name, p.read_text(encoding="utf-8", errors="replace").splitlines()) for p in d.glob("*.txt")]
unites = "\n".join("\n".join(l) for n, l in docs if "units" in n).lower()
absents = 0
for nom, unite in sorted(noms):
    base = nom.split(":")[0]
    trouve = None
    for f, lignes in docs:
        for l in lignes:
            if l.startswith(base + " |") and l.count("|") >= 3 and "simvar" in f.lower() + "simvar" :
                c = [x.strip() for x in l.split("|")]
                if "NOT" in c[0] or len(c) < 4: continue
                trouve = (f, c[1][:40], c[3][:60]); break
        if trouve and "variables" in trouve[0]: break
    connue = re.search(r"(^|[^a-z])" + re.escape(unite.lower()) + r"([^a-z]|$)", unites) is not None
    if not trouve: absents += 1
    print(("OK  " if trouve else "ABS ") + ("u " if connue else "U?"), nom, "|", unite, "| doc:", trouve)
print(len(noms), "variables,", absents, "absentes de la documentation locale")
