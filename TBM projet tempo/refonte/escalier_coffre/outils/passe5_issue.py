# -*- coding: utf-8 -*-
"""cinquieme passe sur l'issue de secours : coins du joint et du cadre plus ronds, dos jamais vus retires, cartes tournees sur la grille des pixels."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:160]); t = t.replace(a, b)


rem('p = issue_ouvre(anneau(KI, _ci(.022, 4.6), [(-.10, -.52)', 'p = issue_ouvre(anneau(KI, _ci(.014, 4.8), [(-.10, -.52)'); rem('["joint_caoutchouc"] * 5 + ["cuivre"])); p.angle = 80.0; return p      # boudin rond ; son dos est colle a l\'aile', '["cuivre"] + ["joint_caoutchouc"] * 4 + ["cuivre"])); p.angle = 80.0; return p      # boudin rond ; son dos est colle a l\'aile, son flanc interieur a l\'ame')
rem('c = _ci(.022, 5.0); p = issue_ouvre(anneau(KI, c, [(-.14, -.07), (-.14, -.62), (.55, -.62), (.55, -.97), (-1.15, -.97)], ["joint_noir"] * 3 + ["primaire_vert", "cuivre"]))', 'c = _ci(.014, 5.0); p = issue_ouvre(anneau(KI, c, [(-.14, -.07), (-.14, -.62), (.55, -.62), (.55, -.97), (-1.15, -.97)], ["joint_noir"] * 4 + ["cuivre"]))')
rem('    c = _ci(.05, 5.0); m = (c[:, 0] < -23.0)', '    c = _ci(.022, 5.0); m = (c[:, 0] < -23.0)')
i = t.index('    return tole_dos_leger("ISSUE_PEAU", KI,'); j = t.index("\n", i); l = t[i:j]; assert l.endswith(", v"), l[-40:]
l = l.replace('    return tole_dos_leger("ISSUE_PEAU", KI,', '    o = T.tole("ISSUE_PEAU", KI,').replace("bord=(3.4, 4.0)), v", 'bord=(3.4, 4.0), fin="fuselage_ext", dos=False); o["ouvert"] = 1; return o, v      # son dos est enferme entre la tole et l\'habillage'); t = t[:i] + l + t[j:]
rem('[.05, .05, .55, .55], 18); tr = X.adouci(', '[.05, .05, .55, .55], 24); tr = X.adouci('); rem('[.14, .14, .10, .10, .12, .3, .12, .10, .10], 45)', '[.14, .14, .10, .10, .12, .3, .12, .10, .10], 60)')
rem('trous=[r(-23.25, .78, 24), r(-21.5, .50, 18)]', 'trous=[r(-23.25, .78, 20), r(-21.5, .50, 16)]')
A = open(sys.argv[2], encoding="utf-8").read(); i = A.index("def aligne("); al = A[i:A.index("\n\n\n", i)].replace("def aligne(", "def issue_aligne(")
rem('''    p.uv = uv
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


def issue_ouvre(''', '''    p.uv = uv; issue_aligne(p)
    if not hasattr(p, "angle"): p.angle = 50.0
    return p


''' + al + '''


def issue_ouvre(''')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
