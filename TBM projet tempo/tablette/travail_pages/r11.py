import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2"
def retouche(nom, liste):
    f = S / nom; t = f.read_text(encoding="utf-8")
    for a, b in liste:
        assert t.count(a) == 1, (nom, t.count(a), a[:110]); t = t.replace(a, b)
    n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(nom, len(t))
retouche("source/3c_perfs.js", [
 ("""			let mot = "", ton = "";
			if (X.manque.length""", """			/* la marge affichee est la difference des deux nombres affiches : le pilote peut la refaire. Le verdict, lui, garde les valeurs exactes */
			const pas = metres() ? 5 : 10, vu50 = bon ? pas * Math.ceil(nLongueur(R.d50) / pas - 1e-6) : 0, juge = !bon || R.marge === null ? "" : R.marge < 0 ? "court" : R.marge < 0.15 * R.d50 ? "juste" : "bon",
				ecart = juge ? Math.round(nLongueur(R.longueur)) - vu50 : 0, marge = juge === "court" ? Math.min(-1, ecart) : Math.max(0, ecart), brut = Math.floor(marge / vu50 * 100), pourcent = juge === "bon" ? Math.max(15, brut) : juge === "juste" ? Math.min(14, brut) : brut;
			let mot = "", ton = "";
			if (X.manque.length"""),
 ("""mot = "Runway OK, margin " + milliers(Math.floor(nLongueur(R.marge))) + " " + uniteLongueur() + " (+" + Math.floor(R.margePourcent) + "%)";""", """mot = "Runway OK, margin " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%)";"""),
 ("""mot = "Short margin: " + milliers(Math.floor(nLongueur(R.marge))) + " " + uniteLongueur() + " (+" + Math.floor(R.margePourcent) + "%), below 15%";""", """mot = "Short margin: " + milliers(marge) + " " + uniteLongueur() + " (+" + pourcent + "%), below 15%";"""),
 ("""			else { mot = reste.shift(); ton = "rouge"; }
			this.bandeau""", """			else { mot = reste.shift(); ton = "rouge"; if (juge === "court") { mot = "Runway too short by " + milliers(-marge) + " " + uniteLongueur(); } }
			this.bandeau"""),
 ("""				["Margin", bon && R.marge !== null ? milliers(Math.floor(nLongueur(R.marge))) : null, bon && R.marge !== null ? u + ", " + (R.marge < 0 ? "" : "+") + Math.floor(R.margePourcent) + "%" : u, bon && R.marge !== null ? ({ bon: "vert", juste: "ambre" }[R.marge < 0 ? "" : R.marge < 0.15 * R.d50 ? "juste" : "bon"] || "rouge") : "blanc"],""",
  """				["Margin", juge ? milliers(marge) : null, juge ? u + ", " + (marge < 0 ? "" : "+") + pourcent + "%" : u, { bon: "vert", juste: "ambre", court: "rouge" }[juge] || "blanc"],"""),
 ("""			/* resultats : distances arrondies vers le haut, marges vers le bas */""", """			/* resultats : distances arrondies vers le haut */"""),
])
