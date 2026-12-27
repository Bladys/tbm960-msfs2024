B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/"
f = B + "src/pieces_fus_cabine_parois.py"; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
r('PIED = [(0, 0), (.035, -.010), (.050, -.045), (.052, -.24)]\n', '''PIED = [(0, 0), (.030, -.026), (.062, -.012), (.105, .040), (.185, .072), (.270, .055), (.335, .004), (.365, -.060), (.370, -.24)]          # bourrelet couche au pied de la garniture, 8 mm de haut, 2 mm devant elle, apres un fin sillon [P] N960MR 08, Daher 11
H_PIED = .38                                       # le plan de la garniture s'arrete a cette hauteur au-dessus de la tablette ; le bourrelet finit a .01 d'elle\n''')
r('u_tab = u_y(lambda a: y_tab(a) + .02)', 'u_tab = u_y(lambda a: y_tab(a) + H_PIED)')
compile(s, f, "exec"); open(f, "w", encoding="utf-8", newline="\n").write(s); print("ok")
