def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("30_cadre.py")
t = rem(t, "p = p + file_(z, [(.10, -.84), (.10, -2.95), (.15, -2.95), (.15, -.84)], \"gris_boitier\")", "p = p + file_(z, [(.10, -.84), (.10, -2.17), (.225, -2.42), (.425, -2.61), (.71, -2.73), (.71, -2.68), (.45, -2.565), (.27, -2.39), (.15, -2.15), (.15, -.84)], \"gris_boitier\")          # il suit l'habillage par derriere")
ferme("30_cadre.py", t); print("ok")
