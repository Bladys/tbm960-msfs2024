# -*- coding: utf-8 -*-
"""Ajoute a la tablette le bouton Zoom : un appui pour la voir en grand, un autre pour revenir a la vue d'avant.
usage : ajoute_zoom.py <dossier>   : celui des morceaux source (1_base.js et 4_instrument.js), ou celui d'une page construite (TBM960_Tablette.js). S'arrete si c'est deja fait ou si un repere manque."""
import os, sys
D = sys.argv[1]; SEUL = "TBM960_Tablette.js"; NOMS = {"1_base.js": SEUL, "4_instrument.js": SEUL} if os.path.exists(os.path.join(D, SEUL)) else {f: f for f in ("1_base.js", "4_instrument.js")}
F = {f: open(os.path.join(D, f), encoding="utf-8", newline="").read() for f in set(NOMS.values())}
N = {f: "\r\n" if "\r\n" in s else "\n" for f, s in F.items()}; F = {f: s.replace("\r\n", "\n") for f, s in F.items()}
assert "agrandir()" not in F[NOMS["4_instrument.js"]], "bouton Zoom deja la"
def r(f, a, b):
    f = NOMS[f]
    assert F[f].count(a) == 1, (f, F[f].count(a), a[:90]); F[f] = F[f].replace(a, b)
r("1_base.js", 'page: [PRE + "TAB_PAGE", "number", 10],\n', 'page: [PRE + "TAB_PAGE", "number", 10],\n\t\t/* vue du poste choisie dans le jeu : type (1 pilote, 2 instruments), puis rang */\n\t\tvueType: ["CAMERA VIEW TYPE AND INDEX:0", "number", 3], vueRang: ["CAMERA VIEW TYPE AND INDEX:1", "number", 3],\n')
r("1_base.js", 'const COMMUN = ["visible", ', 'const COMMUN = ["vueType", "vueRang", "visible", ')
r("4_instrument.js", 'new Bouton(h, 866, 5, 352, 60, "alarmes", "", () => this.ouvrir(1), "puceAlarme");', 'new Bouton(h, 866, 5, 270, 60, "alarmes", "", () => this.ouvrir(1), "puceAlarme", "t24");\n\t\t\tthis.loupe = new Bouton(h, 1146, 5, 146, 60, "zoom", "Zoom", () => this.agrandir());')
r("4_instrument.js", 'new Bouton(h, 1234, 5, 214, 60, "ranger", "Stow", () => this.ranger(), "ranger");', 'new Bouton(h, 1302, 5, 146, 60, "ranger", "Stow", () => this.ranger(), "ranger");')
r("4_instrument.js", '\t\tranger() { this.ecrireTab("TAB_VISIBLE", "visible", 0); }\n', '''\t\tranger() { if (this.enGrand()) { this.agrandir(); } this.ecrireTab("TAB_VISIBLE", "visible", 0); }
\t\t/* la vue rapprochee de la tablette est la septieme vue d'instrument de cameras.cfg : type 2, rang 6 */
\t\tenGrand() { return Math.round(this.V.vueType) === 2 && Math.round(this.V.vueRang) === 6; }
\t\tagrandir() {
\t\t\tconst grand = this.enGrand();
\t\t\tif (!grand) { this.vueAvant = this.V.vueType > 0 ? [Math.round(this.V.vueType), Math.round(this.V.vueRang)] : [1, 1]; }
\t\t\tconst v = grand ? this.vueAvant || [1, 1] : [2, 6];
\t\t\tecrire("CAMERA VIEW TYPE AND INDEX:0", "number", v[0]);
\t\t\twindow.setTimeout(() => ecrire("CAMERA VIEW TYPE AND INDEX:1", "number", v[1]), 120);
\t\t}
''')
r("4_instrument.js", '\t\t\tif (n % 2 === 0) { this.montrer(); }\n\t\t\tif (!this.affiche) { return; }\n', '\t\t\tif (n % 2 === 0) { this.montrer(); }\n\t\t\tif (!this.affiche) { return; }\n\t\t\tif (n % 3 === 0) { const g = this.enGrand(); this.loupe.mettre(g ? "Back" : "Zoom", g ? "choisi" : ""); }\n')
for f, s in F.items():
    p = os.path.join(D, f); open(p + ".neuf", "w", encoding="utf-8", newline="").write(s.replace("\n", N[f])); os.replace(p + ".neuf", p)
print("bouton Zoom ajoute dans", D)
