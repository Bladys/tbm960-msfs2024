p=open("prepare.py",encoding="utf8").read(); i=p.index(' ("def paroi(r):')
N=[]
def r(a,b): N.append(" (%r,\n  %r),\n"%(a,b))
# D : bas avant, une seule levre continue
r('''    """entaille sous le renfoncement : la palette du marchepied replie y passe"""
    x, y, a = P.T; return np.maximum(np.maximum(np.abs(a + 121.2) - 2.12, y + 9.84), 21.12 - x)
''','''    """bord bas du panneau avant, droit d'un bout a l'autre a -10.0 : il passe .11 in au-dessus de la palette du marchepied replie"""
    return P[:, 1] + 10.0
''')
r('''    for g in LOGE_BAS + [f_palette]: f = np.maximum(f, -g(P))
''','''    f = i2(f, -f_palette(P), .12)
    for g in LOGE_BAS: f = np.maximum(f, -g(P))
''')
r(", (lambda P: f(P, 6), f_palette, 0)]","]")
# E : niche a coins ronds, plaque basse
r("c = i2(i2(i2(A_MP - a, y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - X_ALCOVE, .10)","c = i2(i2(i2(i2(A_MP - a, lv - y, .42), y - yb, .05), i2(a + 119.1 + .173 * y, lv - y, .42), .02), x - X_ALCOVE, .10)")
r('''    """plaque argentee au fond de l'alcove ou se range le marchepied : tole plate polie a coins ronds, posee a plat, quatre vis [P] ref_t980_bas (N330KT) [O] fait 79"""''','''    """fond de la niche ou se range le marchepied : haut sombre, bande basse de metal brosse terne, au bord inferieur brillant, sans vis en facade [P] ref_t980_bas (N330KT) [O] fait 79"""''')
r("(X_ALCOVE, -1.50, -122.38)","(X_ALCOVE, -1.60, -122.05)")
r('p = X.bloc(X.rect(4.86, 3.24, .32, pas=22), -.03, .062, .022, "alu_poli_ext") + tetes(np.eye(4), [(x, y, .058) for x in (-2.12, 2.12) for y in (-1.30, 1.30)], .115, "visserie", 10)','p = X.bloc(X.rect(4.90, 1.50, .16, cy=-.75, pas=30), -.03, .075, .022, "z_alu_rail") + X.bloc(X.rect(4.70, .10, .045, cy=-1.44, pas=45), .05, .125, .02, "alu_poli_ext") + X.bloc(X.rect(4.96, 1.90, .10, cy=.92, pas=45), -.03, .020, .008, "noir_mat")')
r("Plaque argentée au fond de l'alcôve où se range le marchepied : tôle plate polie, quatre vis","Fond de la niche où se range le marchepied : haut sombre, bande basse en métal brossé terne au bord brillant")
# F, I, J, K, L
r('file_(s, PR, "cadre_porte_gris", True), 85), nom="PP_JOINT_TUBE"','file_(s, PR, "fonte_grise", True), 85), nom="PP_JOINT_TUBE"')
r("+ rainure_av() + rainure_acc(), ","+ rainure_av(), ")
r("RB.ruban(P, N, PLI_CUIR, section=RB.plat(.045), leve=.009)","RB.ruban(P, N, PLI_CUIR, section=RB.plat(.045), leve=-.045)")
r('anneau_(R["anneau"], .12); tamis(R["anneau"], ','anneau_(R["anneau"] @ tra(0, 0, -ENF_VU), .12); tamis(R["anneau"] @ tra(0, 0, -ENF_VU), ')
r("TROUS_BAS.append(fente_(M, 2 * AN_T + .46, 2 * AN_T + .46, .20)); TROUS_BAS.append(fente_(M, 2 * AN_R + .06, 2 * AN_R + .06, 0.0))","TROUS_BAS.append(fente_(M, 2 * AN_T + .46, 2 * AN_T + .46, .20 + ENF_VU)); TROUS_BAS.append(fente_(M, 2 * AN_R + .13, 2 * AN_R + .13, ENF_VU))")
r("ENF_AN = .16  ","ENF_VU = .095                                                                        # l'anneau de la porte est noye d'autant dans son logement : sa tranche claire ne depasse plus du bord, vue de la cabine\nENF_AN = .16  ")
r('an(0, .126), an(.009, .148), an(.026, .162), an(.050, .168)]), "chrome"), 42)','an(0, .100), an(.012, .130), an(.036, .154), an(.070, .167), an(.110, .171)]), "inox"), 42)')
r("(zm + .085, .82, .90, 1), (zm + .03, .885, .90, 1), (zm + .008, .94, .94, 1)","(zm + .115, .80, .92, 1), (zm + .080, .865, .92, 1), (zm + .038, .915, .93, 1), (zm + .008, .935, .94, 1)")
r("lame plate a bouts ronds, plus large vers l'axe : face miroir, chanfrein poli","lame plate a bouts ronds, plus large vers l'axe : face satinee, arete ronde")
r("f = c2(f, bout_acc(P), .05)","f = i2(f, bout_acc(P), .30)")
r(", (lambda P: f(P, 5), bout_acc, .05)","")
# mailles plus fines sur les bords vus
r("np.where(bord_vif(P, lambda q: f_bas(q, 4), f_poche, CH_BAS), .5, 1.0)","np.where(bord_vif(P, lambda q: f_bas(q, 4), f_poche, CH_BAS), .5, np.where(bord_voyant(P, [_REP['anneau']], AN_R + .065, f_bas), .35, np.where(chant_vu(P, False), .55, 1.0)))")
r("def cache_haut(","def chant_vu(P, clair): r = REL(P); t = tronc(r, clair); return (np.maximum(np.abs(t[0]), np.abs(t[1])) < .42) & ((P[:, 1] < -6.0) | (P[:, 2] < -139.0))          # tournant de la face vers le chant, en bas et a l'arriere\n\n\ndef cache_haut(")
r("def x_fond(a): return np.interp(a, [-141.0, -136.0, -132.4, -125.0, -116.0], [24.05, 23.92, 23.74, 23.66, 23.45])","def x_fond(a): return pch(a, [(-141.0, 24.05), (-136.0, 23.92), (-132.4, 23.74), (-125.0, 23.66), (-116.0, 23.45)])")
r("np.interp(a, [-141.0, -132.0, -127.0, -122.0, -118.5], [23.0, 22.95, 22.87, 22.6, 22.3])","pch(a, [(-141.0, 23.0), (-132.0, 22.95), (-127.0, 22.87), (-122.0, 22.6), (-118.5, 22.3)])")
r("def AV_ACC(a): return np.interp(a, [-131.0, -125.0, -121.0, -119.8], [.10, .24, .24, .34])","def AV_ACC(a): return pch(a, [(-131.0, .10), (-125.0, .24), (-121.0, .24), (-119.8, .34)])")
r(".75, 1.0))), 50.0, exactes_(f_acc)), nom=\"PP_ACCOUDOIR\"",".75, 1.0))), 50.0, normales_dessus(exactes_(f_acc))), nom=\"PP_ACCOUDOIR\"")
r(", 50.0, exactes_(f_bas)), nom=\"PP_GARNITURE_BAS\"",", 50.0, normales_reperes(exactes_(f_bas), f_bas, ('voyant_levier',))), nom=\"PP_GARNITURE_BAS\"")
p=p[:i]+"".join(N)+p[i:]
p=p.replace(".55, np.where(conge_paroi(P), .925, 1.0)))))\")",".55, np.where(chant_vu(P, True), .5, np.where(conge_paroi(P), .925, 1.0))))))\")"); open("prepare.py","w",encoding="utf8").write(p)
