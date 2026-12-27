# -*- coding: utf-8 -*-
"""sixieme passe sur le coffre : coins de la porte ronds, cartes tournees sur la grille des pixels, couture de la housse sans zigzag, fiche de parc degagee de la jupe, capuchon du chargeur lisse, eclairage et boitier de loquet ronds, plaque EPS lisible."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


# 1. cartes alignees
A = open(sys.argv[2], encoding="utf-8").read(); al = A[A.index("def aligne("):].rstrip() + "\n\n\n"
rem('''    p.uv = uv
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


def tetes(''', '''    p.uv = uv; aligne(p)
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


''' + al + '''def tetes(''')
# 2. coins de l'ouverture
rem("PAS_C = 6.2                                                                       # un point par sommet du contour : les coins sont ronds (avant : un sur deux, 15 degres par facette)", "PAS_C = 5.4                                                                       # un point par sommet du contour : les coins sont ronds")
rem("for a in (52, 18, -14, -46, -80, -116, -152)]", "for a in (52, 18, -14, -46, -80, -120)]")
rem('["cadre_porte_gris"] * 6 + ["cuivre"] * 3, True, [(i0, i1, 1, 7)', '["cadre_porte_gris"] * 5 + ["cuivre"] * 4, True, [(i0, i1, 1, 7)')
rem('(.262, .240), (.238, .228)], 28, "nickel", seuil=30); f = cercle(0, 0, .228, 28)', '(.262, .240), (.238, .228)], 24, "nickel", seuil=30); f = cercle(0, 0, .228, 24)')
rem('p += balaye(P, rn - .012, 8, "fuselage_ext")', 'p += balaye(P[::5], rn - .012, 8, "fuselage_ext")')
# 3. eclairage
rem('rect(3.85, 1.52, .55, pas=18)', 'rect(3.85, 1.52, .55, pas=11.25)'); rem('rect(3.52, 1.20, .42, pas=18)', 'rect(3.52, 1.20, .42, pas=11.25)')
# 4. plaque EPS sous le bandeau
rem('pose("coffre_eps", "SOUTE_ELEC", (12.70, 10.46, -82.9)', 'pose("coffre_eps", "SOUTE_ELEC", (12.70, 9.88, -82.2)')
# 5. goussets de la fourche
rem('"SOUTE_BARRE_FOURCHE", 1430, "rouge_peint", pas=.065,', '"SOUTE_BARRE_FOURCHE", 1430, "rouge_peint", pas=.05,')
# 6. boitier clair du loquet de trappe : grands coins ronds
rem('p += bloc(adouci(b, [.03, .07, .60, .60, .07, .03, .08, .08, .16, .16, .08, .08], 24), -.50', 'b = adouci(b, [0, 0, .60, .60] + [0] * 8, 11.25); p += bloc(adouci(b, [.03, .07] + [0] * (len(b) - 10) + [.07, .03, .08, .08, .16, .16, .08, .08], 30), -.50')
# 7. couture de la housse : on vient de la porte, la ligne ne saute plus au fond des plis
rem('def housses():\n', '''def devant(o, P):
    """premier point de l'objet rencontre en venant de la porte (vers -x), a chaque (y, a) de la ligne P ; la profondeur est lissee : une couture passe d'une crete a l'autre."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / .0254; t = BVHTree.FromPolygons(np.c_[co[:, 0], co[:, 2], -co[:, 1]].tolist(), [tuple(f.vertices) for f in me.polygons])
    h = [t.ray_cast(Vector((6.0, p[1], p[2])), Vector((-1, 0, 0)))[0] for p in P]; Q = np.array([list(q) for q in h if q is not None and q[0] > -2.2])
    for _ in range(6): Q[1:-1, 0] = .5 * Q[1:-1, 0] + .25 * (Q[:-2, 0] + Q[2:, 0])
    return Q


def housses():
''')
rem('RB.sur_maillage(o, np.array(souple([(.9, y, -a) for a, y in P], .34)), dehors=(1, 0, 0))', 'RB.sur_maillage(o, devant(o, np.array(souple([(.9, y, -a) for a, y in P], .34))), dehors=(1, 0, 0))')
# 8. fiche de parc : son nez passe dans la jupe sans la toucher (l'arrondi cuit melangeait les deux pieces)
rem('c = [S_(1.99, 2.92, 1.38), S_(2.03, 2.98, 1.43), S_(3.00, 2.98, 1.43),', 'c = [S_(1.99, 2.80, 1.18), S_(2.03, 2.86, 1.24), S_(3.00, 2.86, 1.24),')
# 9. capuchon du chargeur : un seul bord rond, sans gorge plus etroite que l'arrondi cuit
rem('(1.10, .455), (1.13, .475), (1.35, .475), (1.38, .445), (1.41, .475), (1.62, .475), (1.68, .44), (1.70, .30), (1.76, .27), (1.76, 0)], 24, "alu_poli_ext", seuil=30)', '(1.10, .44), (1.135, .475), (1.60, .475), (1.68, .43), (1.72, .33), (1.72, 0)], 24, "alu_poli_ext", seuil=30)')
rem('G.tore(1.84, .085, .022, 10, 5, "inox_poli")', 'G.tore(1.80, .085, .022, 10, 5, "inox_poli")'); rem('B.cable([(0, .05, 1.84), (.10, .38, 1.98)', 'B.cable([(0, .05, 1.80), (.10, .38, 1.96)')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
