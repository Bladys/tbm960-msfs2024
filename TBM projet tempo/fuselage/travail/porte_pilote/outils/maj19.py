from rempl import rempl
rempl("70_details.py", [("MV.BOUTON[2] + c * l), n=(-1.0, 0, 0)", "MV.BOUTON[2] + c * (l - .012)), n=(-1.0, 0, 0)")])
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/dessins_fus_porte_pilote.py"; t = open(f, encoding="utf8").read()
def r(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)
r("t.poly([(-s * l / 2, h / 2), (s * l / 2, h / 2), (s * l / 2, -h / 2 + .014)], rouge)", "t.poly([(-s * l / 2, h / 2), (s * (l / 2 + .02), h / 2), (s * (l / 2 + .02), -h / 2 + .014), (s * (l / 2 - .006), -h / 2 + .014)], rouge)")
compile(t, f, "exec"); open(f, "w", encoding="utf8", newline="\n").write(t); print("ok")
