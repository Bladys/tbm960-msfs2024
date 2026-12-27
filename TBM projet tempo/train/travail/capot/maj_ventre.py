S=open("ventre_nouveau.py",encoding="utf-8").read()
def r(a,b,n=1):
    global S
    assert S.count(a)==n,(S.count(a),a[:90]); S=S.replace(a,b)
r('SORTIE_X, SORTIE_A, SORTIE_R = 10.9, -68.4, 2.35 ','SORTIE_X, SORTIE_A, SORTIE_R = 11.4, -68.35, 2.42 ')
r('QUARTS = (-45.0, -53.3, -61.7, -70.2)','QUARTS = (-45.45, -53.3, -61.7, -70.2)')
r('VIS_SORTIE = ((9.10, -66.2), (9.10, -70.9), (13.15, -65.4), (13.25, -70.9))','VIS_SORTIE = ((9.3, -66.2), (9.2, -70.7), (13.4, -65.5), (13.6, -70.6))')
r('VIS_GOULOTTE = ((11.62, -44.3), (11.92, -45.3), (11.86, -46.3), (8.62, -47.0), (8.66, -48.3), (9.0, -49.5))','VIS_GOULOTTE = ((11.62, -44.3), (11.92, -45.3), (12.02, -46.4), (8.58, -46.9), (8.74, -48.2), (9.02, -49.28))')
i=S.index("S_GOUL = tuple("); j=S.index("def devant_joint(j):")
S=S[:i]+'''# Goulotte droite : tube rond, peint comme le ventre, qui sort par un trou ovale plus large que lui et pend vers l'arriere, coupe en biais.
# Cylindre ajuste aux contours de la photo de face (silhouettes et levre a 1,3 pixel pres) ; pente de 22 deg, saillie de 1,1 in et bord arriere confirmes par la vue de cote de N4MD, ou il est peint en dore comme le capot.
GOUL = dict(x=-10.37, a=-47.25, pente=22.0, lacet=-6.5, R=1.22, bout=.25, coupe=-19.5)
CONTOUR_GOUL = courbe([(x, A_S - a) for x, a in ((9.28, -43.85), (9.84, -44.12), (10.42, -44.2), (10.98, -44.4), (11.38, -44.85), (11.58, -45.6), (11.66, -46.6), (11.68, -47.6), (11.5, -48.6), (10.95, -49.14), (10.1, -49.28), (9.48, -49.1), (9.24, -48.6), (9.12, -47.6), (8.95, -46.8), (8.76, -45.9), (8.73, -44.9), (8.80, -44.2), (8.96, -43.93))], 3)      # (|x|, s)


'''+S[j:]
r('_perce(CONTOUR_GOULOTTE, -1)','_perce(CONTOUR_GOUL, -1)')
i=S.index("# goulotte droite : (|x| interieur"); j=S.index("def bord_ouverture():")
S=S[:i]+'''def goulotte_ventre():
    """Goulotte d'evacuation du cote droit : tube coupe en biais, embouche evasee dans le compartiment, volet papillon, platine et bride vissees au capot, bord arrondi du trou."""
    g = GOUL; th, ph = math.radians(g["pente"]), math.radians(g["lacet"]); u = np.array([math.sin(ph) * math.cos(th), -math.sin(th), -math.cos(ph) * math.cos(th)]); o = np.array([g["x"], y_bas(g["x"], A_S - g["a"]), g["a"]]); R, e = g["R"], .06
    b = norme(np.array([0, -1.0, 0]) + u[1] * u); l = np.cross(u, b); n = 44; F = np.linspace(0, 2 * math.pi, n, endpoint=False); k = math.tan(math.radians(g["coupe"]))
    anneau = lambda r, t, biais_=0.0: np.array([o + u * (t + biais_ * r * math.cos(q)) + r * (math.cos(q) * b + math.sin(q) * l) for q in F])
    T0 = ((-4.62, .24), (-4.56, .15), (-4.44, .05), (-4.25, 0), (-2.6, 0), (-1.0, 0)); p = tole([anneau(R + d, t) for t, d in T0] + [anneau(R, g["bout"], k)], [anneau(R + d - e, t + .03 * (d > 0)) for t, d in T0] + [anneau(R - e, g["bout"], k)], EXT, "noir_brillant", EXT, ferme=True)
    # volet papillon entrouvert, son axe et son levier
    c = o + u * -2.05; m = norme(math.cos(.95) * u + math.sin(.95) * b); p = p + revolution([(-.025, 0), (-.025, R - e - .05), (.025, R - e - .05), (.025, 0)], 30, "alu_brut").T(repere(c, m)) + tige(-R - .12, R + .34, .075, 10, "acier_usine").T(repere(c, l)) + bloc(enveloppe([(0, 0, .16), (.85, 0, .11)], 14), .20, .28, .02, "alu_brut").T(repere(c + l * R, l, -b))
    # platine collee sous la peau autour du trou, bride et ses deux jambes
    C = [tuple(q) for q in CONTOUR_GOUL]; P = [(x, min(s, A_S + 49.47)) for x, s in rentre(C, -.62)]; p = p + sur_ventre(extrusion(P, EP + .012, EP + .075, [rentre(C, -.03)], "composite_noir"), -1)
    t = -3.15; c = o + u * t; p = p + tube(-.22, .22, R - .01, R + .07, 36, "inox").T(repere(c, u))
    for s_ in (-1, 1):
        q = c + l * s_ * (R + .10); y0 = y_bas(q[0], A_S - q[2]) + EP + .06; p = p + boite((q[0] - .05, q[0] + .05), (y0, q[1] + .05), (q[2] - .20, q[2] + .20), "inox", .02) + bloc(rect(.62, .46, .06), 0, .06, .015, "inox").T(repere((q[0] + s_ * l[0] * .26, y0, q[2]), (0, 1, 0), (1, 0, 0))) + ecrou(.13, tige_=.06).T(repere((q[0] + s_ * l[0] * .36, y0 + .06, q[2]), (0, 1, 0)))
    # bord arrondi du trou
    p = p + sur_ventre(balaye(np.array([(x, s, .035) for x, s in C + C[:1]]), .045, 8, EXT, bouts=False, lg=30), -1); p.angle = 38.0; return p


'''+S[j:]
open("ventre_nouveau.py","w",encoding="utf-8",newline="\n").write(S)
Q=open("purges_nouveau.py",encoding="utf-8").read()
def r2(a,b):
    global Q
    assert Q.count(a)==1,(Q.count(a),a[:90]); Q=Q.replace(a,b)
