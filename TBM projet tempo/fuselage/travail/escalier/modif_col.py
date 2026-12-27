f="poser_pieces.py"; s=open(f,encoding="utf8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
# col : crete plus haute, oeil un peu plus epais au-dessus du pivot
r('''    A, d = K.R_RAC, -TT; o = np.array([math.cos(math.radians(8.4)), math.sin(math.radians(8.4))]); c0 = K.R_P + .60 * o
    C = np.vstack([[A - .30 * d, A + .0 * d, A + .30 * d], [(24.93, 9.095), (24.50, 9.235), (24.10, 9.312), (23.70, 9.337)], [c0]]); t''','''    A, d = K.R_RAC, -TT; o = np.array([math.cos(math.radians(13)), math.sin(math.radians(13))]); Pm = K.R_P + .035 * np.array([-o[1], o[0]]); c0 = Pm + .60 * o      # l'oeil est un peu plus epais au-dessus du pivot
    C = np.vstack([[A - .30 * d, A + .0 * d, A + .30 * d], [(24.95, 9.150), (24.50, 9.320), (24.10, 9.395), (23.70, 9.405)], [c0]]); t''')
r("np.linspace(t[1] + 1.50, t[-1], 4)[1:]]","np.linspace(t[1] + 1.50, t[-1], 5)[1:]]")
r("w = lambda q: min(max((q - t[1] - .12) / 1.38, 0), 1)","w = lambda q: min(max((q - t[1] - .12) / 1.20, 0), 1)")
r("r = .455 if l < t[1] - .1 else .474 if l < t[1] else .486; h","r = .455 if l < t[1] - .1 else .474 if l < t[1] else .486 + .029 * w(l); h")
r("arc(K.R_P, y, a0 + 270, a0 + 90, 14)","arc(Pm, y, a0 + 270, a0 + 90, 14)")
# support, platine et potence
i=s.index("    noir = noir + dalle([(24.44, 8.30)"); j=s.index("    B = lambda p, q: q.T(tra(*p, 0)); axe")
s=s[:i]+'''    noir = noir + dalle([(23.83, 8.17), (24.02, 8.10), (24.60, 8.14), (24.72, 8.28), (24.72, 9.15), (23.50, 9.62)] + arc(P, .50, 78, 262, 10) + [(22.65, 8.61), (22.90, 8.49), (23.25, 8.39), (23.59, 8.30)], z(-196.06), z(-196.29), .04, 0, [], NOIR)      # support du col
    noir = noir + dalle([(24.60, -1.75), (24.54, .20), (24.47, 2.30), (23.87, 2.30), (23.78, 2.26), (23.74, 2.17), (23.72, -.98), (23.69, -1.07), (23.60, -1.14)] + arc(I, .47, 72, 252, 10) + [(22.58, -1.76), (23.41, -2.01), (23.46, -1.80)], z(-196.04), z(-196.20), .025, .025, [], NOIR)      # platine et sa potence, d'une seule tole
    rd = lambda x, y, za, d: tige(z(za), z(za) + .035, d / 2, 16, LAITON, .01).T(tra(x, y, 0)); hx = lambda x, y, za, pl, h, fin, a: ecrou(pl, h, fin, .035).T(tra(x, y, z(za)) @ rot("Z", a))
    vis = vis + rd(24.21, 1.90, -196.19, .46) + hx(24.21, 1.90, -196.22, .34, .12, LAITON, 12) + rd(24.22, -.11, -196.19, .46) + hx(24.22, -.11, -196.22, .34, .12, LAITON, 25)      # platine : deux vis a rondelle
    vis = vis + hx(25.06, -.12, -196.03, .36, .13, LAITON, 5) + tete(.21, .055, "six", VIS, 14, bombe=.5).T(tra(24.42, -1.41, z(-196.195))) + tete(.20, .015, "rien", "anodise_noir", 12).T(tra(25.04, -1.03, z(-196.03)))      # sur la bande : vis et rivet ; petite vis du bas
    vis = vis + hx(24.48, 8.46, -196.28, .32, .10, VIS, 8) + rd(23.72, 8.52, -196.28, .42) + hx(23.72, 8.52, -196.31, .32, .10, VIS, 20)      # support du col
'''+s[j:]
s=s.replace('"""Sur le montant avant (FUSELAGE) : support du col, platine a cinq vis et potence qui porte le pivot de la barre [P] N330KT, N2PD.','"""Sur le montant avant (FUSELAGE) : support du col, platine a cinq vis (une vis et un rivet sont sur la bande noire) et potence qui porte le pivot de la barre [P] N330KT, N2PD.')
open(f,"w",encoding="utf8").write(s); print("ok")
