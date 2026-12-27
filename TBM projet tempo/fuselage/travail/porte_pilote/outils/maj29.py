def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("70_details.py")
t = rem(t, "14, \"noir_mat\", ferme=True, seuil=40).T(M)\n    M = sur_cadre(s_y(2.35, False), -2.90)", "14, \"noir_mat\", ferme=True, seuil=40).T(M); nb = M[:3, 2]\n    M = sur_cadre(s_y(2.35, False), -2.90)")
i0 = t.index("    A, B_ = MV.CORDON; k = B_ - A; m = ["); i1 = t.index("nom=\"PP_CORDON\"")
t = t[:i0] + '''    # cordon : trace porte ouverte (abscisse vers la porte, hauteur du cote de la baie), il sort de sa bague et passe par-dessus l'arete de l'encadrement ; ramene porte fermee par l'inverse de l'etirement
    A, B_ = MV.CORDON; Mo = F.etire(A, B_, A, F.applique(F.matrice(*F.AXES["PORTE_PILOTE"]), B_[None])[0]); b = F.applique(Mo, B_[None])[0]; u = _n(b - A); h = _n(nb - (nb @ u) * u); lg = float(np.linalg.norm(b - A))
    p = X.balaye(np.array([A + x * u + y * h for x, y in ((-.03, -.17), (.06, .0), (.22, .125), (1.6, .29), (2.45, .405), (2.66, .42), (2.9, .405), (4.0, .235), (lg, 0))]), .11, 10, "gaine_verte"); p.v = F.applique(np.linalg.inv(Mo), p.v)
    L.append(dict(p=X.lisse(p, 150), ''' + t[i1:]
ferme("70_details.py", t); print("ok")
