# -*- coding: utf-8 -*-
"""ajoute_messages.py dossier (qui contient source/) : pose dans la page de la tablette ce que la relecture de la 0.7.0 a demande : message du filtre, alertes d'entretien, rouge tenu jusqu'au retour dans la plage normale. S'arrete si un endroit a change."""
import sys, os
D = sys.argv[1].rstrip("/\\") + "/source/"
def pose(f, L):
    s = open(D + f, encoding="utf-8", newline="").read()
    for a, b in L:
        assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(D + f + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(D + f + ".neuf", D + f); print(f, len(L), "endroits")
import re
s = open(D + "1_base.js", encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; assert "casFiltre" not in s, "deja fait"
com = s[s.index("const COMMUN = ["):]; com = com[:com.index("]")]; U = [u for u in ("uPneuN", "uPneuG", "uPneuD", "uFreinG", "uFreinD", "uBatt", "uDemar", "uBougies", "uFiltre", "uHydrau", "uCompr", "uChaud", "uHelice") if '"%s"' % u not in com]
for u in U: assert re.search(r"\b%s: \[" % u, s), "variable sans lecture : " + u
pose("1_base.js", [('\t\tcasChip: [PRE + "CAS_CHIP", "number", 5],', '\t\tcasChip: [PRE + "CAS_CHIP", "number", 5],' + nl + '\t\tcasFiltre: [PRE + "CAS_FILTRE", "number", 5],'),
                   ('"casFadec", "casChip",', '"casFadec", "casChip", "casFiltre", ' + ", ".join('"%s"' % u for u in U) + ",")])
pose("2_calculs.js", [('\t\t{ cle: "casChip", t: { 2: "CHIP" }, s: "Metallic chips in the engine oil" },', '\t\t{ cle: "casChip", t: { 2: "CHIP" }, s: "Metallic chips in the engine oil" },' + nl + '\t\t{ cle: "casFiltre", t: { 3: "FUEL CLOGGING", 2: "FUEL CLOGGING" }, s: "Fuel filter clogged, bypassed" },'),
    ('\t\treturn r.map((a, i) => { a.i = i; return a; }).sort((a, b) => b.n - a.n || a.i - b.i);' + nl + '\t}' + nl + nl + '\t/* ============================== 7.',
     nl.join(['\t\t/* entretien : bientot a faire en blanc, hors d\'usage en ambre. 1 = huile et 7 = filtre ont leur propre message */',
              '\t\tPIECES.forEach(p => {', '\t\t\tconst u = p.n > 1 && p.n !== 7 ? usureDe(p, V) : 0;',
              '\t\t\tif (u >= USURE_FAIRE) { aj(u >= 100 ? 2 : 1, "MAINTENANCE", p.nom.replace(/ {2}.*$/, "").replace(", 100 h", "") + (u < 100 ? " due soon" : p.n === 5 ? " dead: no start" : p.n === 4 && V.parc < 0.5 ? " dead: use GPU" : p.n === 8 || p.n === 10 ? " inspection overdue" : p.n === 9 ? " wash overdue" : " worn out")); }',
              '\t\t});', '\t\treturn r.map((a, i) => { a.i = i; return a; }).sort((a, b) => b.n - a.n || a.i - b.i);', '\t}', '', '\t/* ============================== 7.']))])
pose("3_pages.js", [('\tfunction couleursMoteur(V) {' + nl + '\t\tconst depart = etatFadec(V) === 3 || V.ng < 50, tourne = V.feu > 0.5 && V.ng > 50, q = {};' + nl + '\t\tq.couple = V.couple > 118 || V.trq103 >= 20 ? "rouge" : V.couple > 103 ? "ambre" : V.couple > 1 ? "vert" : "blanc";' + nl,
     '\tlet rougeCouple = false;        /* une fois rouge, une valeur le reste jusqu\'a son retour dans la plage normale [O 2.8] */' + nl + '\tfunction couleursMoteur(V) {' + nl + '\t\tconst tourne = V.feu > 0.5 && V.ng > 50, q = {};' + nl + '\t\trougeCouple = V.couple > 118 || V.trq103 >= 20 || (rougeCouple && V.couple > 103);' + nl + '\t\tq.couple = rougeCouple ? "rouge" : V.couple > 103 ? "ambre" : V.couple > 1 ? "vert" : "blanc";' + nl),
    ('\t\tq.itt = depart ? (V.itt > 1000 || V.itt900 >= 5 || V.itt850 >= 20 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc") : (V.itt > 900 || V.itt850 >= 20 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc");',
     '\t\tq.itt = V.casItt > 2.5 ? "rouge" : V.itt > 850 ? "ambre" : V.itt >= 400 ? "vert" : "blanc";'),
    ('\t\tq.ng = V.ng > 104.3 || V.ng104 >= 20 ? "rouge" : V.ng > 104 ?', '\t\tq.ng = V.casNg > 2.5 ? "rouge" : V.ng > 104 ?'),
    ('\t\tq.regime = V.regime >= 2100 || V.np2030 >= 20 ? "rouge" : V.regime > 2030 ?', '\t\tq.regime = V.casProp > 2.5 ? "rouge" : V.regime > 2030 ?')])
