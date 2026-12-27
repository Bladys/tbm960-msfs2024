import io
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read()
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("boite((-.16, .16), (y(-359.8) - .23, y(-359.8) + .12), (-359.98, -359.62), \"peinture_blanche\", .05)", "boite((-.16, .16), (y(-360.2) - .30, y(-360.2) + .12), (-360.32, -360.08), \"peinture_blanche\", .05)")
r("repere((0, y(-360) - .125, -359.96), (0, -.05, -1), (1, 0, 0))", "repere((0, y(-360.3) - .185, -360.30), (0, -.05, -1), (1, 0, 0))")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("fait")
