def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("70_details.py")
t = rem(t, "k = bo.v[:, 2] > .2; bo.v[k, 2] -= .14 * np.clip((bo.v[k, 1] - y) / .9, 0, 1);", "ha = n == \"PP_PENE_HAUT\"; k = bo.v[:, 2] > .2; bo.v[k, 2] -= (.26 * np.clip((bo.v[k, 1] - .2) / .7, 0, 1) if ha else .14 * np.clip((bo.v[k, 1] - y) / .9, 0, 1));")
t = rem(t, ".T(M @ tra(x - .07, y + .86, .235) @ rot(\"X\", 90))", ".T(M @ tra(x - .07, y + .86, .125 if ha else .235) @ rot(\"X\", 90))          # gache du haut plus basse : la crete de la garniture passe a .3 de sa platine")
t = rem(t, "revolution([(-.05, .145), (-.05, .20), (.012, .20), (.022, .175), (.022, .145)], 14, \"noir_mat\", ferme=True, seuil=40)", "revolution([(-.05, .185), (-.05, .245), (.012, .245), (.022, .22), (.022, .185)], 14, \"noir_mat\", ferme=True, seuil=40)")
ferme("70_details.py", t); print("ok")