r2('(-.02, .16), (-.02, .30), (.035, .30), (.055, .27), (.055, .165), (2.30, .145), (2.50, .145), (2.50, .10), (2.30, .10), (2.30, 0)], 16, n).T(au_ventre(14.18, -62.45))','(-.02, .16), (-.02, .23), (.035, .23), (.055, .205), (.055, .165), (1.95, .145), (2.10, .145), (2.10, .10), (1.95, .10), (1.95, 0)], 16, n).T(au_ventre(14.08, -62.4))')
Q=Q.replace("au_ventre(14.72, -63.6)","au_ventre(14.62, -63.6)").replace("au_ventre(14.62, -68.75)","au_ventre(14.60, -68.75)")
open("purges_nouveau.py","w",encoding="utf-8",newline="\n").write(Q)
P=open("patch1.py",encoding="utf-8").read()
a='''        v("CAPOT_INF", A_S - a, l_bas(x, A_S - a), -1, .15)
'''
assert P.count(a)==1
P=P.replace(a,'''        p["CAPOT_INF"] = p["CAPOT_INF"] + tete(.15).finition("noir_satin").T(repere(pt(A_S - a, l_bas(x, A_S - a), -1), normale(A_S - a, l_bas(x, A_S - a), -1)))
''')
open("patch1.py","w",encoding="utf-8",newline="\n").write(P)
