# -*- coding: utf-8 -*-
"""troisieme passe sur l'issue : budget (triangles et sommets)."""
import sys
F, ESC = sys.argv[1:3]; t = open(F, encoding="utf-8").read(); e = open(ESC, encoding="utf-8").read(); i = e.index("def recarte("); rec = e[i:e.index("\n\n\n", i)].replace("def recarte(", "def issue_recarte(")


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:150]); t = t.replace(a, b)


rem("def une_face(", "def issue_une_face("); rem("o = une_face(o)", "o = issue_une_face(o)")
rem('''def issue_ouvre(p, cache=("cuivre",)):''', rec + '''


def issue_ouvre(p, cache=("cuivre",)):''')
rem('''    return issue_ouvre(anneau(KI, _ci(.022, 4.0)''', '''    p = issue_ouvre(anneau(KI, _ci(.022, 4.0)'''); rem('''["joint_caoutchouc"] * 5 + ["cuivre"]))      # boudin rond ; son dos est colle a l'aile''', '''["joint_caoutchouc"] * 5 + ["cuivre"])); p.angle = 80.0; return p      # boudin rond ; son dos est colle a l'aile''')
rem('''leger(KI, c, .008, 3.4), trous=[r(-23.25, .78, 32), r(-21.5, .50, 24)]''', '''leger(KI, c, .015, 3.4), trous=[r(-23.25, .78, 24), r(-21.5, .50, 18)]''')
rem('''[.05, .05, .55, .55], 15); tr = X.adouci(''', '''[.05, .05, .55, .55], 18); tr = X.adouci('''); rem('''[.14, .14, .10, .10, .12, .3, .12, .10, .10], 30)''', '''[.14, .14, .10, .10, .12, .3, .12, .10, .10], 45)'''); rem('''[tr, _rond(0, -.98, .17, 18)]); b = tige(-1.52, 1.52, .17, 16, "acier_nu", .02)''', '''[tr, _rond(0, -.98, .17, 16)]); b = tige(-1.52, 1.52, .17, 14, "acier_nu", .02)''')
rem('''    aj(issue_structure(v), "ISSUE_STRUCTURE"''', '''    aj(issue_recarte(issue_structure(v)), "ISSUE_STRUCTURE"'''); rem('''aj(issue_poignee_int(), "ISSUE_POIGNEE_INT"''', '''aj(issue_recarte(issue_poignee_int()), "ISSUE_POIGNEE_INT"'''); rem('''    aj(issue_ferrures(), "ISSUE_FERRURES"''', '''    aj(issue_recarte(issue_ferrures()), "ISSUE_FERRURES"'''); rem('''aj(cu, "ISSUE_REBORD_CUIR"''', '''aj(issue_recarte(cu), "ISSUE_REBORD_CUIR"'''); rem('''r, cu = issue_rebord(yt); aj(r, "ISSUE_REBORD"''', '''r, cu = issue_rebord(yt); aj(issue_recarte(r), "ISSUE_REBORD"''')
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok")
