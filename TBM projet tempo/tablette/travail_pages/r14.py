import pathlib, os, re
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
n = S / "LISEZMOI.md.neuf"; t = n.read_text(encoding="utf-8")
for a, b in [
 ("Pente, rafales, et vent de face au-delà de ce que donne le manuel ne sont pas comptés, et c'est écrit.", "Pente, rafales et vent de face au-delà de 40 kt (fin du graphique 5.7.1) ne sont pas comptés, et c'est écrit."),
 ("herbe sans précision comptée courte (+10 %), glace comptée glissante (+30 %), plan de plus d'un jour en ambre.", "herbe sans précision comptée « courte » et glace comptée « glissante » (les +10 % et +30 % viennent du manuel), plan de plus d'un jour en ambre."),
]:
    assert t.count(a) == 1, a; t = t.replace(a, b)
n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, S / "LISEZMOI.md")
# compatibilite du moteur du jeu : rien de plus recent qu'ES2017, ni regle CSS recente
js = (S / "TBM960_Tablette.js").read_text(encoding="ascii"); css = (S / "TBM960_Tablette.css").read_text(encoding="ascii"); html = (S / "TBM960_Tablette.html").read_text(encoding="ascii")
nu = re.sub(r"//[^\n]*|/\*.*?\*/", "", js, flags=re.S)
for nom, r in {"?.": r"\?\.(?!\d)", "??": r"\?\?", "flat": r"\.flat(Map)?\(", "matchAll": r"matchAll", "fromEntries": r"fromEntries", "replaceAll": r"replaceAll", "regard arriere ou groupe nomme": r"\(\?<", "BigInt": r"BigInt|\b\d+n\b", "import/export": r"^\s*(import|export)\b", "objet etale": r"\{\s*\.\.\.|,\s*\.\.\.\w+\s*[,}]\s*\)?;", "catch nu": r"catch\s*\{", "finally de promesse": r"\.finally\(", "trimStart/End": r"\.trim(Start|End)\(", ".at(": r"\.at\(", "champ de classe": r"^\t\t(static\s+)?\w+\s*=\s*[^=>].*;$", "innerHTML": r"innerHTML", "input HTML": r"[\"']input[\"']", "adresse reseau": r"https?://[^\s\"']+"}.items():
    m = [js[max(0, x.start() - 30):x.end() + 40].replace("\n", " ") for x in re.finditer(r, nu, flags=re.M)] and sorted({x.group(0)[:90] for x in re.finditer(r, nu, flags=re.M)})
    if m: print("JS ", nom, ":", m[:6])
for nom, r in {"grid": r"grid", "gap": r"\bgap\b", "inset": r"\binset\b(?!\s*\d)", ":is": r":is\(", "variables": r"var\(|--\w", "clamp/min/max": r"\b(clamp|min|max)\("}.items():
    if re.search(r, css): print("CSS", nom, ":", re.findall(r".*" + r + ".*", css)[:3])
print("controle de compatibilite fini :", len(js), "octets JS,", len(css), "octets CSS,", len(html), "octets HTML")
