# -*- coding: utf-8 -*-
"""quatrieme passe sur l'issue de secours : faces plaquees contre le fond du logement retirees (budget : pas plus qu'au depart)."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


rem('b = tige(-1.52, 1.52, .17, 14, "acier_nu", .02)', 'b = tige(-1.52, 1.52, .17, 12, "acier_nu", .02)')
rem('p = p + X.bloc(X.rect(.52, 1.10, .08, q + s * .24, AXE_Y + .05, 90), -1.31, -1.20, .02, "alu_brut", .02) + extrusion(_rond(0, 0, .175, 6), -.03, .12, fin="cadmium_jaune")', 'p = p + _pose(X.bloc(X.rect(.52, 1.10, .08, q + s * .24, -(AXE_Y + .05), 90), 1.20, 1.31, .02, "alu_brut")).T(np.diag([1.0, -1, -1, 1])) + _pose(extrusion(_rond(0, 0, .175, 6), -.03, .12, fin="cadmium_jaune"))')
rem('p = p + somme([extrusion(_rond(0, 0, .12, 6), -.03, .045, fin="visserie")', 'p = p + somme([_pose(extrusion(_rond(0, 0, .12, 6), -.03, .045, fin="visserie"))')
rem('''def issue_ferrures():''', '''def _pose(p):
    """retire la face du dessous (Z minimal), plaquee sur une autre piece"""
    v = np.asarray(p.v, float); b = v[:, 2].min() + 1e-6; k = [i for i, f in enumerate(p.f) if not all(v[j, 2] <= b for j in f)]; p.f = [p.f[i] for i in k]; p.uv = [p.uv[i] for i in k]; p.m = [p.m[i] for i in k]; return p


def issue_ferrures():''')
rem('"Logement et ferrures de la poignée, pieds du panneau", "[O] fig. 7.3.14, cotes [E]", (7, 1, 0), densite=.7)', '"Logement et ferrures de la poignée, pieds du panneau", "[O] fig. 7.3.14, cotes [E]", (7, 1, 0), densite=.7, ouvert=1)')
rem('r = p + issue_ouvre(bac, ()); r.sens = True; return r', 'bac.m = ["cuivre" if i == 0 or i % 3 == 2 else m for i, m in enumerate(bac.m)]; r = p + issue_ouvre(bac); r.sens = True; return r      # le dehors de la cuvette est enferme dans le panneau')
rem('["cadre_porte_gris"] * 4 + ["cuivre"] * 2)); p.angle = 30.0', '["cadre_porte_gris"] * 4 + ["cuivre"] * 2)); p.angle = 42.0')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
