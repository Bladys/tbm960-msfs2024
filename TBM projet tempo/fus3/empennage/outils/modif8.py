import io
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read()
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("        a = np.linspace(a0, a1, max(4, int(abs(a1 - a0) / 4) + 1)); a = np.r_[a[0], a[0] - (1.4 if a0 > -300 else .25), a[1:-1], a[-1] + (.25 if a0 > -300 else .7), a[-1]]; k = np.interp(-a, [273.95, 275.35]",
  "        a = np.r_[a0, a0 - 1.4, np.linspace(a0, a1, 11)[1:-1], a1 + .25, a1] if a0 > -300 else np.r_[a0, a0 - .25, VIS_QUILLE[:, 1], a1 + .7, a1]; k = np.interp(-a, [273.95, 275.35]")      # un rang a chaque vis : elle s'appuie sur la face, quelle que soit la coupe des quadrilateres
r("""    \"\"\"raccord de pied, dehors : pan oblique du ventre au haut de la partie plane, coupé d'une petite marche ; il porte les vis de la porte de visite [""", """    \"\"\"raccord de pied, dehors : pan oblique du ventre au haut de la partie plane, coupé d'une petite marche ; il porte les vis de la porte de visite, une par rang [""")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("fait")
