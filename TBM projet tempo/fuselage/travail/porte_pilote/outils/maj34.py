P = "../../../src/dessins_fus_porte_pilote.py"; t = open(P, encoding="utf-8").read()
a = "else: t.poly(sec(1.03, r0 + .01, 71.6, 108.4), rouge)          # base du triangle rouge, dont le reste est sur la cuvette du bouton"
b = "else: t.poly([pt(r0 + .01, 73.5 + 35.4 * k / 30) for k in range(31)] + [pt(1.03, 106.65 - 30.55 * k / 30) for k in range(31)], rouge)          # base du triangle rouge, dont le reste est sur la cuvette du bouton ; ses bouts prolongent les flancs du triangle"
assert t.count(a) == 1; open(P, "w", encoding="utf-8", newline="\n").write(t.replace(a, b)); print("ok")
