# Retouches de 3a_saisie.js et 3_pages.js : numeros de page, page Masse ; les pages Performances et Reglages partent dans leurs propres morceaux.
import pathlib, os
S = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "source"
def ecrire(f, t): n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print(f.name, len(t))
def retouche(t, liste):
    for avant, apres in liste:
        assert t.count(avant) == 1, (t.count(avant), avant[:100]); t = t.replace(avant, apres)
    return t
f = S / "3a_saisie.js"
ecrire(f, retouche(f.read_text(encoding="utf-8"), [('(this.texte === "0" && t !== "." ? "" : this.texte)', '(!this.o.code && this.texte === "0" && t !== "." ? "" : this.texte)')]))
f = S / "3_pages.js"; t = f.read_text(encoding="utf-8")
coupe = t.index("	/* ---------- 7. Performances ---------- */"); t = t[:coupe].rstrip() + "\n"
g0, g1 = t.index("			const g = carte(r, 576, 0, 644, 560, \"C.G. envelope, % MAC\")"), t.index("			const t = carte(r, 576, 576, 644, 288);")
t = t[:g0] + """			this.env = new Enveloppe(carte(r, 576, 0, 644, 560, "C.G. envelope, % MAC"), 92, 56, 528, 440, 642, 558, true);
			this.pSans = this.env.point("point-vide", 9);
			this.pTotal = this.env.point("point", 12);

""" + t[g1:]
t = retouche(t, [
 ('"accueil-moteur", "Engine", () => T.ouvrir(2)', '"accueil-moteur", "Engine", () => T.ouvrir(PAGE.moteur)'),
 ('"accueil-perfs", "Takeoff", () => T.ouvrir(7)', '"accueil-perfs", "Performance", () => T.ouvrir(PAGE.perfs)'),
 ('"Go to Service page", () => T.ouvrir(5)', '"Go to Service page", () => T.ouvrir(PAGE.entretien)'),
 ("/* ---------- 2. Moteur et FADEC ---------- */", "/* ---------- 3. Moteur et FADEC ---------- */"),
 ("/* ---------- 3. Carburant et masse ---------- */", "/* ---------- 4. Carburant et masse ---------- */"),
 ("/* ---------- 4. Au sol ---------- */", "/* ---------- 5. Au sol ---------- */"),
 ("/* ---------- 5. Entretien ---------- */", "/* ---------- 6. Entretien ---------- */"),
 ("/* ---------- 6. Vibrations et efforts ---------- */", "/* ---------- 7. Vibrations et efforts ---------- */"),
 ('			const s = carte(r, 0, 266, 560, 598, "Payload");\n', '			const s = carte(r, 0, 266, 560, 598, "Payload");\n			new Bouton(s, 296, 6, 244, 60, "masse-repartir", "Smart loading", () => T.charger("avion", TOUT), "", "t26");\n'),
 ("large ? 20 : i % 2 ? 284 : 20, 52 + rangee * 72, large ? 516 : 252, 64);", "large ? 20 : i % 2 ? 288 : 20, 74 + rangee * 67, large ? 520 : 252, 60);"),
 ('etiquette(e, "t24 leg g", 14, 0, 190, 60, p.nom);', 'etiquette(e, "t24 leg g", 14, 0, 190, 56, p.nom);'),
 ('large ? 330 : 100, 0, large ? 166 : 136, 60)', 'large ? 334 : 100, 0, large ? 166 : 136, 56)'),
 ('b(20, 426, 120, "moins"', 'b(20, 420, 120, "moins"'), ('new Texte(s, "t40 gras c", 146, 426, 268, 68)', 'new Texte(s, "t40 gras c", 146, 420, 268, 68)'), ('b(420, 426, 120, "plus"', 'b(420, 420, 120, "plus"'),
 ('b(20, 508, 168, "vide"', 'b(20, 504, 168, "vide"'), ('b(196, 508, 168, "adulte"', 'b(196, 504, 168, "adulte"'), ('b(372, 508, 168, "maxi"', 'b(372, 504, 168, "maxi"'),
 ("""			const tr = (g, m) => "translate(" + this.px(borner(g, 12, 38)).toFixed(1) + " " + this.py(borner(m, 4400, 7800)).toFixed(1) + ")";
			this.pTotal.mettre(tr(C.cg, C.total));
			this.pSans.mettre(tr(C.cgSans, C.sans));
			this.trajet.mettre("M" + this.px(borner(C.cg, 12, 38)).toFixed(1) + " " + this.py(borner(C.total, 4400, 7800)).toFixed(1) + "L" + this.px(borner(C.cgSans, 12, 38)).toFixed(1) + " " + this.py(borner(C.sans, 4400, 7800)).toFixed(1));
			this.pEtat.mettre(L.length ? "hors" : "bon");
""", """			this.env.placer(this.pTotal, C.cg, C.total);
			this.env.placer(this.pSans, C.cgSans, C.sans);
			this.env.trajet([[C.cg, C.total], [C.cgSans, C.sans]]);
			this.pTotal.etat.mettre(L.length ? "hors" : "bon");
"""),
])
ecrire(f, t)
