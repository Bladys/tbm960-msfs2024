import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
for a, b in [("((149.2, 157.7), (160.65, 171.75), (172.05, 185.72), (187.08, 195.3))", "((148.72, 157.7), (160.65, 171.85), (171.95, 185.72), (187.08, 196.28))"),
    ("def joue(z0, z1, pattes, moyeux, vmax=99.0):\n    \"\"\"joue moulee : voile mince, rebord, nervures, moyeux ; pattes : tubes ronds vers l'avant\"\"\"", "def joue(z0, z1, pattes, moyeux, vmax=99.0, lisse_av=False):\n    \"\"\"joue moulee : voile mince, rebord, nervures, moyeux ; pattes : tubes ronds vers l'avant ; lisse_av : nervures derriere seulement [M] photo 2148706\"\"\""),
    ("tuple(q0 + w)], z0 + .8, z1 - .8, .02)", "tuple(q0 + w)], mi if lisse_av else z0 + .8, z1 - .8, .02)"),
    ("[((0, 0), 13.5, 26.5, 38.2, 16), ((101, 2), 12.6, 27.6, 37.4, 16)]).T(M), 32), nom=\"COMMANDE_JOUE_AV\"", "[((0, 0), 13.5, 26.5, 38.2, 16), ((101, 2), 12.6, 27.6, 37.4, 16)], lisse_av=True).T(M), 32), nom=\"COMMANDE_JOUE_AV\""),
    ("    b = b + (six_pans(12.5 * MM, 5 * MM, fin=\"cadmium_jaune\")).T(tr(101, 2, 27.7))", "    b = b + (hexa(8.5 * MM, 4.2 * MM, bout=2.5 * MM) + revolution([(-1.2 * MM, 0), (-1.2 * MM, 6.2 * MM), (.1 * MM, 6.2 * MM), (.1 * MM, 0)], 10, \"cadmium_jaune\")).T(tr(67, 21, 30.6))      # petit boulon au milieu du voile de la joue avant [M] photo 2148706\n    b = b + (six_pans(12.5 * MM, 5 * MM, fin=\"cadmium_jaune\")).T(tr(101, 2, 27.7))")]:
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
open(f, "w", encoding="utf-8").write(s)
